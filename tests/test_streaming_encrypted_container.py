import io
import os
import struct

import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows CNG/DPAPI only")


def _api():
    from qa.streaming_encrypted_container import (
        StreamingContainerError,
        decrypt_stream,
        encrypt_stream,
    )
    return StreamingContainerError, decrypt_stream, encrypt_stream


class PartialReader:
    def __init__(self, data: bytes, limit: int = 137):
        self._stream = io.BytesIO(data)
        self._limit = limit

    def read(self, size=-1):
        if size < 0:
            size = self._limit
        return self._stream.read(min(size, self._limit))


class ShortWriter:
    def __init__(self, limit: int = 97):
        self._stream = io.BytesIO()
        self._limit = limit

    def write(self, data):
        return self._stream.write(bytes(data[:self._limit]))

    def getvalue(self):
        return self._stream.getvalue()

    def flush(self):
        pass


@pytest.mark.parametrize("payload", [
    b"",
    b"short audio",
    b"a" * 4096,
    b"b" * (3 * 4096 + 19),
    b"c" * (9 * 65536 + 7),
])
def test_stream_container_round_trip_unknown_length(payload):
    _, decrypt_stream, encrypt_stream = _api()
    encrypted = io.BytesIO()
    receipt = encrypt_stream(io.BytesIO(payload), encrypted, "project-7", "audio/source.wav", chunk_size=4096)
    output = io.BytesIO()
    result = decrypt_stream(PartialReader(encrypted.getvalue()), output, "project-7", "audio/source.wav")
    assert output.getvalue() == payload
    assert result == receipt


def test_stream_container_handles_partial_reads_and_short_writes():
    _, decrypt_stream, encrypt_stream = _api()
    payload = os.urandom(15000)
    encrypted = ShortWriter()
    receipt = encrypt_stream(PartialReader(payload, 113), encrypted, "p", "a.wav", chunk_size=4096)
    output = ShortWriter(71)
    result = decrypt_stream(PartialReader(encrypted.getvalue(), 83), output, "p", "a.wav")
    assert output.getvalue() == payload
    assert result == receipt


def test_stream_container_binds_project_and_path():
    Error, decrypt_stream, encrypt_stream = _api()
    encrypted = io.BytesIO()
    encrypt_stream(io.BytesIO(b"meeting"), encrypted, "project", "meeting/audio.wav", chunk_size=4096)
    with pytest.raises(Error):
        decrypt_stream(io.BytesIO(encrypted.getvalue()), io.BytesIO(), "other", "meeting/audio.wav")
    with pytest.raises(Error):
        decrypt_stream(io.BytesIO(encrypted.getvalue()), io.BytesIO(), "project", "renamed.wav")


def test_stream_container_rejects_path_traversal_and_bad_chunk_sizes():
    _, _, encrypt_stream = _api()
    for path in ["../outside", "a/../outside", "/absolute", r"a\windows", "C:/drive"]:
        with pytest.raises(ValueError):
            encrypt_stream(io.BytesIO(b"x"), io.BytesIO(), "p", path, chunk_size=4096)
    for size in [0, 1024, 5000, 2 * 1024 * 1024]:
        with pytest.raises(ValueError):
            encrypt_stream(io.BytesIO(b"x"), io.BytesIO(), "p", "a.wav", chunk_size=size)


def test_stream_container_rejects_tampering_truncation_reorder_and_trailing_bytes():
    Error, decrypt_stream, encrypt_stream = _api()
    payload = b"x" * 9000
    encrypted = io.BytesIO()
    encrypt_stream(io.BytesIO(payload), encrypted, "p", "a.wav", chunk_size=4096)
    raw = bytearray(encrypted.getvalue())
    header_len = struct.unpack_from(">I", raw, 8)[0]

    altered = bytearray(raw)
    altered[22] ^= 1  # nonce prefix is authenticated by every chunk/footer
    with pytest.raises(Error):
        decrypt_stream(io.BytesIO(altered), io.BytesIO(), "p", "a.wav")

    altered = bytearray(raw)
    altered[header_len + 16 + 3] ^= 0x20  # first chunk ciphertext
    with pytest.raises(Error):
        decrypt_stream(io.BytesIO(altered), io.BytesIO(), "p", "a.wav")

    altered = bytearray(raw)
    first_len = struct.unpack_from(">I", raw, header_len + 12)[0]
    second_record = header_len + 16 + first_len + 16
    struct.pack_into(">Q", altered, header_len + 4, 1)
    struct.pack_into(">Q", altered, second_record + 4, 0)
    with pytest.raises(Error):
        decrypt_stream(io.BytesIO(altered), io.BytesIO(), "p", "a.wav")

    with pytest.raises(Error):
        decrypt_stream(io.BytesIO(raw[:-1]), io.BytesIO(), "p", "a.wav")
    with pytest.raises(Error):
        decrypt_stream(io.BytesIO(raw + b"extra"), io.BytesIO(), "p", "a.wav")


def test_stream_container_rejects_footer_tamper_after_emitting_chunks():
    Error, decrypt_stream, encrypt_stream = _api()
    payload = b"streaming plaintext" * 500
    encrypted = io.BytesIO()
    encrypt_stream(io.BytesIO(payload), encrypted, "p", "a.wav", chunk_size=4096)
    altered = bytearray(encrypted.getvalue())
    altered[-1] ^= 1
    sink = io.BytesIO()
    with pytest.raises(Error):
        decrypt_stream(io.BytesIO(altered), sink, "p", "a.wav")
    # A pipe sink can receive earlier authenticated chunks before footer failure.
    # The caller must discard all downstream results on any exception.
    assert sink.getvalue() == payload


def test_stream_container_enforces_decryption_size_limit():
    Error, decrypt_stream, encrypt_stream = _api()
    encrypted = io.BytesIO()
    encrypt_stream(io.BytesIO(b"123456789"), encrypted, "p", "a.wav", chunk_size=4096)
    with pytest.raises(Error):
        decrypt_stream(io.BytesIO(encrypted.getvalue()), io.BytesIO(), "p", "a.wav", max_total_bytes=8)
    with pytest.raises(ValueError):
        decrypt_stream(io.BytesIO(encrypted.getvalue()), io.BytesIO(), "p", "a.wav", max_total_bytes=-1)
