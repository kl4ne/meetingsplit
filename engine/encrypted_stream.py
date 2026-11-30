"""Internal authenticated stream format. Consumers must discard staged results if footer verification fails."""
from __future__ import annotations

import hashlib
import secrets
import struct
from pathlib import PurePosixPath

from .windows_crypto import (
    aes_gcm_decrypt,
    aes_gcm_encrypt,
    dpapi_protect,
    dpapi_unprotect,
)

MAGIC = b"MSVLT002"
CHUNK_MARKER = b"CHNK"
END_MARKER = b"END!"
MANIFEST_MAGIC = b"MEND"
DEFAULT_CHUNK_SIZE = 1024 * 1024
MIN_CHUNK_SIZE = 4096
MAX_CHUNK_SIZE = 1024 * 1024
MAX_HEADER = 16 * 1024
MAX_PROJECT_ID = 256
MAX_RELATIVE_PATH = 4096
MAX_WRAPPED_KEY = 4096
TAG_SIZE = 16
MAX_TOTAL_BYTES = (1 << 63) - 1

_HEADER = struct.Struct(">8sIHHHI4s16s")
_RECORD = struct.Struct(">4sQI")
_MANIFEST = struct.Struct(">4sQQ32s")


class StreamingContainerError(ValueError):
    """Malformed, truncated, reordered or unauthenticated stream container."""


def _metadata(project_id: str, relative_path: str) -> tuple[bytes, bytes]:
    if not isinstance(project_id, str) or not project_id or len(project_id) > MAX_PROJECT_ID:
        raise ValueError("Invalid project identifier")
    if any(ord(ch) < 32 for ch in project_id):
        raise ValueError("Project identifier contains control characters")
    project = project_id.encode("utf-8", "strict")
    if len(project) > MAX_PROJECT_ID:
        raise ValueError("Project identifier too long")
    if not isinstance(relative_path, str) or not relative_path or len(relative_path) > MAX_RELATIVE_PATH:
        raise ValueError("Invalid relative path")
    if "\\" in relative_path or ":" in relative_path or relative_path.startswith("/"):
        raise ValueError("Path must be a normalized relative POSIX path")
    parsed = PurePosixPath(relative_path)
    if parsed.is_absolute() or not parsed.parts or any(p in ("", ".", "..") for p in parsed.parts):
        raise ValueError("Path traversal or empty component rejected")
    if parsed.as_posix() != relative_path:
        raise ValueError("Path must be normalized")
    path = relative_path.encode("utf-8", "strict")
    if len(path) > MAX_RELATIVE_PATH:
        raise ValueError("Relative path too long")
    return project, path


def _entropy(project: bytes) -> bytes:
    return b"MeetingSplit|stream-v2|" + project


def _nonce(prefix: bytes, index: int) -> bytes:
    if len(prefix) != 4 or not 0 <= index < (1 << 64):
        raise ValueError("Invalid nonce prefix or index")
    return prefix + index.to_bytes(8, "big")


def _read_exact(source, length: int, *, allow_eof: bool = False) -> bytes:
    if length < 0:
        raise ValueError("Negative read length")
    parts = []
    remaining = length
    while remaining:
        block = source.read(remaining)
        if block is None:
            raise BlockingIOError("Source returned None during blocking read")
        if not block:
            if allow_eof and remaining == length:
                return b""
            raise StreamingContainerError("Unexpected end of encrypted container")
        if not isinstance(block, (bytes, bytearray, memoryview)):
            raise TypeError("Source must return bytes")
        if len(block) > remaining:
            raise StreamingContainerError("Source returned more bytes than requested")
        parts.append(bytes(block))
        remaining -= len(block)
    return b"".join(parts)


def _read_chunk(source, chunk_size: int) -> bytes:
    parts = []
    total = 0
    while total < chunk_size:
        block = source.read(chunk_size - total)
        if block is None:
            raise BlockingIOError("Source returned None during blocking read")
        if not block:
            break
        if not isinstance(block, (bytes, bytearray, memoryview)):
            raise TypeError("Source must return bytes")
        if len(block) > chunk_size - total:
            raise ValueError("Source violated read(n) contract")
        parts.append(bytes(block))
        total += len(block)
    return b"".join(parts)


def _write_all(target, data: bytes) -> None:
    view = memoryview(data)
    while view:
        written = target.write(view)
        if written is None or written <= 0 or written > len(view):
            raise OSError("Target failed to accept all encrypted stream bytes")
        view = view[written:]


def _dpapi_material(project, path):
    key = secrets.token_bytes(32)
    return key, dpapi_protect(key, _entropy(project))


