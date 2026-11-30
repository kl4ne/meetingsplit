"""QA-only authenticated chunked container using Windows CNG + DPAPI.

Memory-only proof of format integrity. Not production storage and not safe for
large media, crash recovery, or path-based audio pipelines. No files are written.
"""
from __future__ import annotations

import hashlib
import secrets
import struct
from pathlib import PurePosixPath

from qa.windows_cng_storage_probe import (
    aes_gcm_decrypt,
    aes_gcm_encrypt,
    dpapi_protect,
    dpapi_unprotect,
)

MAGIC = b"MSVLT001"
FOOTER_MAGIC = b"MEND"
FOOTER_MARKER = b"END!"
VERSION = 1
CHUNK_SIZE = 1024 * 1024
MAX_PLAINTEXT = 64 * 1024 * 1024
MAX_HEADER = 16 * 1024
MAX_PROJECT_ID = 256
MAX_RELATIVE_PATH = 4096
MAX_WRAPPED_KEY = 4096
TAG_SIZE = 16

_HEADER = struct.Struct(">8sIHHHIQ4s16s")
_RECORD = struct.Struct(">QI")
_FOOTER = struct.Struct(">4sQI")
_MANIFEST = struct.Struct(">4sQQ32s")


class ContainerFormatError(ValueError):
    """Malformed or unauthenticated QA container."""


def _validate_metadata(project_id: str, relative_path: str) -> tuple[bytes, bytes]:
    if not isinstance(project_id, str) or not project_id or len(project_id) > MAX_PROJECT_ID:
        raise ValueError("Invalid project identifier")
    if any(ord(ch) < 32 for ch in project_id):
        raise ValueError("Project identifier contains control characters")
    project = project_id.encode("utf-8", "strict")
    if len(project) > MAX_PROJECT_ID:
        raise ValueError("Project identifier is too long")

    if not isinstance(relative_path, str) or not relative_path or len(relative_path) > MAX_RELATIVE_PATH:
        raise ValueError("Invalid relative path")
    if "\\" in relative_path or ":" in relative_path or relative_path.startswith("/"):
        raise ValueError("Path must be a normalized relative POSIX path")
    path = PurePosixPath(relative_path)
    if path.is_absolute() or not path.parts or any(part in ("", ".", "..") for part in path.parts):
        raise ValueError("Path traversal or empty path component rejected")
    normalized = path.as_posix()
    if normalized != relative_path:
        raise ValueError("Path must be normalized")
    encoded = relative_path.encode("utf-8", "strict")
    if len(encoded) > MAX_RELATIVE_PATH:
        raise ValueError("Relative path is too long")
    return project, encoded


def _entropy(project_id: bytes) -> bytes:
    return b"MeetingSplit|vault-file-v1|" + project_id


def _nonce(prefix: bytes, index: int) -> bytes:
    if len(prefix) != 4 or index < 0 or index >= (1 << 64):
        raise ValueError("Invalid nonce prefix or chunk index")
    return prefix + index.to_bytes(8, "big")


def encrypt_bytes(
    plaintext: bytes,
    project_id: str,
    relative_path: str,
) -> bytes:
    """Encrypt bounded in-memory bytes; one fresh DEK per container."""
    if not isinstance(plaintext, bytes):
        raise TypeError("plaintext must be bytes")
    if len(plaintext) > MAX_PLAINTEXT:
        raise ValueError("QA container plaintext limit exceeded")

    project, path = _validate_metadata(project_id, relative_path)
    dek = secrets.token_bytes(32)
    wrapped = dpapi_protect(dek, _entropy(project))
    if not wrapped or len(wrapped) > MAX_WRAPPED_KEY:
        raise ValueError("DPAPI wrapped key size outside format bounds")

    nonce_prefix = secrets.token_bytes(4)
    file_id = secrets.token_bytes(16)
    chunk_count = (len(plaintext) + CHUNK_SIZE - 1) // CHUNK_SIZE
    header_len = _HEADER.size + len(project) + len(path) + len(wrapped)
    if header_len > MAX_HEADER:
        raise ValueError("Container header too large")

    fixed = _HEADER.pack(
        MAGIC, header_len, len(project), len(path), len(wrapped),
        CHUNK_SIZE, len(plaintext), nonce_prefix, file_id,
    )
    header = fixed + project + path + wrapped
    output = bytearray(header)
    digest = hashlib.sha256()

    for index in range(chunk_count):
        start = index * CHUNK_SIZE
        chunk = plaintext[start:start + CHUNK_SIZE]
        digest.update(chunk)
        length = len(chunk)
        record = _RECORD.pack(index, length)
        aad = header + b"CHNK" + record
        ciphertext, tag = aes_gcm_encrypt(
            dek, _nonce(nonce_prefix, index), aad, chunk
        )
        if len(ciphertext) != length or len(tag) != TAG_SIZE:
            raise RuntimeError("CNG returned unexpected GCM output size")
        output.extend(record)
        output.extend(ciphertext)
        output.extend(tag)

    manifest = _MANIFEST.pack(FOOTER_MAGIC, chunk_count, len(plaintext), digest.digest())
    footer = _FOOTER.pack(FOOTER_MARKER, chunk_count, len(manifest))
    footer_aad = header + footer
    footer_ciphertext, footer_tag = aes_gcm_encrypt(
        dek, _nonce(nonce_prefix, chunk_count), footer_aad, manifest
    )
    output.extend(footer)
    output.extend(footer_ciphertext)
    output.extend(footer_tag)
    return bytes(output)


