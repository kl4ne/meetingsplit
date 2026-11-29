"""Offline signed update manifest verifier.

No transport, installer launching, key provisioning, or automatic updates.
Trust roots must come from the installed application, never an update payload.
"""
from __future__ import annotations
import base64
import binascii
from dataclasses import dataclass
from datetime import datetime,timezone,timedelta
import hashlib
import json
from pathlib import Path
import re

MAX_MANIFEST_BYTES=32768
MAX_INSTALLER_BYTES=8*1024**3
MAX_VALIDITY=timedelta(days=30)
VERSION_RE=re.compile(r'(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})\.(0|[1-9][0-9]{0,5})')
SHA256_RE=re.compile(r'[0-9a-f]{64}')
KEY_RE=re.compile(r'[A-Za-z0-9_-]{1,64}')
FIELDS=frozenset(('schema','product','platform','channel','version','sequence','issued_at','expires_at',
                  'filename','bytes','sha256','key_id'))
DOMAIN=b'MeetingSplit signed update manifest v1\0'
DOMAIN_V2=b'MeetingSplit signed update manifest v2\0'
FIELDS_V2=FIELDS|{'installed_receipt_sha256'}

@dataclass(frozen=True)
class VerifiedUpdate:
    version:str
    sequence:int
    filename:str
    size:int
    sha256:str
    key_id:str
    expires_at:datetime
    installed_receipt_sha256:str|None=None


def _unique(pairs):
    result={}
    for key,value in pairs:
        if key in result:
            raise ValueError('Duplicate manifest field')
        result[key]=value
    return result


def _version(value):
    if not isinstance(value,str) or not VERSION_RE.fullmatch(value):
        raise ValueError('Invalid release version')
    return tuple(map(int,value.split('.')))


def _timestamp(value):
    if not isinstance(value,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z',value):
        raise ValueError('Invalid UTC timestamp')
    return datetime.strptime(value,'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)


def signing_bytes(manifest):
    domain=DOMAIN_V2 if manifest.get('schema')==2 else DOMAIN
    return domain+json.dumps(manifest,sort_keys=True,separators=(',',':'),ensure_ascii=True,
                              allow_nan=False).encode('ascii')


def verify_manifest(raw,signature,*,trusted_keys,current_version,highest_sequence,now,
                    channel='stable'):
    """Verify Ed25519 signature and strict, bounded release metadata.

    highest_sequence is the caller's trusted durable anti-rollback state.
    No production trust key is shipped by this module.
    """
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.exceptions import InvalidSignature

    if not isinstance(raw,bytes) or not 0<len(raw)<=MAX_MANIFEST_BYTES:
        raise ValueError('Invalid manifest size')
    if not isinstance(signature,str) or len(signature)!=88:
        raise ValueError('Invalid detached signature')
    try:
        sig=base64.b64decode(signature,validate=True)
    except (ValueError,binascii.Error) as exc:
        raise ValueError('Invalid detached signature encoding') from exc
    if len(sig)!=64:
        raise ValueError('Invalid detached signature length')
    try:
        manifest=json.loads(raw.decode('utf-8'),object_pairs_hook=_unique)
    except (UnicodeError,ValueError,RecursionError) as exc:
        raise ValueError('Invalid manifest JSON') from exc
    if not isinstance(manifest,dict):
        raise ValueError('Invalid update manifest fields')
    schema=manifest.get('schema')
    if type(schema) is not int or schema not in (1,2) or set(manifest)!=(FIELDS_V2 if schema==2 else FIELDS):
        raise ValueError('Invalid update manifest fields')
    if (
        manifest['product']!='MeetingSplit' or manifest['platform']!='windows-x64' or
        channel!='stable' or manifest['channel']!=channel):
        raise ValueError('Wrong update product, platform or channel')
    key_id=manifest['key_id']
    if not isinstance(key_id,str) or not KEY_RE.fullmatch(key_id) or key_id not in trusted_keys:
        raise ValueError('Untrusted update signing key')
    key=trusted_keys[key_id]
    if not isinstance(key,bytes) or len(key)!=32:
        raise ValueError('Invalid trusted public key')
    try:
        Ed25519PublicKey.from_public_bytes(key).verify(sig,signing_bytes(manifest))
    except (InvalidSignature,ValueError,TypeError) as exc:
        raise ValueError('Update signature verification failed') from exc
    version=manifest['version']
    if _version(version)<=_version(current_version):
        raise ValueError('Update is not newer than installed version')
    seq=manifest['sequence']
    if type(highest_sequence) is not int or highest_sequence<0:
        raise ValueError('Invalid trusted sequence state')
    if type(seq) is not int or not highest_sequence<seq<=2**63-1:
        raise ValueError('Update sequence rollback or replay')
    issued,expires=_timestamp(manifest['issued_at']),_timestamp(manifest['expires_at'])
    if not isinstance(now,datetime) or now.utcoffset()!=timedelta(0):
        raise ValueError('A trusted UTC clock is required')
    if not issued<=now<expires or not timedelta(0)<expires-issued<=MAX_VALIDITY:
        raise ValueError('Update manifest expired, premature or excessive validity')
    filename=manifest['filename']
    if filename!=f'MeetingSplit_Setup_v{version}.exe':
        raise ValueError('Unexpected update filename')
    size,digest=manifest['bytes'],manifest['sha256']
    if type(size) is not int or not 0<size<=MAX_INSTALLER_BYTES:
        raise ValueError('Invalid installer size')
    if not isinstance(digest,str) or not SHA256_RE.fullmatch(digest):
        raise ValueError('Invalid installer digest')
    receipt_digest=manifest.get('installed_receipt_sha256')
    if schema==2 and (not isinstance(receipt_digest,str) or not SHA256_RE.fullmatch(receipt_digest)):
        raise ValueError('Invalid installed receipt digest')
    return VerifiedUpdate(version,seq,filename,size,digest,key_id,expires,receipt_digest)


def verify_installer(path,update,*,cancel=None):
    """Read only. Never execute or move the installer; recheck before any use."""
    path=Path(path)
    if path.name!=update.filename or path.is_symlink() or not path.is_file():
        raise ValueError('Unexpected installer path')
    before=path.stat()
    if before.st_size!=update.size:
        raise ValueError('Installer size mismatch')
    digest=hashlib.sha256()
    total=0
    with path.open('rb') as source:
        while True:
            if cancel:cancel.check()
            chunk=source.read(1024*1024)
            if not chunk:break
            total+=len(chunk)
            if total>update.size:
                raise ValueError('Installer grew during verification')
            digest.update(chunk)
    after=path.stat()
    if (before.st_size,before.st_mtime_ns,before.st_ino)!=(after.st_size,after.st_mtime_ns,after.st_ino):
        raise ValueError('Installer changed during verification')
    if total!=update.size or digest.hexdigest()!=update.sha256:
        raise ValueError('Installer digest mismatch')
    return True
