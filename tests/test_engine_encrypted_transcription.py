"""Windows-only internal encrypted inference tests; synthetic audio only."""
import hashlib
import json
import os
import struct
import wave
from pathlib import Path

import pytest
pytestmark=pytest.mark.skipif(os.name!="nt",reason="Windows CNG/DPAPI only")


class FakeWorker:
    calls=[]
    def __init__(self,cache,cancel):
        self.cache=cache
    def load(self,model,cache,**kwargs):
        return "CPU"
    def transcribe(self,payload):
        n,=struct.unpack_from(">I",payload)
        meta=json.loads(payload[4:4+n])
        clip=meta["clip"]
        self.calls.append(clip["number"])
        return {"pcm_sha256":hashlib.sha256(payload[4+n:]).hexdigest(),
            "rows":[{"start":clip["core_start_sample"]/16000,
                     "end":clip["core_end_sample"]/16000,
                     "text":f"synthetic window {clip['number']}",
                     "part":clip["number"]}]}
    def close(self):
        pass


@pytest.fixture
def project(tmp_path,monkeypatch):
    from desktop import storage
    monkeypatch.setattr(storage,"validate_local_folder",lambda p:Path(p))
    ffmpeg=Path(__file__).resolve().parents[1]/"bin"/"ffmpeg.exe"
    if not ffmpeg.is_file():
        pytest.skip("Pinned FFmpeg unavailable")
    source=tmp_path/"synthetic.wav"
    pcm=struct.pack("<160h",*range(160))*6500
    with wave.open(str(source),"wb") as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(16000);out.writeframes(pcm)
    from engine.encrypted_transcription import create_internal
    identity=create_internal(tmp_path,source,ffmpeg,model="tiny",language="en",cpu_only=True)
    return tmp_path,identity,source,ffmpeg


def test_internal_transcription_checkpoint_resume(project,tmp_path):
    from engine.encrypted_transcription import run_internal,SimulatedInterruption
    root,identity,source,ffmpeg=project
    FakeWorker.calls=[]
    with pytest.raises(SimulatedInterruption):
        run_internal(root,identity,tmp_path/"models",cpu_only=True,worker_factory=FakeWorker,interrupt_after=1)
    assert FakeWorker.calls==[1]
    FakeWorker.calls=[]
    rows=run_internal(root,identity,tmp_path/"models",cpu_only=True,worker_factory=FakeWorker)
    assert FakeWorker.calls==[2]
    assert [r["part"] for r in rows]==[1,2]
    FakeWorker.calls=[]
    assert run_internal(root,identity,tmp_path/"models",cpu_only=True,worker_factory=FakeWorker)==rows
    assert FakeWorker.calls==[]
    from engine.encrypted_meeting import EncryptedMeeting
    _,manifest,completed=EncryptedMeeting.open_internal(root,identity).read()
    assert manifest["status"]=="complete" and len(completed)==2
    folder=root/("MeetingSplitVault-"+identity)
    for path in folder.rglob("*"):
        if path.is_file():
            raw=path.read_bytes()
            assert raw==b"0" or raw.startswith(b"MSVLT002")
            assert b"synthetic window" not in raw


def test_original_ciphertext_reauthenticated_on_reopen(project):
    from engine.encrypted_media import open_internal,SOURCE
    root,identity,source,ffmpeg=project
    path=root/("MeetingSplitVault-"+identity)/"media"/SOURCE
    raw=bytearray(path.read_bytes());raw[-1]^=1;path.write_bytes(raw)
    with pytest.raises(ValueError):
        open_internal(root,identity)


def test_source_original_unchanged(project):
    from engine.encrypted_media import open_internal
    root,identity,source,ffmpeg=project
    before=source.read_bytes()
    open_internal(root,identity)
    assert source.read_bytes()==before
