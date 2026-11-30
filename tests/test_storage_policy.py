"""The disabled encrypted path must never fall back to plaintext."""
import pytest
from engine.storage_policy import require_legacy,require_legacy_location,StorageModeError
from engine import job,batch_processing,meeting_history


@pytest.mark.parametrize("value",["encrypted","unknown",None,False,1,{},[]])
def test_unavailable_mode_rejected_before_io(value):
    config={"storage_mode":value}
    with pytest.raises(StorageModeError):
        require_legacy(config)
    with pytest.raises(StorageModeError):
        job.run_job(config,lambda *_:None)
    with pytest.raises(StorageModeError):
        batch_processing.create_batch(None,[],config)


def test_legacy_default_and_explicit():
    require_legacy({})
    require_legacy({"storage_mode":"legacy"})


@pytest.mark.parametrize("name",["MeetingSplitVault-abc",".restore-cipher-abc",".media-cipher-abc"])
def test_reserved_namespace(tmp_path,name):
    with pytest.raises(StorageModeError):
        require_legacy_location(tmp_path/name/"child")


def test_vault_marker_blocks_legacy_manifest(tmp_path):
    folder=tmp_path/"MeetingSplit-synthetic"
    folder.mkdir()
    (folder/"current.vault").write_bytes(b"synthetic-ciphertext")
    (folder/"manifest.json").write_text('{"status":"complete"}')
    with pytest.raises(StorageModeError):
        job._read_manifest(folder)
    with pytest.raises(StorageModeError):
        meeting_history._entry(tmp_path,folder)
    with pytest.raises(StorageModeError):
        require_legacy_location(folder/"nested")
    assert (folder/"current.vault").read_bytes()==b"synthetic-ciphertext"


def test_regular_legacy_folder_is_unchanged(tmp_path):
    assert require_legacy_location(tmp_path)==tmp_path
    folder=tmp_path/"MeetingSplit-synthetic"
    folder.mkdir()
    (folder/"manifest.json").write_text('{"status":"complete"}')
    assert job._read_manifest(folder)=={"status":"complete"}


def test_reject_protected_data_root_before_writes(tmp_path,monkeypatch):
    from desktop import storage
    monkeypatch.setattr(storage,"validate_local_folder",lambda p:p)
    root=tmp_path/"MeetingSplitVault-test"
    root.mkdir()
    with pytest.raises(StorageModeError):
        storage.configure_data_root(root)
    assert not list(root.iterdir())
