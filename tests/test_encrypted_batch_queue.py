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
    from engine.encrypted_batch import create_queue,update_entry,list_queues,load_queue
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


def _synthetic_wav(path,seconds):
    import struct
    import wave
    pcm=struct.pack("<160h",*range(160))*(seconds*100)
    with wave.open(str(path),"wb") as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(16000);out.writeframes(pcm)
    return path


def _fake_worker_class(fail_second=False):
    import hashlib
    import json
    import struct
    class FakeWorker:
        calls=[]
        failed=False
        def __init__(self,*_):pass
        def load(self,*_,**__):return "CPU"
        def transcribe(self,payload):
            size,=struct.unpack_from(">I",payload)
            meta=json.loads(payload[4:4+size])
            clip=meta["clip"]
            number=clip["number"]
            self.calls.append(number)
            if fail_second and number==2 and not type(self).failed:
                type(self).failed=True
                raise RuntimeError("synthetic worker failure; private path must not persist")
            pcm=payload[4+size:]
            return {"pcm_sha256":hashlib.sha256(pcm).hexdigest(),
                "rows":[{"start":clip["core_start_sample"]/16000,
                         "end":clip["core_end_sample"]/16000,
                         "text":f"encrypted queue transcript {number}","part":number}]}
        def close(self):pass
    return FakeWorker


def test_encrypted_queue_executes_and_reopens_without_plaintext(root,profile):
    import hashlib
    from engine.encrypted_batch import create_queue,run_queue,list_queues,load_queue
    from engine.encrypted_meeting import EncryptedMeeting
    from engine.encrypted_objects import NAMESPACE
    from engine.encrypted_transcription import open_existing_internal
    ffmpeg=Path(__file__).resolve().parents[1]/"bin"/"ffmpeg.exe"
    if not ffmpeg.is_file():pytest.skip("Pinned FFmpeg unavailable")
    source=_synthetic_wav(root/"PRIVATE-QUEUE-EXECUTION.wav",5)
    before=hashlib.sha256(source.read_bytes()).hexdigest()
    created=create_queue(profile,[source],settings(),expected_generation=profile.snapshot_versioned()[0])
    Fake=_fake_worker_class()
    Fake.calls=[]
    summaries=run_queue(profile,created["queue_id"],root,ffmpeg,root/"models",worker_factory=Fake)
    assert summaries[0]["status"]=="complete" and summaries[0]["complete"]==1
    entry=load_queue(profile,created["queue_id"])["entries"][0]
    assert entry["status"]=="complete"
    assert entry["project_id"] and open_existing_internal(root,entry["project_id"],
        source_sha256=entry["source_sha256"],source_bytes=entry["source_bytes"],
        model="tiny",language="en",preserve_quality=False,cpu_only=True)
    _,manifest,checkpoints=EncryptedMeeting.open_internal(root,entry["project_id"]).read()
    assert manifest["status"]=="complete" and len(checkpoints)==1 and Fake.calls==[1]
    run_queue(profile,created["queue_id"],root,ffmpeg,root/"models",worker_factory=Fake)
    assert Fake.calls==[1]
    assert hashlib.sha256(source.read_bytes()).hexdigest()==before
    profile_folder=root/("MeetingSplitProfile-"+profile.identity)
    meeting_folder=root/(NAMESPACE+entry["project_id"])
    for folder in (profile_folder,meeting_folder):
        for path in folder.rglob("*"):
            if path.is_file():
                raw=path.read_bytes()
                assert source.name.encode() not in raw
                assert str(source).encode() not in raw
                assert b"encrypted queue transcript" not in raw


def test_encrypted_queue_resumes_only_missing_transcription_window(root,profile):
    from engine.encrypted_batch import create_queue,run_queue,load_queue,list_queues
    from engine.encrypted_meeting import EncryptedMeeting
    ffmpeg=Path(__file__).resolve().parents[1]/"bin"/"ffmpeg.exe"
    if not ffmpeg.is_file():pytest.skip("Pinned FFmpeg unavailable")
    source=_synthetic_wav(root/"PRIVATE-QUEUE-RESUME.wav",65)
    created=create_queue(profile,[source],settings(),expected_generation=profile.snapshot_versioned()[0])
    Failing=_fake_worker_class(fail_second=True)
    Failing.calls=[];Failing.failed=False
    first=run_queue(profile,created["queue_id"],root,ffmpeg,root/"models",worker_factory=Failing)
    assert first[0]["status"]=="needs_review" and first[0]["failed"]==1
    entry=load_queue(profile,created["queue_id"])["entries"][0]
    assert entry["status"]=="failed" and entry["error_code"]=="worker_failed"
    _,manifest,checkpoints=EncryptedMeeting.open_internal(root,entry["project_id"]).read()
    assert manifest["status"]=="failed" and len(checkpoints)==1
    original_checkpoint=checkpoints[0]
    Resume=_fake_worker_class()
    Resume.calls=[]
    done=run_queue(profile,created["queue_id"],root,ffmpeg,root/"models",worker_factory=Resume)
    assert done[0]["status"]=="complete" and Resume.calls==[2]
    _,manifest,checkpoints=EncryptedMeeting.open_internal(root,entry["project_id"]).read()
    assert manifest["status"]=="complete" and len(checkpoints)==2 and checkpoints[0]==original_checkpoint


def test_completed_queue_entry_requires_completed_meeting_ledger(root,profile):
    import json
    from engine.encrypted_batch import create_queue,run_queue,load_queue
    from engine.encrypted_meeting import MANIFEST,EncryptedMeeting
    from engine.encrypted_objects import EncryptedObjects
    ffmpeg=Path(__file__).resolve().parents[1]/"bin"/"ffmpeg.exe"
    if not ffmpeg.is_file():pytest.skip("Pinned FFmpeg unavailable")
    source=_synthetic_wav(root/"PRIVATE-QUEUE-MISMATCH.wav",5)
    created=create_queue(profile,[source],settings(),expected_generation=profile.snapshot_versioned()[0])
    Fake=_fake_worker_class()
    run_queue(profile,created["queue_id"],root,ffmpeg,root/"models",worker_factory=Fake)
    entry=load_queue(profile,created["queue_id"])["entries"][0]
    store=EncryptedObjects.open_internal(root,entry["project_id"])
    generation,objects=store.snapshot_versioned()
    manifest=json.loads(objects[MANIFEST])
    manifest["status"]="failed"
    objects[MANIFEST]=json.dumps(manifest,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
    store.commit(objects,expected_generation=generation)
    with pytest.raises(ValueError,match="does not match its meeting ledger"):
        run_queue(profile,created["queue_id"],root,ffmpeg,root/"models",worker_factory=Fake)


def test_profile_allows_only_one_active_encrypted_batch_runner(root,profile):
    from engine import job
    from engine.encrypted_batch import run_queue
    with job._job_lock(profile._vault.root):
        with pytest.raises(RuntimeError,match="already in use"):
            run_queue(profile,"0"*32,root,root/"ffmpeg.exe",root/"models")
