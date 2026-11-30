import os
import struct

import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows CNG/DPAPI only")


def _api():
    from qa.chunked_encrypted_container import (
        ContainerFormatError,
        decrypt_bytes,
        encrypt_bytes,
    )
    return ContainerFormatError, decrypt_bytes, encrypt_bytes


@pytest.mark.parametrize("payload", [
    b"",
    b"short meeting audio",
    b"x" * (1024 * 1024),
    b"y" * (2 * 1024 * 1024 + 123),
])
def test_chunked_container_round_trip(payload):
    _, decrypt_bytes, encrypt_bytes = _api()
    encrypted = encrypt_bytes(payload, "project-42", "meeting/audio.wav")
    assert encrypted != payload
    assert decrypt_bytes(encrypted, "project-42", "meeting/audio.wav") == payload


def test_container_binds_project_and_relative_path():
    ContainerFormatError, decrypt_bytes, encrypt_bytes = _api()
    encrypted = encrypt_bytes(b"minutes", "project-42", "minutes/final.txt")
    with pytest.raises(ContainerFormatError):
        decrypt_bytes(encrypted, "other-project", "minutes/final.txt")
    with pytest.raises(ContainerFormatError):
        decrypt_bytes(encrypted, "project-42", "minutes/renamed.txt")


@pytest.mark.parametrize("path", [
    "../outside.txt", "a/../outside.txt", "/absolute.txt",
    r"a\windows-path.txt", "C:/drive.txt", "a//double.txt", "./dot.txt",
])
def test_rejects_non_normalized_or_traversal_paths(path):
    _, _, encrypt_bytes = _api()
    with pytest.raises(ValueError):
        encrypt_bytes(b"data", "project-42", path)


def test_rejects_tampered_chunk_and_footer():
    ContainerFormatError, decrypt_bytes, encrypt_bytes = _api()
    payload = b"z" * (1024 * 1024 + 20)
    encrypted = bytearray(encrypt_bytes(payload, "p", "audio/part.wav"))
    # Header contains no plaintext; first record follows the variable header.
    header_len = struct.unpack_from(">I", encrypted, 8)[0]
    first_record = header_len
    first_length = struct.unpack_from(">I", encrypted, first_record + 8)[0]
    first_ciphertext = first_record + 12
    encrypted[first_ciphertext + 4] ^= 0x80
    with pytest.raises(ContainerFormatError):
        decrypt_bytes(bytes(encrypted), "p", "audio/part.wav")

    encrypted = bytearray(encrypt_bytes(payload, "p", "audio/part.wav"))
    encrypted[-17] ^= 0x01
    with pytest.raises(ContainerFormatError):
        decrypt_bytes(bytes(encrypted), "p", "audio/part.wav")


def test_rejects_truncation_reordering_and_trailing_data():
    ContainerFormatError, decrypt_bytes, encrypt_bytes = _api()
    payload = b"a" * (2 * 1024 * 1024 + 9)
    encrypted = encrypt_bytes(payload, "p", "audio.wav")
    with pytest.raises(ContainerFormatError):
        decrypt_bytes(encrypted[:-1], "p", "audio.wav")
    with pytest.raises(ContainerFormatError):
        decrypt_bytes(encrypted + b"extra", "p", "audio.wav")

    # Swap the first two chunk indexes without moving their ciphertext.
    altered = bytearray(encrypted)
    header_len = struct.unpack_from(">I", altered, 8)[0]
    first_record = header_len
    first_len = struct.unpack_from(">I", altered, first_record + 8)[0]
    second_record = first_record + 12 + first_len + 16
    struct.pack_into(">Q", altered, first_record, 1)
    struct.pack_into(">Q", altered, second_record, 0)
    with pytest.raises(ContainerFormatError):
        decrypt_bytes(bytes(altered), "p", "audio.wav")


def test_rejects_header_tampering_and_invalid_magic():
    ContainerFormatError, decrypt_bytes, encrypt_bytes = _api()
    encrypted = bytearray(encrypt_bytes(b"content", "p", "a.txt"))
    encrypted[0] ^= 1
    with pytest.raises(ContainerFormatError):
        decrypt_bytes(bytes(encrypted), "p", "a.txt")
    encrypted = bytearray(encrypt_bytes(b"content", "p", "a.txt"))
    encrypted[32] ^= 1
    with pytest.raises((ContainerFormatError, OSError)):
        decrypt_bytes(bytes(encrypted), "p", "a.txt")


def test_rejects_oversized_plaintext_and_wrong_input_type():
    _, _, encrypt_bytes = _api()
    from qa.chunked_encrypted_container import MAX_PLAINTEXT
    with pytest.raises(ValueError):
        encrypt_bytes(b"x" * (MAX_PLAINTEXT + 1), "p", "a.txt")
    with pytest.raises(TypeError):
        encrypt_bytes(bytearray(b"x"), "p", "a.txt")