def _dpapi_key(project, path, wrapped):
    return dpapi_unprotect(wrapped, _entropy(project))


def encrypt_stream(
    source,
    target,
    project_id: str,
    relative_path: str,
    *,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
) -> dict:
    """Encrypt an unknown-length source incrementally into a binary target."""
    return _encrypt_stream(source, target, project_id, relative_path,
                           chunk_size=chunk_size, magic=MAGIC, material=_dpapi_material)


def _encrypt_stream(source, target, project_id, relative_path, *,
                    chunk_size=DEFAULT_CHUNK_SIZE, magic, material):
    """Shared private framing; public DPAPI format remains unchanged."""
    if (
        not isinstance(chunk_size, int)
        or chunk_size < MIN_CHUNK_SIZE
        or chunk_size > MAX_CHUNK_SIZE
        or chunk_size & (chunk_size - 1)
    ):
        raise ValueError("Chunk size must be a power of two from 4 KiB to 1 MiB")

    project, path = _metadata(project_id, relative_path)
    key, wrapped = material(project, path)
    if len(key) != 32 or not wrapped or len(wrapped) > MAX_WRAPPED_KEY:
        raise ValueError("DPAPI wrapped key outside format bounds" if magic == MAGIC else "Key material outside format bounds")
    nonce_prefix = secrets.token_bytes(4)
    file_id = secrets.token_bytes(16)
    header_len = _HEADER.size + len(project) + len(path) + len(wrapped)
    if header_len > MAX_HEADER:
        raise ValueError("Container header too large")

    fixed = _HEADER.pack(
        magic, header_len, len(project), len(path), len(wrapped),
        chunk_size, nonce_prefix, file_id,
    )
    header = fixed + project + path + wrapped
    _write_all(target, header)

    digest = hashlib.sha256()
    total = 0
    index = 0
    while True:
        chunk = _read_chunk(source, chunk_size)
        if not chunk:
            break
        if total + len(chunk) > MAX_TOTAL_BYTES or index >= (1 << 64) - 1:
            raise ValueError("Stream exceeds v2 format limits")
        record = _RECORD.pack(CHUNK_MARKER, index, len(chunk))
        ciphertext, tag = aes_gcm_encrypt(
            key, _nonce(nonce_prefix, index), header + record, chunk
        )
        if len(ciphertext) != len(chunk) or len(tag) != TAG_SIZE:
            raise RuntimeError("CNG returned unexpected GCM output size")
        _write_all(target, record)
        _write_all(target, ciphertext)
        _write_all(target, tag)
        digest.update(chunk)
        total += len(chunk)
        index += 1
        if len(chunk) < chunk_size:
            break

    manifest = _MANIFEST.pack(MANIFEST_MAGIC, index, total, digest.digest())
    footer = _RECORD.pack(END_MARKER, index, len(manifest))
    ciphertext, tag = aes_gcm_encrypt(
        key, _nonce(nonce_prefix, index), header + footer, manifest
    )
    _write_all(target, footer)
    _write_all(target, ciphertext)
    _write_all(target, tag)
    flush = getattr(target, "flush", None)
    if callable(flush):
        flush()
    return {"chunks": index, "plaintext_bytes": total, "sha256": digest.hexdigest()}


def decrypt_stream(
    source,
    target,
    expected_project_id: str,
    expected_relative_path: str,
    *,
    max_total_bytes: int = MAX_TOTAL_BYTES,
) -> dict:
    """Decrypt authenticated chunks incrementally; verify the footer before success.

    Plaintext chunks are written to target before the final manifest is verified.
    For subprocess pipes this is acceptable only if the caller kills/discards the
    subprocess output on any exception and never commits partial results.
    """
    chunks = _iter_decrypt_stream(source, expected_project_id, expected_relative_path,
                                  max_total_bytes=max_total_bytes, magic=MAGIC,
                                  resolve_key=_dpapi_key)
    try:
        while True:
            try:
                chunk = next(chunks)
            except StopIteration as done:
                flush = getattr(target, "flush", None)
                if callable(flush):
                    flush()
                return done.value
            _write_all(target, chunk)
    finally:
        chunks.close()


