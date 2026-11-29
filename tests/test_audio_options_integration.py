"""Integration tests for explicit optional audio features; no model downloads."""
from array import array
import hashlib
import json
import math
from pathlib import Path
from types import SimpleNamespace
import wave
from zipfile import ZipFile

import pytest

from engine import job, audio_quality as quality, audio_options as options
from engine.control import Cancellation, JobCancelled


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def source(tmp_path,monkeypatch):
    src=tmp_path/'speech-like.wav'
    rate=16000
    samples=array('h',(round(1800*math.sin(i*2*math.pi*440/rate)) if i<rate or i>=4*rate else 0
                       for i in range(5*rate)))
    with wave.open(str(src),'wb') as w:
        w.setparams((1,2,rate,0,'NONE','not compressed'))
        w.writeframes(samples.tobytes())
    monkeypatch.setattr(job,'validate_local_folder',lambda p:Path(p).resolve(strict=True))
    monkeypatch.setattr(job.shutil,'disk_usage',lambda p:SimpleNamespace(free=10*1024**3))
    return src


def conf(source,**extra):
    return dict(file=str(source),output=str(source.parent),action='split',
                format='wav',minutes=5,overlap=20,**extra)


def manifest(folder):
    return json.loads((folder/'manifest.json').read_text(encoding='utf-8'))


@pytest.mark.parametrize('values',[{}, {'normalize_audio':False,'noise_reduction_db':'0',
                                        'silence_review':False,'split_mode':'silence'}])
def test_legacy_options_absent_from_signature(source,values):
    cfg=conf(source,**values)
    signature=job._resume_signature(source,job._validate(cfg),cfg,Cancellation())
    default=conf(source)
    assert signature==job._resume_signature(source,job._validate(default),default,Cancellation())
    assert options.expected_names(signature['settings'])==set()


@pytest.mark.parametrize('bad',[{'normalize_audio':'false'}, {'silence_review':1},
    {'split_mode':'random'}, {'noise_reduction_db':'6;something'}, {'noise_reduction_db':True},
    {'noise_reduction_db':24}, {'noise_reduction_db':float('nan')}])
def test_invalid_advanced_settings_rejected(source,bad):
    with pytest.raises(ValueError):
        job._validate(conf(source,**bad))


def test_fixed_only_skips_silence_analysis(source,monkeypatch):
    def forbidden(*a,**k):
        pytest.fail('Fixed cuts must not scan silence unless review requested')
    monkeypatch.setattr(job,'detect_silences',forbidden)
    folder=job.run_job(conf(source,split_mode='fixed'),lambda *a:None)
    m=manifest(folder)
    assert m['resume_signature']['settings']['split_mode']=='fixed'
    assert m['clips'][0]['core_end']==pytest.approx(5)


def test_real_optional_outputs_manifest_and_zip(source):
    before=sha(source)
    folder=job.run_job(conf(source,normalize_audio=True,noise_reduction_db='6',
                            silence_review=True,split_mode='fixed'),lambda *a:None)
    m=manifest(folder)
    assert m['status']=='complete' and sha(source)==before
    assert set(m['audio_copies'])==options.NAMES
    for name,receipt in m['audio_copies'].items():
        assert receipt['source_sha256']==before
        assert receipt['output_sha256']==sha(folder/name)
    plan=json.loads((folder/options.SILENCE_PLAN).read_text(encoding='utf-8'))
    assert plan['review_required'] and not plan['audio_removed']
    assert 0<plan['proposed_duration_seconds']<5
    assert quality.inspect_audio(folder/options.QUALITY).duration==pytest.approx(5,abs=.05)
    assert not (folder/'AUDIO_SIN_SILENCIOS.wav').exists()
    with ZipFile(folder/'RESULTADOS_COMPLETOS.zip') as z:
        assert 'RESULTADOS_COMPLETOS/Audio/'+options.QUALITY in z.namelist()
        assert 'RESULTADOS_COMPLETOS/Datos_JSON/'+options.SILENCE_PLAN in z.namelist()
        assert z.testzip() is None


