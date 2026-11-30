"""Windows integration: recover profile and queue only against matching meetings."""
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows CNG/DPAPI only")


@pytest.fixture
def profile_data(tmp_path, monkeypatch):
    from desktop import storage
    from engine.encrypted_profile import EncryptedProfile
    from engine.encrypted_batch import create_queue, load_queue
    from engine.encrypted_dictionary import load_dictionary, save_dictionary
    monkeypatch.setattr(storage, "validate_local_folder", lambda p: Path(p))
    root, target = tmp_path / "source", tmp_path / "target"
    root.mkdir()
    target.mkdir()
    profile = EncryptedProfile.create_internal(root)
    source = root / "PRIVATE-QUEUE-RECORDING.wav"
    source.write_bytes(b"synthetic original recording")
    settings = {"model":"tiny","language":"en","preserve_quality":False,"cpu_only":True}
    initial = load_dictionary(profile)
    save_dictionary(profile, [{"from":"PRIVATE-TERM","to":"CORRECTED-TERM"}],
        expected_generation=initial["generation"], expected_hash=None)
    queue_id = create_queue(profile,[source],settings,
        expected_generation=profile.snapshot_versioned()[0])["queue_id"]
    queue = load_queue(profile,queue_id)
    return root,target,profile,queue_id,queue


def _admit_complete(root, profile, queue_id, queue):
    from engine.encrypted_batch import update_entry
    from engine.encrypted_meeting import EncryptedMeeting
    from engine.encrypted_objects import NAMESPACE
    from engine.encrypted_transcription import _settings, _settings_hash
    from engine.encrypted_media import SOURCE, INDEX, _write_index
    from engine.encrypted_media_decode import FragmentSink
    from engine.encrypted_stream import encrypt_stream
    entry = queue["entries"][0]
    identity = entry["project_id"]
    settings = queue["settings"]
    original = Path(entry["source_path"]).read_bytes()
    pcm = b"\x01\x00"*16000
    m = EncryptedMeeting.create_internal(root, project_id=identity,
        source_name=Path(entry["source_path"]).name, source_sha256=entry["source_sha256"],
        source_bytes=entry["source_bytes"],
        settings_sha256=_settings_hash(_settings(settings["model"],settings["language"],
            settings["preserve_quality"],settings["cpu_only"],settings.get("model_identity"))),
        duration_seconds=1,part_count=1)
    media = root/(NAMESPACE+identity)/"media"
    batch = "c"*32
    (media/batch).mkdir(parents=True)
    with (media/SOURCE).open("xb") as out:
        encrypt_stream(io.BytesIO(original),out,identity,SOURCE)
    sink=FragmentSink(media/batch,identity+"-"+batch,frames=8000,max_pcm=len(pcm))
    sink.write(pcm)
    manifest=sink.finish()
    with (media/batch/"manifest.vault").open("xb") as out:
        encrypt_stream(io.BytesIO(json.dumps(manifest).encode()),out,identity+"-"+batch,"manifest.vault")
    _write_index(media/INDEX,identity,{"schema":1,"batch_id":batch,
        "source_sha256":entry["source_sha256"],"source_bytes":entry["source_bytes"],
        "samples":16000,"pcm_sha256":hashlib.sha256(pcm).hexdigest()})
    generation=m.append({"part":1,"request_sha256":"d"*64,
        "pcm_sha256":hashlib.sha256(pcm).hexdigest(),
        "rows":[{"part":1,"start":0,"end":1,"text":"PRIVATE-TRANSCRIPT"}]},
        expected_generation=m.read()[0])
    m.set_status("complete",expected_generation=generation)
    update_entry(profile,queue_id,1,"running",expected_generation=profile.snapshot_versioned()[0])
    update_entry(profile,queue_id,1,"complete",expected_generation=profile.snapshot_versioned()[0])
    return m


