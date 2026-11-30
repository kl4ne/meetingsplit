"""Synthetic Windows portable backup envelope tests."""
import os
import pytest

pytestmark=pytest.mark.skipif(os.name!="nt",reason="Windows CNG/DPAPI only")
PROJECT="a"*32
OBJECTS={"checkpoint.json":b"synthetic-private-transcript-12345","empty.bin":b"","audio.bin":b"x"*8192}


def test_roundtrip_independent_of_dpapi(monkeypatch):
    from qa import windows_cng_storage_probe as cng
    from qa.portable_recovery_envelope import seal,unseal,generate_key
    def forbidden(*args):
        raise AssertionError("Portable backup cannot depend on DPAPI")
    monkeypatch.setattr(cng,"dpapi_protect",forbidden)
    monkeypatch.setattr(cng,"dpapi_unprotect",forbidden)
    key=generate_key()
    a,b=seal(OBJECTS,PROJECT,key),seal(OBJECTS,PROJECT,key)
    assert a!=b
    assert unseal(a,PROJECT,key)==unseal(b,PROJECT,key)==OBJECTS
    assert key not in a and OBJECTS["checkpoint.json"] not in a and b"checkpoint.json" not in a


@pytest.mark.parametrize("kind",["key","project","header","ciphertext","tag","truncate","trailing"])
def test_reject_corruption(kind):
    from qa.portable_recovery_envelope import seal,unseal,generate_key,HEADER
    key=generate_key()
    data=bytearray(seal(OBJECTS,PROJECT,key))
    project=PROJECT
    if kind=="key":key=generate_key()
    elif kind=="project":project="b"*32
    elif kind=="header":data[30]^=1
    elif kind=="ciphertext":data[HEADER.size+3]^=1
    elif kind=="tag":data[-1]^=1
    elif kind=="truncate":del data[-1:]
    else:data.extend(b"x")
    with pytest.raises(ValueError):
        unseal(bytes(data),project,key)


@pytest.mark.parametrize("objects",[{},{"../escape":b"x"},{"name":"text"},{"x":b"x"*(2*1024*1024+1)}])
def test_invalid_objects(objects):
    from qa.portable_recovery_envelope import seal,generate_key
    with pytest.raises(ValueError):
        seal(objects,PROJECT,generate_key())


def test_new_vault_restore_and_no_overwrite(tmp_path):
    from qa.portable_recovery_envelope import seal,restore_new,generate_key
    from qa.encrypted_atomic_publication import Vault
    key=generate_key()
    backup=seal(OBJECTS,PROJECT,key)
    root=tmp_path/"restored"
    with pytest.raises(ValueError):
        restore_new(Vault,root,PROJECT,generate_key(),backup)
    assert not root.exists()
    vault=restore_new(Vault,root,PROJECT,key,backup)
    assert vault.recover()==OBJECTS
    before={p.name:p.read_bytes() for p in root.iterdir()}
    with pytest.raises(FileExistsError):
        restore_new(Vault,root,PROJECT,key,backup)
    assert {p.name:p.read_bytes() for p in root.iterdir()}==before
    assert all(OBJECTS["checkpoint.json"] not in data for data in before.values())


def test_recovery_key_size():
    from qa.portable_recovery_envelope import seal
    for key in (b"",b"password",b"x"*31,b"x"*33):
        with pytest.raises(ValueError):
            seal(OBJECTS,PROJECT,key)
