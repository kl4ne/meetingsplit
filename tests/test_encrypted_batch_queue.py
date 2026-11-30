"""Encrypted batch queue ledger tests; no batch execution or plaintext ledger."""
import os
from pathlib import Path
import pytest
pytestmark=pytest.mark.skipif(os.name!="nt",reason="Windows CNG/DPAPI only")


@pytest.fixture
def profile(root):
    from engine.encrypted_profile import EncryptedProfile
    return EncryptedProfile.create_internal(root)


@pytest.fixture
def root(tmp_path,monkeypatch):
    from desktop import storage
    monkeypatch.setattr(storage,"validate_local_folder",lambda p:Path(p))
    return tmp_path


def settings():
    return {"model":"tiny","language":"en","preserve_quality":False,"cpu_only":True}


def sources(root):
    a=root/"PRIVATE-QUEUE-A.wav"
    b=root/"PRIVATE-QUEUE-B.wav"
    a.write_bytes(b"synthetic audio A"*100)
    b.write_bytes(b"synthetic audio B"*100)
    return a,b


def test_queue_roundtrip_and_no_plaintext_metadata(root,profile):
    from engine.encrypted_batch import create_queue,load_queue,list_queues
    from engine.encrypted_profile import PROFILE_NAMESPACE
    a,b=sources(root)
    generation=profile.snapshot_versioned()[0]
    created=create_queue(profile,[a,b],settings(),expected_generation=generation)
    reopened=profile.__class__.open_internal(root,profile.identity)
    queue=load_queue(reopened,created["queue_id"])
    assert [Path(e["source_path"]).name for e in queue["entries"]]==[a.name,b.name]
    summary=list_queues(reopened)[0]
    assert summary["total"]==2 and summary["queued"]==2
    assert "source_path" not in summary and a.name not in repr(summary)
    folder=root/(PROFILE_NAMESPACE+profile.identity)
    for path in folder.rglob("*"):
        if path.is_file():
            raw=path.read_bytes()
            assert a.name.encode() not in raw and b.name.encode() not in raw
            assert str(a).encode() not in raw and str(b).encode() not in raw


def test_queue_lifecycle_and_safe_error_codes(root,profile):
    from engine.encrypted_batch import create_queue,update_entry,list_queues
    a,b=sources(root)
    created=create_queue(profile,[a,b],settings(),expected_generation=profile.snapshot_versioned()[0])
    gen=profile.snapshot_versioned()[0]
    project=load_queue(profile,created["queue_id"])["entries"][0]["project_id"]
    result=update_entry(profile,created["queue_id"],1,"running",expected_generation=gen,project_id=project)
    gen=result["generation"]
    result=update_entry(profile,created["queue_id"],1,"complete",expected_generation=gen,project_id=project)
    gen=result["generation"]
    result=update_entry(profile,created["queue_id"],2,"running",expected_generation=gen)
    gen=result["generation"]
    result=update_entry(profile,created["queue_id"],2,"failed",expected_generation=gen,error_code="worker_failed")
    assert result["queue"]["status"]=="needs_review" and result["queue"]["failed"]==1
    gen=result["generation"]
    result=update_entry(profile,created["queue_id"],2,"queued",expected_generation=gen)
    assert result["queue"]["queued"]==1
    with pytest.raises(ValueError,match="safe error"):
        update_entry(profile,created["queue_id"],2,"failed",expected_generation=result["generation"],error_code="C:\\private\\recording.wav")


def test_queue_source_verification_detects_change(root,profile):
    from engine.encrypted_batch import create_queue,load_queue,verify_source
    a,b=sources(root)
    created=create_queue(profile,[a,b],settings(),expected_generation=profile.snapshot_versioned()[0])
    entry=load_queue(profile,created["queue_id"])["entries"][0]
    assert verify_source(entry)==a
    a.write_bytes(b"changed synthetic source")
    with pytest.raises(ValueError,match="identity changed|content changed"):
        verify_source(entry)


def test_duplicate_source_content_rejected(root,profile):
    from engine.encrypted_batch import create_queue
    a,b=sources(root)
    b.write_bytes(a.read_bytes())
    with pytest.raises(ValueError,match="Duplicate"):
        create_queue(profile,[a,b],settings(),expected_generation=profile.snapshot_versioned()[0])
    assert not profile.snapshot()


def test_legacy_queue_is_not_imported(root,profile):
    from engine.encrypted_batch import list_queues
    legacy=root/("MeetingSplitQueue-"+"a"*32)
    legacy.mkdir()
    (legacy/"queue.json").write_text('{"schema":1,"private":"legacy"}',encoding="utf-8")
    assert list_queues(profile)==[]
    assert (legacy/"queue.json").exists()


def test_stale_queue_generation_rejected(root,profile):
    from engine.encrypted_batch import create_queue,update_entry
    a,b=sources(root)
    initial=profile.snapshot_versioned()[0]
    created=create_queue(profile,[a,b],settings(),expected_generation=initial)
    with pytest.raises(ValueError,match="Stale"):
        update_entry(profile,created["queue_id"],1,"running",expected_generation=initial)
