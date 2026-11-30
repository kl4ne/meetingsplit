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


@pytest.mark.parametrize("field,value",[
    ("local_summary",True),("local_summary",False),("ollama_model","qwen3.5:9b"),
    ("provider","ollama"),("storage_mode","legacy"),("retry_minutes_folder","private"),
])
def test_protected_batch_rejects_legacy_ai_settings_before_io(field,value):
    from engine.encrypted_batch import create_queue

    class UntouchableProfile:
        def snapshot_versioned(self):
            pytest.fail("Unsupported protected settings must be rejected before vault access")

    settings={"model":"tiny","language":"en","preserve_quality":False,"cpu_only":True}
    settings[field]=value
    with pytest.raises(ValueError,match="Invalid encrypted batch settings"):
        create_queue(UntouchableProfile(),["unused-private.wav"],settings,expected_generation="unused")


def test_legacy_minutes_retry_rejects_protected_folder_before_ai(tmp_path,monkeypatch):
    folder=tmp_path/"MeetingSplit-private"
    folder.mkdir()
    (folder/"current.vault").write_bytes(b"synthetic-ciphertext")
    monkeypatch.setattr(job,"validate_local_folder",lambda p:p)
    def forbidden(*args,**kwargs):
        pytest.fail("Protected project must not reach legacy minutes execution")
    monkeypatch.setattr(job,"_retry_minutes_locked",forbidden)
    with pytest.raises(StorageModeError):
        job.retry_minutes(folder,tmp_path,lambda *_:None)
    assert sorted(p.name for p in folder.iterdir())==["current.vault"]