def test_pending_queue_and_dictionary_profile_roundtrip(profile_data):
    from engine.portable_profile_recovery import backup_profile,restore_profile
    from engine.encrypted_batch import load_queue
    from engine.encrypted_dictionary import load_dictionary
    root,target,profile,queue_id,queue=profile_data
    key=os.urandom(32)
    before=profile.snapshot()
    backup=backup_profile(root,profile.identity,key)
    assert b"PRIVATE-TERM" not in backup and b"PRIVATE-QUEUE-RECORDING" not in backup
    restored=restore_profile(target,profile.identity,key,backup,explicit=True)
    assert restored.snapshot()==before==profile.snapshot()
    assert load_queue(restored,queue_id)==queue
    assert load_dictionary(restored)["rules"]==[{"from":"PRIVATE-TERM","to":"CORRECTED-TERM"}]
    for path in target.rglob("*"):
        if path.is_file():
            assert b"PRIVATE-QUEUE-RECORDING" not in path.read_bytes()


def test_completed_queue_requires_exact_restored_meeting(profile_data):
    from engine.portable_profile_recovery import backup_profile,restore_profile
    from engine.encrypted_objects import NAMESPACE
    from engine.encrypted_profile import PROFILE_NAMESPACE
    from engine.encrypted_meeting import EncryptedMeeting
    root,target,profile,queue_id,queue=profile_data
    m=_admit_complete(root,profile,queue_id,queue)
    key=os.urandom(32)
    backup=backup_profile(root,profile.identity,key)
    with pytest.raises(ValueError,match="missing"):
        restore_profile(target,profile.identity,key,backup,explicit=True)
    assert list(target.iterdir())==[]
    # Same-account ciphertext fixture stands in for a separately restored meeting;
    # cross-account integration is outside this test's scope.
    folder=NAMESPACE+m.identity
    shutil.copytree(root/folder,target/folder)
    changed=EncryptedMeeting.open_internal(target,m.identity)
    original=changed._store.snapshot()
    gen=changed._store.snapshot_versioned()[0]
    objects=dict(original)
    meta=json.loads(objects["manifest.json"])
    meta["source_name"]="DIFFERENT-SYNTHETIC-NAME"
    objects["manifest.json"]=json.dumps(meta).encode()
    changed._store.commit(objects,expected_generation=gen)
    with pytest.raises(ValueError,match="receipts differ"):
        restore_profile(target,profile.identity,key,backup,explicit=True)
    assert not (target/(PROFILE_NAMESPACE+profile.identity)).exists()
    changed._store.commit(original,expected_generation=changed._store.snapshot_versioned()[0])
    restored=restore_profile(target,profile.identity,key,backup,explicit=True)
    assert restored.snapshot()==profile.snapshot()


def test_refuse_running_and_missing_complete_queue(profile_data):
    from engine.portable_profile_recovery import backup_profile
    from engine.encrypted_batch import update_entry
    root,_,profile,queue_id,_=profile_data
    key=os.urandom(32)
    update_entry(profile,queue_id,1,"running",expected_generation=profile.snapshot_versioned()[0])
    with pytest.raises(ValueError,match="active queue"):
        backup_profile(root,profile.identity,key)
    update_entry(profile,queue_id,1,"complete",expected_generation=profile.snapshot_versioned()[0])
    with pytest.raises(ValueError,match="missing"):
        backup_profile(root,profile.identity,key)


def test_restore_refuses_wrong_key_existing_profile_and_interruption(profile_data):
    from engine.portable_profile_recovery import backup_profile,restore_profile
    from engine.encrypted_profile import EncryptedProfile
    root,target,profile,_,_=profile_data
    key=os.urandom(32)
    backup=backup_profile(root,profile.identity,key)
    with pytest.raises(ValueError,match="authorization"):
        restore_profile(target,profile.identity,key,backup)
    with pytest.raises(ValueError):
        restore_profile(target,profile.identity,os.urandom(32),backup,explicit=True)
    def interrupted(step):
        if step=="verified":
            raise RuntimeError("synthetic interruption")
    with pytest.raises(RuntimeError,match="interruption"):
        restore_profile(target,profile.identity,key,backup,explicit=True,fault=interrupted)
    assert list(target.iterdir())==[]
    other=EncryptedProfile.create_internal(target)
    with pytest.raises(ValueError,match="existing"):
        restore_profile(target,profile.identity,key,backup,explicit=True)
    assert other.snapshot()=={} and len(list(target.iterdir()))==1