def test_original_transcription_path_unchanged(source,monkeypatch):
    seen=[]
    monkeypatch.setattr(job,'load_whisper',lambda *a,**k:(object(),'CPU'))
    def fake(model,clip,path,**kw):
        seen.append(path)
        return [{'start':.1,'end':.7,'text':'Original time','part':clip.number}]
    monkeypatch.setattr(job,'transcribe_clip',fake)
    cfg=conf(source,normalize_audio=True,silence_review=True)
    cfg['action']='both'
    folder=job.run_job(cfg,lambda *a:None)
    assert seen==[folder/'parte_01.wav']
    assert (folder/'TRANSCRIPCION_SIN_MARCAS.txt').read_text().strip()=='Original time'


def interrupt_after_copies(source):
    task=Cancellation()
    def stop(message,pct):
        if 'Exportando audio' in message:
            task.cancel()
            task.check()
    cfg=conf(source,normalize_audio=True,silence_review=True)
    with pytest.raises(JobCancelled):
        job.run_job(cfg,stop,task)
    return cfg,next(source.parent.glob('MeetingSplit-*'))


def test_resume_uses_recorded_copies_without_reprocessing(source,monkeypatch):
    cfg,folder=interrupt_after_copies(source)
    prior=manifest(folder)['audio_copies']
    monkeypatch.setattr(options,'make_quality_copy',lambda *a,**k:pytest.fail('Copy already verified'))
    assert job.run_job(dict(cfg,resume_folder=str(folder)),lambda *a:None)==folder
    assert manifest(folder)['audio_copies']==prior


def test_resume_rejects_changed_optional_settings(source):
    cfg,folder=interrupt_after_copies(source)
    with pytest.raises(ValueError,match='same recording and settings'):
        job.run_job(dict(cfg,normalize_audio=False,resume_folder=str(folder)),lambda *a:None)


def test_resume_rejects_modified_copy(source):
    cfg,folder=interrupt_after_copies(source)
    (folder/options.QUALITY).write_bytes(b'changed')
    with pytest.raises(ValueError,match='Checkpoint integrity failed'):
        job.run_job(dict(cfg,resume_folder=str(folder)),lambda *a:None)
    assert (folder/options.QUALITY).read_bytes()==b'changed'


def test_optional_receipt_rejects_unrecognized_file():
    m={'resume_signature':{'settings':{'normalize_audio':True},'source_sha256':'a'*64},
       'audio_copies':{'personal.txt':{'source_sha256':'a'*64,'output_sha256':'b'*64}}}
    with pytest.raises(ValueError):
        options.recorded_copies(m)


def test_optional_receipt_requires_original_hash():
    m={'resume_signature':{'settings':{'normalize_audio':True},'source_sha256':'a'*64},
       'audio_copies':{options.QUALITY:{'source_sha256':'c'*64,'output_sha256':'b'*64}}}
    with pytest.raises(ValueError):
        options.recorded_copies(m)


def test_disk_space_failure_does_not_publish(source,monkeypatch):
    monkeypatch.setattr(quality.shutil,'disk_usage',lambda p:SimpleNamespace(free=1))
    before=sha(source)
    path=source.parent/'no-space.wav'
    with pytest.raises(OSError,match='Insufficient'):
        quality.make_quality_copy(source,path,normalize=True)
    assert not path.exists() and sha(source)==before


def test_abort_during_encoding_preserves_original(source,monkeypatch):
    original=sha(source)
    def stop(*a,**k):
        raise JobCancelled('test interrupted encode')
    monkeypatch.setattr(quality,'_encode',stop)
    path=source.parent/'interrupted.wav'
    with pytest.raises(JobCancelled):
        quality.make_quality_copy(source,path,normalize=True)
    assert not path.exists() and sha(source)==original
    assert not list(source.parent.glob('.quality-*'))
