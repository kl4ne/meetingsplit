"""Windows integration tests for the new streaming recovery boundary."""
import io
import os
import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows CNG/DPAPI only")
PROJECT = "a" * 32
NAME = "source.vault"


@pytest.fixture
def source(tmp_path):
    from engine.encrypted_stream import encrypt_stream
    data = b"synthetic private audio sentinel" * 90000
    path = tmp_path / "original.vault"
    with path.open("wb") as handle:
        encrypt_stream(io.BytesIO(data), handle, PROJECT, NAME, chunk_size=65536)
    return path, data


def test_portable_stream_roundtrip(source, tmp_path):
    from engine.encrypted_stream import decrypt_stream, StreamingContainerError
    from engine.portable_stream_recovery import backup_file, restore_file, PORTABLE_MAGIC
    path, data = source
    original = path.read_bytes()
    key = os.urandom(32)
    backup = tmp_path / "backup.enc"
    restored = tmp_path / "restored.vault"
    receipt = backup_file(path, backup, PROJECT, NAME, key, max_total_bytes=len(data))
    assert receipt["plaintext_bytes"] == len(data)
    assert backup.read_bytes().startswith(PORTABLE_MAGIC)
    assert b"synthetic private audio sentinel" not in backup.read_bytes()
    with backup.open("rb") as handle, pytest.raises(StreamingContainerError):
        decrypt_stream(handle, io.BytesIO(), PROJECT, NAME)
    assert restore_file(backup, restored, PROJECT, NAME, key, max_total_bytes=len(data),
                        explicit=True)["sha256"] == receipt["sha256"]
    output = io.BytesIO()
    with restored.open("rb") as handle:
        decrypt_stream(handle, output, PROJECT, NAME)
    assert output.getvalue() == data and path.read_bytes() == original


def test_portable_stream_rejects_late_corruption_and_wrong_key(source, tmp_path):
    from engine.portable_stream_recovery import backup_file, restore_file
    path, data = source
    key = os.urandom(32)
    backup = tmp_path / "backup.enc"
    target = tmp_path / "restored.vault"
    backup_file(path, backup, PROJECT, NAME, key, max_total_bytes=len(data))
    with pytest.raises(ValueError):
        restore_file(backup, target, PROJECT, NAME, os.urandom(32),
                     max_total_bytes=len(data), explicit=True)
    damaged = backup.read_bytes()
    backup.write_bytes(damaged[:-1] + bytes([damaged[-1] ^ 1]))
    with pytest.raises(ValueError):
        restore_file(backup, target, PROJECT, NAME, key,
                     max_total_bytes=len(data), explicit=True)
    assert not target.exists()
    assert not list(tmp_path.glob(".restore-cipher-*"))


def test_portable_stream_no_overwrite_and_no_partial_output(source, tmp_path):
    from engine.portable_stream_recovery import backup_file, restore_file
    path, data = source
    key = os.urandom(32)
    backup = tmp_path / "backup.enc"
    with pytest.raises(ValueError):
        backup_file(path, backup, PROJECT, NAME, key, max_total_bytes=len(data)-1)
    assert not backup.exists()
    with pytest.raises(RuntimeError, match="cancelled"):
        backup_file(path, backup, PROJECT, NAME, key, max_total_bytes=len(data), cancelled=lambda: True)
    assert not backup.exists()
    backup_file(path, backup, PROJECT, NAME, key, max_total_bytes=len(data))
    with pytest.raises(FileExistsError):
        backup_file(path, backup, PROJECT, NAME, key, max_total_bytes=len(data))
    target = tmp_path / "restored.vault"
    with pytest.raises(ValueError, match="authorization"):
        restore_file(backup, target, PROJECT, NAME, key, max_total_bytes=len(data))
    with pytest.raises(ValueError):
        restore_file(backup, target, PROJECT, "wrong.vault", key,
                     max_total_bytes=len(data), explicit=True)
    assert not target.exists()
    assert not list(tmp_path.glob(".restore-cipher-*"))


def test_portable_source_uses_no_dpapi_to_read(source, tmp_path, monkeypatch):
    from engine import encrypted_stream, portable_stream_recovery as recovery
    path, data = source
    key = os.urandom(32)
    backup = tmp_path / "backup.enc"
    recovery.backup_file(path, backup, PROJECT, NAME, key, max_total_bytes=len(data))
    def forbidden(*args):
        pytest.fail("Portable backup cannot require DPAPI to read")
    monkeypatch.setattr(encrypted_stream, "dpapi_unprotect", forbidden)
    _, resolve = recovery._portable_material(key)
    with backup.open("rb") as handle:
        chunks = encrypted_stream._iter_decrypt_stream(handle, PROJECT, NAME,
            max_total_bytes=len(data), magic=recovery.PORTABLE_MAGIC, resolve_key=resolve)
        assert b"".join(chunks) == data
