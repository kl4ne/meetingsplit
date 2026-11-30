"""Windows encrypted playback and explicit plaintext export tests."""
import hashlib
import json
import os
import struct
import wave
from pathlib import Path

import pytest
pytestmark=pytest.mark.skipif(os.name!="nt",reason="Windows CNG/DPAPI only")


@pytest.fixture
def completed(tmp_path,monkeypatch):
    from desktop import storage
    monkeypatch.setattr(storage,"validate_local_folder",lambda p:Path(p))
    ffmpeg=Path(__file__).resolve().parents[1]/"bin"/"ffmpeg.exe"
    if not ffmpeg.is_file():pytest.skip("Pinned FFmpeg unavailable")
    source=tmp_path/"synthetic.wav"
    pcm=struct.pack("<160h",*range(160))*6500
    with wave.open(str(source),"wb") as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(16000);out.writeframes(pcm)
    from engine.encrypted_transcription import create_internal,run_internal
    identity=create_internal(tmp_path,source,ffmpeg,model="tiny",language="en",cpu_only=True)
    class FakeWorker:
        def __init__(self,*_):pass
        def load(self,*_,**__):return "CPU"
        def transcribe(self,payload):
            n,=struct.unpack_from(">I",payload)
            meta=json.loads(payload[4:4+n]);clip=meta["clip"]
            return {"pcm_sha256":hashlib.sha256(payload[4+n:]).hexdigest(),
                "rows":[{"start":clip["core_start_sample"]/16000,
                         "end":clip["core_end_sample"]/16000,
                         "text":"encrypted synthetic transcript","part":clip["number"]}]}
        def close(self):pass
    run_internal(tmp_path,identity,tmp_path/"models",cpu_only=True,worker_factory=FakeWorker)
    return tmp_path,identity,source,pcm


def test_seekable_wav_stream_header_and_random_access(completed):
    from engine.encrypted_media import open_internal
    from engine.encrypted_playback import EncryptedWavStream
    root,identity,source,pcm=completed
    stream=EncryptedWavStream(open_internal(root,identity))
    header=stream.read(44)
    assert len(header)==44 and header[:4]==b"RIFF" and header[8:12]==b"WAVE"
    assert stream.size()==44+len(pcm)
    assert stream.read(101)==pcm[:101]
    stream.seek(44+30000)
    assert stream.read(8192)==pcm[15000*2:15000*2+8192]
    stream.seek(44+len(pcm)-200)
    assert stream.read(400)==pcm[-200:]
    assert stream.read(10)==b""
    stream.close()
    with pytest.raises(ValueError):
        stream.read(1)


def test_qiodevice_seekable_without_plaintext_file(completed):
    from engine.encrypted_media import open_internal
    from desktop.encrypted_playback import EncryptedPcmQIODevice
    root,identity,source,pcm=completed
    device=EncryptedPcmQIODevice(open_internal(root,identity))
    assert device.isOpen() and not device.isSequential()
    assert device.size()==44+len(pcm)
    assert device.read(44)[:4]==b"RIFF"
    assert device.seek(44+50000)
    assert device.read(400)==pcm[25000*2:25000*2+400]
    device.close()
    assert not device.isOpen()
    assert not list((root/("MeetingSplitVault-"+identity)).rglob("*.wav"))


def test_explicit_audio_export_and_no_overwrite(completed):
    from engine.encrypted_playback import export_plaintext_audio
    root,identity,source,pcm=completed
    target=root/"user-export.wav"
    with pytest.raises(PermissionError):
        export_plaintext_audio(root,identity,target)
    assert not target.exists()
    result=export_plaintext_audio(root,identity,target,confirm_plaintext=True)
    assert result["plaintext_export"] and result["path"]==target
    with wave.open(str(target),"rb") as inp:
        assert inp.getframerate()==16000 and inp.getnframes()==len(pcm)//2
        assert inp.readframes(inp.getnframes())==pcm
    with pytest.raises(FileExistsError):
        export_plaintext_audio(root,identity,target,confirm_plaintext=True)
    assert source.exists()


def test_explicit_transcript_export(completed):
    from engine.encrypted_playback import export_plaintext_transcript
    root,identity,source,pcm=completed
    target=root/"transcript.txt"
    with pytest.raises(PermissionError):
        export_plaintext_transcript(root,identity,target)
    result=export_plaintext_transcript(root,identity,target,confirm_plaintext=True)
    assert result["segments"]==2 and "encrypted synthetic transcript" in target.read_text()
    assert result["plaintext_export"]
