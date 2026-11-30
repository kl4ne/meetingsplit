"""Portable, bounded ciphertext-to-ciphertext recovery for one authenticated file.

The recovery key is independent of DPAPI. No plaintext files, no fallback, no
overwrite. This is an internal building block, not a complete meeting backup.
"""
from __future__ import annotations

import hashlib
import hmac
import os
from pathlib import Path
import secrets
import struct
import tempfile

from .encrypted_generation import _check
from .encrypted_stream import (
    MAGIC, DEFAULT_CHUNK_SIZE, MAX_CHUNK_SIZE, _metadata,
    _encrypt_stream, _iter_decrypt_stream, _dpapi_material, _dpapi_key,
)

PORTABLE_MAGIC = b"MSREC002"
MAX_FILE = 256 * 1024 * 1024


def _portable_material(recovery_key):
    if not isinstance(recovery_key, bytes) or len(recovery_key) != 32:
        raise ValueError("Generated 256-bit recovery key required")

    def derive(project, path, salt):
        if len(salt) != 32:
            raise ValueError("Invalid portable stream salt")
        prk = hmac.digest(salt, recovery_key, "sha256")
        info = (b"MeetingSplit|portable-stream-v2|" +
                struct.pack(">HH", len(project), len(path)) + project + path)
        return hmac.digest(prk, info + b"\x01", "sha256")

    def material(project, path):
        salt = secrets.token_bytes(32)
        return derive(project, path, salt), salt

    return material, derive


class _ChunkReader:
    """Expose verified chunks as a bounded reader; retain the footer receipt."""
    def __init__(self, chunks, cancelled):
        self.chunks = chunks
        self.cancelled = cancelled
        self.pending = memoryview(b"")
        self.receipt = None

    def read(self, size):
        if type(size) is not int or not 0 < size <= MAX_CHUNK_SIZE:
            raise ValueError("Invalid streaming read size")
        if self.cancelled is not None and self.cancelled():
            raise RuntimeError("Portable recovery cancelled")
        if not self.pending and self.receipt is None:
            try:
                self.pending = memoryview(next(self.chunks))
            except StopIteration as done:
                self.receipt = done.value
        result = self.pending[:size].tobytes()
        self.pending = self.pending[len(result):]
        return result


def _identity(info):
    return info.st_size, info.st_mtime_ns, info.st_ctime_ns, info.st_ino, info.st_dev


def _matches(a, b):
    return (a["plaintext_bytes"], a["sha256"]) == (b["plaintext_bytes"], b["sha256"])


def _transfer(source, destination, project, relative_path, recovery_key, *,
              max_total_bytes, restore, cancelled=None):
    if type(max_total_bytes) is not int or not 0 <= max_total_bytes <= MAX_FILE:
        raise ValueError("Invalid portable recovery size bound")
    _metadata(project, relative_path)
    portable_material, portable_key = _portable_material(recovery_key)
    source, destination = Path(source).absolute(), Path(destination).absolute()
    _check(source.parent, directory=True)
    _check(destination.parent, directory=True)
    before = _check(source)
    if destination.exists() or destination.is_symlink():
        raise FileExistsError("Recovery destination already exists")
    source_magic, source_key, target_magic, target_material, target_key = (
        (PORTABLE_MAGIC, portable_key, MAGIC, _dpapi_material, _dpapi_key)
        if restore else
        (MAGIC, _dpapi_key, PORTABLE_MAGIC, portable_material, portable_key)
    )
    with tempfile.TemporaryDirectory(prefix=".restore-cipher-", dir=destination.parent) as temp:
        stage = Path(temp) / "payload"
        with source.open("rb") as inp, stage.open("xb") as out:
            chunks = _iter_decrypt_stream(inp, project, relative_path,
                max_total_bytes=max_total_bytes, magic=source_magic, resolve_key=source_key)
            reader = _ChunkReader(chunks, cancelled)
            try:
                receipt = _encrypt_stream(reader, out, project, relative_path,
                    chunk_size=DEFAULT_CHUNK_SIZE, magic=target_magic, material=target_material)
                if reader.receipt is None or not _matches(receipt, reader.receipt):
                    raise ValueError("Source and destination receipts differ")
                out.flush()
                os.fsync(out.fileno())
            finally:
                chunks.close()
        with stage.open("rb") as inp:
            chunks = _iter_decrypt_stream(inp, project, relative_path,
                max_total_bytes=max_total_bytes, magic=target_magic, resolve_key=target_key)
            try:
                while True:
                    if cancelled is not None and cancelled():
                        raise RuntimeError("Portable recovery cancelled")
                    try:
                        next(chunks)
                    except StopIteration as done:
                        verified = done.value
                        break
            finally:
                chunks.close()
        if not _matches(receipt, verified) or _identity(_check(source)) != _identity(before):
            raise ValueError("Portable recovery verification failed")
        if cancelled is not None and cancelled():
            raise RuntimeError("Portable recovery cancelled")
        if destination.exists() or destination.is_symlink():
            raise FileExistsError("Recovery destination already exists")
        stage.rename(destination)  # Windows same-volume rename refuses existing files.
        return verified


def backup_file(source, destination, project, relative_path, recovery_key, *,
                max_total_bytes, cancelled=None):
    return _transfer(source, destination, project, relative_path, recovery_key,
        max_total_bytes=max_total_bytes, restore=False, cancelled=cancelled)


def restore_file(source, destination, project, relative_path, recovery_key, *,
                 max_total_bytes, explicit=False, cancelled=None):
    if explicit is not True:
        raise ValueError("Explicit portable restore authorization required")
    return _transfer(source, destination, project, relative_path, recovery_key,
        max_total_bytes=max_total_bytes, restore=True, cancelled=cancelled)
