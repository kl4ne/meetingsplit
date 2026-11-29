"""Source-only real QtMultimedia WAV load and seek; no speaker output claim."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
import hashlib
import json
import wave
from pathlib import Path
import pytest
pytest.importorskip('PySide6')
from PySide6.QtCore import QUrl
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
from desktop.transcript_player import TranscriptPlayer
from engine.playback_source import verify_playback_source
import desktop.storage as storage


def wait_for(predicate,timeout_ms=10000):
    for _ in range(timeout_ms//50):
        if predicate():
            return True
        QTest.qWait(50)
    return predicate()


def test_real_qt_local_wav_duration_and_seek(tmp_path,monkeypatch):
    app=QApplication.instance() or QApplication([])
    monkeypatch.setattr(storage,'validate_local_folder',lambda p:Path(p).resolve(strict=True))
    folder=tmp_path/'MeetingSplit-player'
    folder.mkdir()
    source=tmp_path/'recording.wav'
    with wave.open(str(source),'wb') as w:
        w.setparams((1,2,16000,0,'NONE','not compressed'))
        w.writeframes(b'\0'*(16000*2*3))
    (folder/'manifest.json').write_text(json.dumps({'status':'complete','transcript_ready':True,
        'duration_seconds':3,'resume_signature':{'source_bytes':source.stat().st_size,
        'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest()}}),encoding='utf-8')
    panel=TranscriptPlayer(folder,lambda en,es:en)
    assert panel.player is not None, 'QtMultimedia must load on source QA runner'
    try:
        assert not panel.play.isEnabled()
        panel.player.setAudioOutput(None)
        panel.load_verified(verify_playback_source(folder,source))
        assert wait_for(lambda:panel.ready),panel.status.text()
        assert panel.player.source().isLocalFile()
        assert panel.player.duration()==3000
        panel.set_segment({'start':1.25,'end':2})
        assert panel.jump.isEnabled()
        panel.jump_to_segment()
        assert wait_for(lambda:abs(panel.player.position()-1250)<=50),panel.player.position()
        panel.speed.setCurrentIndex(2)
        assert panel.player.playbackRate()==pytest.approx(1.25)
        source.write_bytes(source.read_bytes()+b'\0')
        assert not panel.checked()
        assert not panel.play.isEnabled()
    finally:
        assert panel.shutdown()
        assert panel.player.source()==QUrl()
        panel.deleteLater()
        app.processEvents()
