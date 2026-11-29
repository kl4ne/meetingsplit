"""Read-only verification of an independently signed installed-release receipt.

This is a disabled-channel building block, not a trusted installation locator,
complete runtime-integrity attestation, or durable anti-rollback anchor.
The caller must supply a trusted root, keyring and minimum release identity
from outside the replaceable per-user update state.
"""
from dataclasses import dataclass
import base64
import hashlib
import json
from pathlib import Path
import re

from .update_state import _unsafe
from .update_verifier import _unique, _version, KEY_RE, SHA256_RE

DOMAIN = b'MeetingSplit installed release receipt v1\0'
MAX_RECEIPT = 1024 * 1024
MAX_FILES = 4096
MAX_BYTES = 8 * 1024**3
FIELDS = {'schema', 'product', 'platform', 'version', 'sequence', 'key_id', 'files'}
PART = re.compile(r'[A-Za-z0-9_.-]{1,255}')
RESERVED = {'CON', 'PRN', 'AUX', 'NUL'} | {f'{prefix}{i}' for prefix in ('COM', 'LPT') for i in range(1, 10)}


@dataclass(frozen=True)
class InstalledIdentity:
    version: str
    sequence: int
    receipt_sha256: str
    verified_files: int


def signing_bytes(receipt):
    return DOMAIN + json.dumps(receipt, sort_keys=True, separators=(',', ':'),
                               ensure_ascii=True, allow_nan=False).encode('ascii')


def _relative(value):
    if not isinstance(value, str) or len(value) > 512:
        raise ValueError('Invalid installed receipt path')
    parts = value.split('/')
    if any(not PART.fullmatch(p) or p in ('.', '..') or p.endswith('.')
           or p.split('.')[0].upper() in RESERVED for p in parts):
        raise ValueError('Invalid installed receipt path')
    return parts


def _safe(path, *, directory=False):
    if _unsafe(path) or (not path.is_dir() if directory else not path.is_file()):
        raise ValueError('Unsafe installed release path')
    if not directory and path.stat().st_nlink != 1:
        raise ValueError('Unsafe linked installed file')


def _digest(path, expected_size, cancel):
    _safe(path)
    before = path.stat()
    if before.st_size != expected_size:
        raise ValueError('Installed file size mismatch')
    digest = hashlib.sha256()
    count = 0
    with path.open('rb') as stream:
        while True:
            if cancel:
                cancel.check()
            block = stream.read(1024 * 1024)
            if not block:
                break
            count += len(block)
            if count > expected_size:
                raise ValueError('Installed file grew during verification')
            digest.update(block)
    _safe(path)
    after = path.stat()
    if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
            after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns):
        raise ValueError('Installed file changed during verification')
    if count != expected_size:
        raise ValueError('Installed file size mismatch')
    return digest.hexdigest()


def verify_installed_identity(root, raw, signature, *, trusted_keys,
                              minimum_version, minimum_sequence,
                              required_paths, cancel=None):
    """Verify receipt signature and all listed bytes at a caller-trusted root.

    Minimum version and sequence are independent lower bounds; neither may
    come solely from DPAPI state. Required paths are trusted caller policy.
    Extra/unlisted files are not attested. Never launches or installs files.
    """
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.exceptions import InvalidSignature

    if not isinstance(raw, bytes) or not 0 < len(raw) <= MAX_RECEIPT:
        raise ValueError('Invalid installed receipt size')
    if not isinstance(signature, str) or len(signature) != 88:
        raise ValueError('Invalid installed receipt signature')
    try:
        sig = base64.b64decode(signature, validate=True)
        receipt = json.loads(raw.decode('utf-8'), object_pairs_hook=_unique)
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise ValueError('Invalid installed receipt encoding') from exc
    if len(sig) != 64 or not isinstance(receipt, dict) or set(receipt) != FIELDS:
        raise ValueError('Invalid installed receipt fields')
    if (type(receipt['schema']) is not int or receipt['schema'] != 1
            or receipt['product'] != 'MeetingSplit' or receipt['platform'] != 'windows-x64'):
        raise ValueError('Wrong installed receipt product or platform')
    key_id = receipt['key_id']
    if not isinstance(key_id, str) or not KEY_RE.fullmatch(key_id) or key_id not in trusted_keys:
        raise ValueError('Untrusted installed receipt key')
    key = trusted_keys[key_id]
    if not isinstance(key, bytes) or len(key) != 32:
        raise ValueError('Invalid installed receipt key')
    try:
        Ed25519PublicKey.from_public_bytes(key).verify(sig, signing_bytes(receipt))
    except (InvalidSignature, TypeError, ValueError) as exc:
        raise ValueError('Installed receipt signature verification failed') from exc
    version = receipt['version']
    sequence = receipt['sequence']
    if (type(minimum_sequence) is not int or not 0 <= minimum_sequence <= 2**63-1
            or type(sequence) is not int or not minimum_sequence <= sequence <= 2**63-1
            or _version(version) < _version(minimum_version)):
        raise ValueError('Installed release rollback or invalid floor')

    files = receipt['files']
    if not isinstance(files, dict) or not 1 <= len(files) <= MAX_FILES:
        raise ValueError('Invalid installed receipt inventory')
    folded = set()
    total = 0
    for name, meta in files.items():
        _relative(name)
        if name.casefold() in folded:
            raise ValueError('Duplicate Windows receipt path')
        folded.add(name.casefold())
        if (not isinstance(meta, dict) or set(meta) != {'bytes', 'sha256'}
                or type(meta['bytes']) is not int or not 0 <= meta['bytes'] <= MAX_BYTES
                or not isinstance(meta['sha256'], str) or not SHA256_RE.fullmatch(meta['sha256'])):
            raise ValueError('Invalid installed file metadata')
        total += meta['bytes']
        if total > MAX_BYTES:
            raise ValueError('Installed receipt exceeds verification budget')
    required = {'meetingsplit.exe'}
    for name in required_paths:
        _relative(name)
        required.add(name.casefold())
    if not required <= folded:
        raise ValueError('Installed receipt lacks required files')

    root = Path(root)
    if not root.is_absolute() or '..' in root.parts:
        raise ValueError('Trusted absolute installation root required')
    for parent in reversed(root.parents):
        _safe(parent, directory=True)
    _safe(root, directory=True)
    for name, meta in files.items():
        if cancel:
            cancel.check()
        parts = _relative(name)
        path = root
        for part in parts[:-1]:
            path = path / part
            _safe(path, directory=True)
        path = path / parts[-1]
        if _digest(path, meta['bytes'], cancel) != meta['sha256']:
            raise ValueError('Installed file digest mismatch')
    return InstalledIdentity(version, sequence, hashlib.sha256(raw).hexdigest(), len(files))
