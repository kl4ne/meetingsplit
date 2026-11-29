"""Focused staging integrity tests: fake encoder, no model/network."""
import json
import os
from pathlib import Path

import pytest
from engine import audio, inference_worker as worker
from engine.control import Cancellation, JobCancelled
from engine.planning import Clip


@pytest.fixture
def encoder(monkeypatch, tmp_path):
    source = tmp_path/'source.wav'
    source.write_bytes(b'original audio')
    target = tmp_path/'parte_01.wav'
    clip = Clip(1, 0, 1, 0, 1)
    monkeypatch.setattr(audio, 'bundled_exe', lambda name: name)
    monkeypatch.setattr(audio, 'probe', lambda path: 1.0)
    monkeypatch.setattr(audio, '_run', lambda args, **kw: Path(args[-1]).write_bytes(b'encoded'))
    return source, target, clip


def test_audio_legacy_partial_preserved(encoder):
    source, target, clip = encoder
    legacy = target.with_suffix('.wav.partial')
    legacy.write_bytes(b'unrelated partial')
    audio.export_clip(source, target, clip, 'wav')
    assert legacy.exists() and legacy.read_bytes() == b'unrelated partial'
    assert target.read_bytes() == b'encoded'
    assert source.read_bytes() == b'original audio'
    assert not list(target.parent.glob('.audio-*'))


def test_audio_legacy_dangling_link_not_followed(encoder):
    source, target, clip = encoder
    legacy = target.with_suffix('.wav.partial')
    outside = target.parent/'missing-outside.wav'
    try:
        legacy.symlink_to(outside)
    except (OSError, NotImplementedError) as exc:
        pytest.skip(f'Symlink unavailable: {exc}')
    audio.export_clip(source, target, clip, 'wav')
    assert legacy.is_symlink()
    assert not outside.exists()
    assert target.read_bytes() == b'encoded'
    assert not list(target.parent.glob('.audio-*'))


def test_audio_rejects_existing_destination_before_encoder(encoder, monkeypatch):
    source, target, clip = encoder
    target.write_bytes(b'previous audio')
    monkeypatch.setattr(audio, '_run', lambda *a, **k: pytest.fail('encoder must not run'))
    with pytest.raises(FileExistsError):
        audio.export_clip(source, target, clip, 'wav')
    assert target.read_bytes() == b'previous audio'
    assert not list(target.parent.glob('.audio-*'))


def test_audio_rejects_destination_dangling_link(encoder, monkeypatch):
    source, target, clip = encoder
    outside = target.parent/'missing.wav'
    try:
        target.symlink_to(outside)
    except (OSError, NotImplementedError) as exc:
        pytest.skip(f'Symlink unavailable: {exc}')
    monkeypatch.setattr(audio, '_run', lambda *a, **k: pytest.fail('encoder must not run'))
    with pytest.raises(FileExistsError):
        audio.export_clip(source, target, clip, 'wav')
    assert target.is_symlink() and not outside.exists()


def test_audio_cancel_after_encoder_preserves_no_new_output(encoder, monkeypatch):
    source, target, clip = encoder
    task = Cancellation()
    def finish(args, **kw):
        Path(args[-1]).write_bytes(b'encoded')
        task.cancel()
    monkeypatch.setattr(audio, '_run', finish)
    with pytest.raises(JobCancelled):
        audio.export_clip(source, target, clip, 'wav', cancel=task)
    assert not target.exists()
    assert not list(target.parent.glob('.audio-*'))
    assert source.read_bytes() == b'original audio'


def test_audio_failed_probe_cleans_own_directory(encoder, monkeypatch):
    source, target, clip = encoder
    def fail(path):
        raise RuntimeError('simulated probe failure')
    monkeypatch.setattr(audio, 'probe', fail)
    with pytest.raises(RuntimeError, match='probe failure'):
        audio.export_clip(source, target, clip, 'wav')
    assert not target.exists()
    assert not list(target.parent.glob('.audio-*'))


def test_audio_destination_appearing_during_encoding_is_preserved(encoder, monkeypatch):
    source, target, clip = encoder
    def finish(args, **kw):
        Path(args[-1]).write_bytes(b'encoded')
        target.write_bytes(b'concurrent result')
    monkeypatch.setattr(audio, '_run', finish)
    with pytest.raises(FileExistsError):
        audio.export_clip(source, target, clip, 'wav')
    assert target.read_bytes() == b'concurrent result'
    assert not list(target.parent.glob('.audio-*'))


def test_ipc_legacy_tmp_preserved(tmp_path):
    target = tmp_path/'request.json'
    legacy = target.with_suffix('.tmp')
    legacy.write_bytes(b'unrelated staging')
    worker._atomic(target, {'text': 'Reunión 123'})
    assert legacy.exists() and legacy.read_bytes() == b'unrelated staging'
    assert json.loads(target.read_text(encoding='utf-8')) == {'text': 'Reunión 123'}
    assert not list(tmp_path.glob('.ipc-*.tmp'))


def test_ipc_legacy_hardlink_does_not_overwrite_original(tmp_path):
    target = tmp_path/'response.json'
    source = tmp_path/'unrelated.txt'
    source.write_bytes(b'original')
    legacy = target.with_suffix('.tmp')
    try:
        os.link(source, legacy)
    except (OSError, NotImplementedError) as exc:
        pytest.skip(f'Hardlink unavailable: {exc}')
    worker._atomic(target, {'ok': True})
    assert source.read_bytes() == b'original'
    assert legacy.read_bytes() == b'original'
    assert json.loads(target.read_text(encoding='utf-8')) == {'ok': True}


def test_ipc_invalid_serialization_preserves_previous_message(tmp_path):
    target = tmp_path/'response.json'
    worker._atomic(target, {'ok': True})
    previous = target.read_bytes()
    with pytest.raises(TypeError):
        worker._atomic(target, {'not_serializable': object()})
    assert target.read_bytes() == previous
    assert not list(tmp_path.glob('.ipc-*.tmp'))


def test_ipc_failed_replacement_preserves_previous_message(tmp_path, monkeypatch):
    target = tmp_path/'response.json'
    worker._atomic(target, {'ok': True})
    previous = target.read_bytes()
    def fail(self, dest):
        raise PermissionError('simulated locked response')
    monkeypatch.setattr(Path, 'replace', fail)
    with pytest.raises(PermissionError, match='locked response'):
        worker._atomic(target, {'ok': False})
    assert target.read_bytes() == previous
    assert not list(tmp_path.glob('.ipc-*.tmp'))


@pytest.mark.parametrize('fmt', ['mp3', 'm4a', 'wav'])
def test_real_encoder_accepts_new_staging_path(tmp_path, fmt):
    import shutil
    import wave
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        pytest.skip('FFmpeg and FFprobe required')
    source = tmp_path/'source.wav'
    with wave.open(str(source), 'wb') as stream:
        stream.setnchannels(1)
        stream.setsampwidth(2)
        stream.setframerate(16000)
        stream.writeframes(b'\x00\x00' * 16000)
    original = source.read_bytes()
    target = tmp_path/f'parte_01.{fmt}'
    metadata = audio.export_clip(source, target, Clip(1, 0, 1, 0, 1), fmt)
    assert metadata['file'] == target.name and metadata['bytes'] > 0
    assert abs(audio.probe(target) - 1.0) < 0.2
    assert source.read_bytes() == original
    assert not list(tmp_path.glob('.audio-*'))