def decrypt_bytes(
    container: bytes,
    expected_project_id: str,
    expected_relative_path: str,
) -> bytes:
    """Authenticate all chunks and footer before returning the plaintext bytes."""
    if not isinstance(container, bytes) or len(container) < _HEADER.size:
        raise ContainerFormatError("Container is truncated")
    project_expected, path_expected = _validate_metadata(
        expected_project_id, expected_relative_path
    )

    try:
        (
            magic, header_len, project_len, path_len, wrapped_len,
            chunk_size, plaintext_size, nonce_prefix, _file_id,
        ) = _HEADER.unpack_from(container, 0)
    except struct.error as exc:
        raise ContainerFormatError("Invalid fixed header") from exc

    if magic != MAGIC:
        raise ContainerFormatError("Unsupported container magic/version")
    if header_len < _HEADER.size or header_len > MAX_HEADER or header_len > len(container):
        raise ContainerFormatError("Invalid header length")
    if not project_len or project_len > MAX_PROJECT_ID:
        raise ContainerFormatError("Invalid project identifier length")
    if not path_len or path_len > MAX_RELATIVE_PATH:
        raise ContainerFormatError("Invalid path length")
    if not wrapped_len or wrapped_len > MAX_WRAPPED_KEY:
        raise ContainerFormatError("Invalid wrapped-key length")
    if _HEADER.size + project_len + path_len + wrapped_len != header_len:
        raise ContainerFormatError("Header length fields do not reconcile")
    if chunk_size != CHUNK_SIZE or plaintext_size > MAX_PLAINTEXT:
        raise ContainerFormatError("Unsupported chunk size or plaintext length")

    cursor = _HEADER.size
    project = container[cursor:cursor + project_len]
    cursor += project_len
    path = container[cursor:cursor + path_len]
    cursor += path_len
    wrapped = container[cursor:cursor + wrapped_len]
    cursor += wrapped_len
    header = container[:header_len]

    if project != project_expected or path != path_expected:
        raise ContainerFormatError("Project/path binding mismatch")
    try:
        project.decode("utf-8", "strict")
        path_text = path.decode("utf-8", "strict")
        _validate_metadata(expected_project_id, path_text)
    except (UnicodeError, ValueError) as exc:
        raise ContainerFormatError("Invalid authenticated metadata") from exc

    try:
        dek = dpapi_unprotect(wrapped, _entropy(project))
    except OSError as exc:
        raise ContainerFormatError("DPAPI key unwrap failed") from exc
    if len(dek) != 32:
        raise ContainerFormatError("Unwrapped data key has invalid size")

    chunk_count = (plaintext_size + chunk_size - 1) // chunk_size
    if chunk_count >= (1 << 64):
        raise ContainerFormatError("Chunk count overflow")
    output = bytearray()
    digest = hashlib.sha256()

    for index in range(chunk_count):
        if cursor + _RECORD.size > len(container):
            raise ContainerFormatError("Missing chunk record")
        record = container[cursor:cursor + _RECORD.size]
        record_index, length = _RECORD.unpack(record)
        cursor += _RECORD.size
        expected_len = min(chunk_size, plaintext_size - index * chunk_size)
        if record_index != index or length != expected_len:
            raise ContainerFormatError("Chunk order or length mismatch")
        end = cursor + length
        if end + TAG_SIZE > len(container):
            raise ContainerFormatError("Truncated encrypted chunk")
        ciphertext = container[cursor:end]
        tag = container[end:end + TAG_SIZE]
        cursor = end + TAG_SIZE
        aad = header + b"CHNK" + record
        try:
            chunk = aes_gcm_decrypt(
                dek, _nonce(nonce_prefix, index), aad, ciphertext, tag
            )
        except OSError as exc:
            raise ContainerFormatError(f"Chunk {index} authentication failed") from exc
        if len(chunk) != length:
            raise ContainerFormatError("Decrypted chunk length mismatch")
        output.extend(chunk)
        digest.update(chunk)

    footer_end = cursor + _FOOTER.size
    if footer_end + _MANIFEST.size + TAG_SIZE != len(container):
        raise ContainerFormatError("Missing footer or unexpected trailing bytes")
    footer = container[cursor:footer_end]
    marker, footer_index, manifest_len = _FOOTER.unpack(footer)
    if marker != FOOTER_MARKER or footer_index != chunk_count or manifest_len != _MANIFEST.size:
        raise ContainerFormatError("Invalid final manifest record")
    cursor = footer_end
    footer_ciphertext = container[cursor:cursor + manifest_len]
    footer_tag = container[cursor + manifest_len:cursor + manifest_len + TAG_SIZE]
    try:
        manifest = aes_gcm_decrypt(
            dek, _nonce(nonce_prefix, chunk_count),
            header + footer, footer_ciphertext, footer_tag,
        )
    except OSError as exc:
        raise ContainerFormatError("Final manifest authentication failed") from exc

    manifest_magic, declared_chunks, declared_size, declared_digest = _MANIFEST.unpack(manifest)
    if (
        manifest_magic != FOOTER_MAGIC
        or declared_chunks != chunk_count
        or declared_size != plaintext_size
        or len(output) != plaintext_size
        or declared_digest != digest.digest()
    ):
        raise ContainerFormatError("Final manifest does not match decrypted content")
    return bytes(output)
