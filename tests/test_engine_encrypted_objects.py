"""Engine namespace and QA-format compatibility, synthetic only."""
import os
import pytest

pytestmark=pytest.mark.skipif(os.name!="nt",reason="Windows CNG/DPAPI only")


def test_engine_generation_compatible_with_qa(tmp_path,monkeypatch):
    from engine.encrypted_objects import EncryptedObjects,NAMESPACE
    from qa.encrypted_atomic_publication import Vault
    from desktop import storage
    monkeypatch.setattr(storage,"validate_local_folder",lambda p:p)
    obj=EncryptedObjects.create_internal(tmp_path)
    data={"manifest.json":b'{"synthetic":true}',"transcript.txt":b"PRIVATE-SYNTHETIC-SENTINEL"}
    obj.commit(data)
    reopened=EncryptedObjects.open_internal(tmp_path,obj.identity)
    assert reopened.snapshot()==data
    folder=tmp_path/(NAMESPACE+obj.identity)
    assert Vault(folder,obj.identity).recover()==data
    for file in folder.iterdir():
        assert data["transcript.txt"] not in file.read_bytes()


def test_no_fallback_on_corrupt_pointer(tmp_path,monkeypatch):
    from engine.encrypted_objects import EncryptedObjects,NAMESPACE
    from desktop import storage
    monkeypatch.setattr(storage,"validate_local_folder",lambda p:p)
    obj=EncryptedObjects.create_internal(tmp_path)
    obj.commit({"manifest.json":b"synthetic"})
    pointer=tmp_path/(NAMESPACE+obj.identity)/"current.vault"
    pointer.write_bytes(b"corrupt")
    with pytest.raises((ValueError,OSError)):
        EncryptedObjects.open_internal(tmp_path,obj.identity)
    with pytest.raises((ValueError,OSError)):
        obj.commit({"manifest.json":b"replacement"})
    assert pointer.read_bytes()==b"corrupt"


def test_legacy_rejects_engine_namespace(tmp_path,monkeypatch):
    from engine.encrypted_objects import EncryptedObjects,NAMESPACE
    from engine.storage_policy import require_legacy_location,StorageModeError
    from desktop import storage
    monkeypatch.setattr(storage,"validate_local_folder",lambda p:p)
    obj=EncryptedObjects.create_internal(tmp_path)
    with pytest.raises(StorageModeError):
        require_legacy_location(tmp_path/(NAMESPACE+obj.identity))
    for identity in ("../escape","x"*32,"A"*32,""):
        with pytest.raises(StorageModeError):
            EncryptedObjects.open_internal(tmp_path,identity)


def test_new_namespace_isolated_from_existing_files(tmp_path,monkeypatch):
    from engine.encrypted_objects import EncryptedObjects
    from desktop import storage
    monkeypatch.setattr(storage,"validate_local_folder",lambda p:p)
    existing=tmp_path/"MeetingSplit-legacy"
    existing.mkdir()
    sentinel=existing/"manifest.json"
    sentinel.write_bytes(b"original")
    obj=EncryptedObjects.create_internal(tmp_path)
    obj.commit({"manifest.json":b"new"})
    assert sentinel.read_bytes()==b"original"
