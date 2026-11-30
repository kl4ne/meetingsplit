"""Synthetic only; Windows directory publication semantics."""
import os
import subprocess
import sys
import pytest

pytestmark=pytest.mark.skipif(os.name!="nt",reason="Windows CNG/DPAPI only")
PROJECT="a"*32
OBJECTS={"transcript.txt":b"SYNTHETIC-PRIVATE-TRANSCRIPT","audio.bin":b"audio"*1000}


def fixture():
    from qa.portable_recovery_envelope import seal,generate_key
    key=generate_key()
    return key,seal(OBJECTS,PROJECT,key)


@pytest.mark.parametrize("point",["initialized","ciphertext_flushed","object_published","before_pointer_replace","after_pointer_replace","verified"])
def test_failed_restore_not_visible(tmp_path,point):
    from qa.atomic_restore_migration import atomic_restore
    key,backup=fixture()
    dest=tmp_path/"restored"
    def fault(step):
        if step==point:
            raise OSError("synthetic interruption")
    with pytest.raises(OSError):
        atomic_restore(backup,dest,PROJECT,key,fault=fault)
    assert not dest.exists()
    assert not list(tmp_path.iterdir())


def test_uncertain_publication_is_complete(tmp_path):
    from qa.atomic_restore_migration import atomic_restore
    from qa.encrypted_atomic_publication import Vault
    key,backup=fixture()
    dest=tmp_path/"restored"
    def fault(step):
        if step=="published":
            raise OSError("synthetic lost acknowledgement")
    with pytest.raises(OSError):
        atomic_restore(backup,dest,PROJECT,key,fault=fault)
    assert Vault(dest,PROJECT).recover()==OBJECTS
    with pytest.raises(FileExistsError):
        atomic_restore(backup,dest,PROJECT,key)


@pytest.mark.parametrize("point",["verified","published"])
def test_abrupt_process_exit(tmp_path,point):
    from qa.encrypted_atomic_publication import Vault
    key,backup=fixture()
    # Synthetic key and fixture passed over stdin, not command-line.
    script=("import os,sys; from qa.atomic_restore_migration import atomic_restore; "
            "data=sys.stdin.buffer.read(); "
            "atomic_restore(data[32:],sys.argv[1],sys.argv[2],data[:32],"
            "fault=lambda s: os._exit(71) if s==sys.argv[3] else None)")
    dest=tmp_path/"restored"
    result=subprocess.run([sys.executable,"-c",script,str(dest),PROJECT,point],input=key+backup,timeout=30)
    assert result.returncode==71
    if point=="published":
        assert Vault(dest,PROJECT).recover()==OBJECTS
    else:
        assert not dest.exists()
    for path in tmp_path.rglob("*"):
        if path.is_file():
            raw=path.read_bytes()
            assert raw==b"0" or raw.startswith(b"MSVLT002")
            assert OBJECTS["transcript.txt"] not in raw


def test_wrong_key_no_stage(tmp_path):
    from qa.atomic_restore_migration import atomic_restore
    key,backup=fixture()
    with pytest.raises(ValueError):
        atomic_restore(backup,tmp_path/"restored",PROJECT,b"x"*32)
    assert not list(tmp_path.iterdir())


def test_migrate_requires_consent_and_preserves_source(tmp_path):
    from qa.atomic_restore_migration import migrate_copy
    from qa.portable_recovery_envelope import generate_key,unseal
    src=tmp_path/"source";src.mkdir()
    for name,data in OBJECTS.items():(src/name).write_bytes(data)
    key=generate_key()
    dest=tmp_path/"dest"
    with pytest.raises(ValueError):
        migrate_copy(src,dest,PROJECT,key)
    assert not dest.exists()
    vault,backup=migrate_copy(src,dest,PROJECT,key,explicit=True)
    assert vault.recover()==unseal(backup,PROJECT,key)==OBJECTS
    assert {p.name:p.read_bytes() for p in src.iterdir()}==OBJECTS
    with pytest.raises(FileExistsError):
        migrate_copy(src,dest,PROJECT,key,explicit=True)


def test_source_change_aborts_publication(tmp_path):
    from qa.atomic_restore_migration import migrate_copy
    from qa.portable_recovery_envelope import generate_key
    src=tmp_path/"source";src.mkdir()
    (src/"a.txt").write_bytes(b"old")
    def fault(step):
        if step=="verified":(src/"a.txt").write_bytes(b"new")
    with pytest.raises(ValueError):
        migrate_copy(src,tmp_path/"dest",PROJECT,generate_key(),explicit=True,fault=fault)
    assert not (tmp_path/"dest").exists()
    assert (src/"a.txt").read_bytes()==b"new"


def test_migration_rejects_directory_and_hardlink(tmp_path):
    from qa.atomic_restore_migration import migrate_copy
    from qa.portable_recovery_envelope import generate_key
    src=tmp_path/"source";src.mkdir()
    (src/"nested").mkdir()
    with pytest.raises(ValueError):
        migrate_copy(src,tmp_path/"dest",PROJECT,generate_key(),explicit=True)
    (src/"nested").rmdir()
    outside=tmp_path/"outside";outside.write_bytes(b"x")
    os.link(outside,src/"alias")
    with pytest.raises(ValueError):
        migrate_copy(src,tmp_path/"dest",PROJECT,generate_key(),explicit=True)
    assert outside.read_bytes()==b"x"
