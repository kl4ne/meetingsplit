"""Original WAV identity and timestamp mapping; no audio hardware needed."""
import hashlib
import json
import wave
from pathlib import Path

import pytest

from engine import playback_source as playback
from engine.control import Cancellation, JobCancelled
import desktop.storage as storage


@pytest.fixture
def recording(tmp_path,monkeypatch):
    monkeypatch.setattr(storage,'validate_local_folder',lambda p:Path(p).resolve(strict=True))
    folder=tmp_path/'MeetingSplit-playback'
    folder.mkdir()
    source=tmp_path/'original.wav'
    with wave.open(str(source),'wb') as w:
        w.setparams((1,2,8000,0,'NONE','not compressed'))
        w.writeframes(b'\0'*(8000*2*3))
    digest=hashlib.sha256(source.read_bytes()).hexdigest()
    manifest={'status':'complete','transcript_ready':True,'duration_seconds':3.0,
        'resume_signature':{'source_sha256':digest,'source_bytes':source.stat().st_size}}
    (folder/'manifest.json').write_text(json.dumps(manifest),encoding='utf-8')
    return folder,source,manifest


def test_verified_original_and_exact_seek(recording):
    folder,source,manifest=recording
    result=playback.verify_playback_source(folder,source)
    assert result.path==source.resolve()
    assert result.duration_ms==3000
    assert result.source_sha256==manifest['resume_signature']['source_sha256']
    assert playback.segment_position_ms({'start':1.234,'end':2.0},3000)==1234
    playback.verify_unchanged(result)


def test_wrong_recording_rejected(recording):
    folder,source,_=recording
    original=source.read_bytes()
    source.write_bytes(original[:-1]+b'\x01')
    with pytest.raises(ValueError,match='differs from the original'):
        playback.verify_playback_source(folder,source)


def test_changed_source_after_verification(recording):
    folder,source,_=recording
    result=playback.verify_playback_source(folder,source)
    source.write_bytes(source.read_bytes()+b'\0')
    with pytest.raises(ValueError):
        playback.verify_unchanged(result)


def test_duration_mismatch_rejected(recording):
    folder,source,manifest=recording
    manifest['duration_seconds']=4.0
    (folder/'manifest.json').write_text(json.dumps(manifest),encoding='utf-8')
    with pytest.raises(ValueError,match='duration differs'):
        playback.verify_playback_source(folder,source)


def test_cancelled_verification(recording):
    folder,source,_=recording
    task=Cancellation();task.cancel()
    with pytest.raises(JobCancelled):
        playback.verify_playback_source(folder,source,task)


@pytest.mark.parametrize('segment',[{'start':-1,'end':1},{'start':2,'end':1},
    {'start':float('nan'),'end':1},{'start':1,'end':float('inf')},
    {'start':3,'end':4},{'start':True,'end':2}])
def test_invalid_seek_rejected(segment):
    with pytest.raises(ValueError):
        playback.segment_position_ms(segment,3000)
