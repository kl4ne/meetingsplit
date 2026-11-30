"""Synthetic-only Windows publication and restart checks."""
import os
from pathlib import Path
import subprocess
import sys

import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows CNG/DPAPI only")
PROJECT = "a" * 32
OLD = {"transcript.txt": b"SYNTHETIC-PRIVATE-OLD-123456789"}
NEW = {"audio.bin": b"SYNTHETIC-PRIVATE-NEW-987654321" * 200, "transcript.txt": b"new synthetic transcript"}


def create(tmp_path):
    from qa.encrypted_atomic_publication import Vault
    vault = Vault.create(tmp_path / "vault", PROJECT)
    vault.publish(OLD)
    return vault


def test_roundtrip_and_no_plaintext(tmp_path):
    from qa.encrypted_atomic_publication import Vault
    vault = create(tmp_path)
    vault.publish(NEW)
    assert Vault(vault.root, PROJECT).recover() == NEW
    for path in vault.root.iterdir():
        assert path.is_file()
        raw = path.read_bytes()
        assert all(value not in raw for value in [*OLD.values(), *NEW.values(), b"transcript.txt"])
        if path.name != "writer.lock":
            assert raw.startswith(b"MSVLT002")


@pytest.mark.parametrize("point,expected", [
    ("ciphertext_flushed", OLD),
    ("object_published", OLD),
    ("before_pointer_replace", OLD),
    ("after_pointer_replace", NEW),
])
def test_fault_injection(tmp_path, point, expected):
    vault = create(tmp_path)
    def fault(step):
        if step == point:
            raise OSError("synthetic failure")
    with pytest.raises(OSError):
        vault.publish(NEW, fault=fault)
    assert vault.recover() == expected


@pytest.mark.parametrize("point,expected", [
    ("object_published", OLD),
    ("before_pointer_replace", OLD),
    ("after_pointer_replace", NEW),
])
def test_abrupt_exit_restart(tmp_path, point, expected):
    vault = create(tmp_path)
    command = (
        "import os,sys; from qa.encrypted_atomic_publication import Vault; "
        "v=Vault(sys.argv[1],sys.argv[2]); "
        "v.publish(" + repr(NEW) + ", fault=lambda s: os._exit(73) if s==sys.argv[3] else None)"
    )
    result = subprocess.run([sys.executable, "-c", command, str(vault.root), PROJECT, point], timeout=30)
    assert result.returncode == 73
    assert vault.recover() == expected
    for path in vault.root.iterdir():
        if path.name != "writer.lock":
            assert path.read_bytes().startswith(b"MSVLT002")


@pytest.mark.parametrize("damage", ["pointer", "missing_pointer", "object", "missing_object"])
def test_fail_closed(tmp_path, damage):
    vault = create(tmp_path)
    target = vault.root / "current.vault" if "pointer" in damage else next(p for p in vault.root.glob("*.vault") if p.name != "current.vault")
    if damage.startswith("missing"):
        target.unlink()
    else:
        data = bytearray(target.read_bytes())
        data[-1] ^= 1
        target.write_bytes(data)
    before = {p.name: p.read_bytes() for p in vault.root.iterdir()}
    with pytest.raises((ValueError, OSError)):
        vault.recover()
    with pytest.raises((ValueError, OSError)):
        vault.publish(NEW)
    assert {p.name: p.read_bytes() for p in vault.root.iterdir()} == before


def test_wrong_project_and_no_reinitialize(tmp_path):
    from qa.encrypted_atomic_publication import Vault
    vault = create(tmp_path)
    with pytest.raises(ValueError):
        Vault(vault.root, "b" * 32).recover()
    with pytest.raises(FileExistsError):
        Vault.create(vault.root, PROJECT)
    assert vault.recover() == OLD


def test_lock_contention(tmp_path):
    vault = create(tmp_path)
    with vault._lock():
        result = subprocess.run([sys.executable, "-c",
            "import sys; from qa.encrypted_atomic_publication import Vault; Vault(sys.argv[1],sys.argv[2]).recover()",
            str(vault.root), PROJECT], capture_output=True, timeout=30)
        assert result.returncode != 0
        assert b"PermissionError" in result.stderr or b"OSError" in result.stderr
    assert vault.recover() == OLD


def test_hardlink_rejected(tmp_path):
    vault = create(tmp_path)
    alias = tmp_path / "alias"
    os.link(vault.root / "current.vault", alias)
    with pytest.raises(ValueError):
        vault.recover()


def test_invalid_names_and_bounds(tmp_path):
    from qa.encrypted_atomic_publication import MAX_OBJECT
    vault = create(tmp_path)
    for objects in [{"../escape": b"x"}, {"a": b"x" * (MAX_OBJECT + 1)}, {"a": "plaintext string"}]:
        with pytest.raises(ValueError):
            vault.publish(objects)
    assert vault.recover() == OLD
