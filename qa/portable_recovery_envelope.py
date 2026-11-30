"""QA-only portable encrypted backup of bounded logical objects.

Uses a generated 256-bit recovery key, never a human-chosen password. This is
a separate backup envelope, not a change to the DPAPI live-container format.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import re
import secrets
import struct

from qa.windows_cng_storage_probe import aes_gcm_encrypt, aes_gcm_decrypt

MAGIC = b"MSREC001"
HEADER = struct.Struct(">8s16s32s12sI")
LENGTH = struct.Struct(">I")
MAX_OBJECT = 2 * 1024 * 1024
MAX_TOTAL = 8 * 1024 * 1024
MAX_OBJECTS = 32
MAX_META = 65536
TAG = 16
ID = re.compile(r"[0-9a-f]{32}")
NAME = re.compile(r"[a-z0-9][a-z0-9_.-]{0,63}")


class RecoveryError(ValueError):
    pass


def generate_key():
    return secrets.token_bytes(32)


def _identity(project, recovery_key):
    if not isinstance(project, str) or not ID.fullmatch(project):
        raise RecoveryError("Opaque project ID required")
    if not isinstance(recovery_key, bytes) or len(recovery_key) != 32:
        raise RecoveryError("Generated 256-bit recovery key required")
    return bytes.fromhex(project)


def _derive(key, salt, project):
    # RFC 5869 extract/expand, SHA-256, single 32-byte output block.
    prk = hmac.digest(salt, key, "sha256")
    return hmac.digest(prk, b"MeetingSplit|portable-recovery-v1|" + project + b"\x01", "sha256")


def _encode(objects):
    if not isinstance(objects, dict) or not 1 <= len(objects) <= MAX_OBJECTS:
        raise RecoveryError("Invalid object count")
    for name, data in objects.items():
        if not isinstance(name, str) or not NAME.fullmatch(name) or not isinstance(data, bytes) or len(data)>MAX_OBJECT:
            raise RecoveryError("Invalid logical object")
    if sum(map(len, objects.values())) > MAX_TOTAL:
        raise RecoveryError("Backup exceeds QA bound")
    entries = [{"name":name,"size":len(data),"sha256":hashlib.sha256(data).hexdigest()}
               for name,data in sorted(objects.items())]
    meta = json.dumps(entries,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode("ascii")
    if len(meta)>MAX_META:
        raise RecoveryError("Metadata exceeds bound")
    return LENGTH.pack(len(meta))+meta+b"".join(objects[e["name"]] for e in entries)


def seal(objects, project, recovery_key):
    ident = _identity(project,recovery_key)
    payload = _encode(objects)
    salt, nonce = secrets.token_bytes(32), secrets.token_bytes(12)
    header = HEADER.pack(MAGIC,ident,salt,nonce,len(payload))
    ciphertext, tag = aes_gcm_encrypt(_derive(recovery_key,salt,ident),nonce,header,payload)
    if len(ciphertext)!=len(payload) or len(tag)!=TAG:
        raise RecoveryError("Unexpected GCM result")
    return header+ciphertext+tag


def unseal(backup, project, recovery_key):
    ident = _identity(project,recovery_key)
    if not isinstance(backup,bytes) or not HEADER.size+TAG<=len(backup)<=HEADER.size+MAX_META+MAX_TOTAL+LENGTH.size+TAG:
        raise RecoveryError("Invalid backup size")
    magic,actual,salt,nonce,size = HEADER.unpack_from(backup)
    if magic!=MAGIC or actual!=ident or size!=len(backup)-HEADER.size-TAG:
        raise RecoveryError("Backup identity or size mismatch")
    try:
        payload = aes_gcm_decrypt(_derive(recovery_key,salt,ident),nonce,backup[:HEADER.size],backup[HEADER.size:-TAG],backup[-TAG:])
    except OSError as exc:
        raise RecoveryError("Recovery authentication failed") from exc
    if len(payload)!=size or len(payload)<LENGTH.size:
        raise RecoveryError("Invalid authenticated payload")
    length, = LENGTH.unpack_from(payload)
    cursor=LENGTH.size+length
    if not 0<length<=MAX_META or cursor>len(payload):
        raise RecoveryError("Invalid metadata size")
    entries=json.loads(payload[LENGTH.size:cursor])
    if not isinstance(entries,list) or not 1<=len(entries)<=MAX_OBJECTS:
        raise RecoveryError("Invalid object table")
    result={}
    total=0
    for entry in entries:
        if not isinstance(entry,dict) or set(entry)!={"name","size","sha256"}:
            raise RecoveryError("Invalid object entry")
        name,size,digest=entry["name"],entry["size"],entry["sha256"]
        if not isinstance(name,str) or not NAME.fullmatch(name) or name in result or type(size) is not int or not 0<=size<=MAX_OBJECT:
            raise RecoveryError("Invalid object identity or size")
        total+=size
        if total>MAX_TOTAL or cursor+size>len(payload):
            raise RecoveryError("Invalid object range")
        data=payload[cursor:cursor+size]
        if hashlib.sha256(data).hexdigest()!=digest:
            raise RecoveryError("Object digest mismatch")
        result[name]=data
        cursor+=size
    if cursor!=len(payload):
        raise RecoveryError("Unexpected trailing payload")
    return result


def restore_new(vault_class, destination, project, recovery_key, backup):
    # Verify entire portable archive before creating a new destination.
    # Never overwrite a pre-existing destination or delete a failed restore.
    objects=unseal(backup,project,recovery_key)
    vault=vault_class.create(destination,project)
    vault.publish(objects)
    if vault.recover()!=objects:
        raise RecoveryError("Restored vault verification failed")
    return vault