def _iter_decrypt_stream(source, expected_project_id, expected_relative_path, *,
                         max_total_bytes, magic, resolve_key):
    """Yield authenticated chunks; StopIteration.value is the verified receipt.

    A consumer must exhaust the generator before committing any result.
    """
    project_expected, path_expected = _metadata(
        expected_project_id, expected_relative_path
    )
    if not isinstance(max_total_bytes, int) or max_total_bytes < 0:
        raise ValueError('max_total_bytes must be a non-negative integer')
    fixed = _read_exact(source, _HEADER.size)
    try:
        (
            actual_magic, header_len, project_len, path_len, wrapped_len,
            chunk_size, nonce_prefix, _file_id,
        ) = _HEADER.unpack(fixed)
    except struct.error as exc:
        raise StreamingContainerError("Invalid fixed header") from exc
    if actual_magic != magic:
        raise StreamingContainerError("Unsupported stream container magic/version")
    if header_len < _HEADER.size or header_len > MAX_HEADER:
        raise StreamingContainerError("Invalid header length")
    if not project_len or project_len > MAX_PROJECT_ID:
        raise StreamingContainerError("Invalid project length")
    if not path_len or path_len > MAX_RELATIVE_PATH:
        raise StreamingContainerError("Invalid path length")
    if not wrapped_len or wrapped_len > MAX_WRAPPED_KEY:
        raise StreamingContainerError("Invalid wrapped-key length")
    if _HEADER.size + project_len + path_len + wrapped_len != header_len:
        raise StreamingContainerError("Header fields do not reconcile")
    if (
        chunk_size < MIN_CHUNK_SIZE
        or chunk_size > MAX_CHUNK_SIZE
        or chunk_size & (chunk_size - 1)
    ):
        raise StreamingContainerError("Unsupported chunk size")

    project = _read_exact(source, project_len)
    path = _read_exact(source, path_len)
    wrapped = _read_exact(source, wrapped_len)
    header = fixed + project + path + wrapped
    if project != project_expected or path != path_expected:
        raise StreamingContainerError("Project/path binding mismatch")
    try:
        path_text = path.decode("utf-8", "strict")
        _metadata(expected_project_id, path_text)
    except (UnicodeError, ValueError) as exc:
        raise StreamingContainerError("Invalid metadata encoding") from exc
    try:
        key = resolve_key(project, path, wrapped)
    except OSError as exc:
        raise StreamingContainerError("DPAPI key unwrap failed" if magic == MAGIC else "Stream key recovery failed") from exc
    if len(key) != 32:
        raise StreamingContainerError("Unwrapped data key has invalid size")

    digest = hashlib.sha256()
    total = 0
    index = 0
    while True:
        record = _read_exact(source, _RECORD.size)
        try:
            marker, record_index, length = _RECORD.unpack(record)
        except struct.error as exc:
            raise StreamingContainerError("Invalid record header") from exc

        if marker == CHUNK_MARKER:
            if record_index != index:
                raise StreamingContainerError("Chunk index reordered or duplicated")
            if length < 1 or length > chunk_size:
                raise StreamingContainerError("Chunk length outside format bounds")
            if total + length > max_total_bytes:
                raise StreamingContainerError("Decrypted stream exceeds configured limit")
            ciphertext = _read_exact(source, length)
            tag = _read_exact(source, TAG_SIZE)
            try:
                plaintext = aes_gcm_decrypt(
                    key, _nonce(nonce_prefix, index), header + record, ciphertext, tag
                )
            except OSError as exc:
                raise StreamingContainerError(f"Chunk {index} authentication failed") from exc
            if len(plaintext) != length:
                raise StreamingContainerError("Decrypted chunk length mismatch")
            yield plaintext
            digest.update(plaintext)
            total += length
            index += 1
            if index >= (1 << 64):
                raise StreamingContainerError("Chunk index overflow")
            continue

        if marker != END_MARKER:
            raise StreamingContainerError("Unknown record marker")
        if record_index != index or length != _MANIFEST.size:
            raise StreamingContainerError("Invalid final manifest record")
        ciphertext = _read_exact(source, length)
        tag = _read_exact(source, TAG_SIZE)
        try:
            manifest = aes_gcm_decrypt(
                key, _nonce(nonce_prefix, index), header + record, ciphertext, tag
            )
        except OSError as exc:
            raise StreamingContainerError("Final manifest authentication failed") from exc
        try:
            manifest_magic, declared_count, declared_total, declared_digest = _MANIFEST.unpack(manifest)
        except struct.error as exc:
            raise StreamingContainerError("Invalid final manifest") from exc
        if (
            manifest_magic != MANIFEST_MAGIC
            or declared_count != index
            or declared_total != total
            or declared_digest != digest.digest()
        ):
            raise StreamingContainerError("Final manifest does not match decrypted stream")
        if source.read(1):
            raise StreamingContainerError("Trailing bytes after final manifest")
        return {"chunks": index, "plaintext_bytes": total, "sha256": digest.hexdigest()}
