"""Verify explicit reviewed silence selection and immutable original outputs."""
from array import array
import hashlib
import json
from pathlib import Path
import wave

import pytest

from engine import job
from engine.audio_options import SILENCE_PLAN
from engine.audio_review import review_plan, selected_ranges, create_reviewed_copy
from engine.control import Cancellation, JobCancelled
import desktop.storage as storage


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def project(tmp_path,monkeypatch):
    validate=lambda p:Path(p).resolve(strict=True)
    monkeypatch.setattr(storage,'validate_local_folder',validate)
    monkeypatch.setattr(job,'validate_local_folder',validate)
    source=tmp_path/'original.wav'
    samples=array('h',(i%1000-500 for i in range(10000)))
    with wave.open(str(source),'wb') as w:
        w.setparams((1,2,1000,0,'NONE','not compressed'))
        w.writeframes(samples.tobytes())
    folder=tmp_path/'MeetingSplit-review'
    folder.mkdir()
    plan={'schema':1,'source_sha256':sha(source),'duration_seconds':10.,
          'minimum_silence_seconds':2.,'edge_padding_seconds':.25,
          'detected_silence_ranges':[[1.,3.5],[4.,7.],[8.,8.5]],
          'review_required':True,'audio_removed':False}
    job._write_json(folder/SILENCE_PLAN,plan)
    manifest={'status':'complete','resume_signature':{'source_sha256':sha(source),
               'settings':{'silence_review':True}},'audio_copies':{
               SILENCE_PLAN:{'source_sha256':sha(source),'output_sha256':sha(folder/SILENCE_PLAN)}}}
    job._write_json(folder/'manifest.json',manifest)
    (folder/'RESULTADOS_COMPLETOS.zip').write_bytes(b'unchanged original package')
    return folder,source,samples


def create(project,indices,**kwargs):
    folder,source,_=project
    plan=review_plan(folder)
    return create_reviewed_copy(folder,folder.parent,source,indices,plan['plan_sha256'],lambda *a:None,**kwargs)


def test_selected_only_and_exact_frame_map(project):
    folder,source,samples=project
    original={p.name:sha(p) for p in (source,folder/'manifest.json',folder/SILENCE_PLAN,folder/'RESULTADOS_COMPLETOS.zip')}
    plan=review_plan(folder)
    assert plan['intervals']==[(1.,3.5),(4.,7.)]
    result=create(project,[1])
    receipt=json.loads((result/'MAPA_TIEMPO_ESCUCHA.json').read_text())
    assert receipt['selected_indices']==[1] and receipt['removed_frames']==2500
    with wave.open(str(result/'AUDIO_ESCUCHA.wav'),'rb') as w:
        actual=array('h',w.readframes(w.getnframes()))
    assert actual==samples[:4250]+samples[6750:]
    assert receipt['output_sha256']==sha(result/'AUDIO_ESCUCHA.wav')
    assert original=={p.name:sha(p) for p in (source,folder/'manifest.json',folder/SILENCE_PLAN,folder/'RESULTADOS_COMPLETOS.zip')}
    second=create(project,[0])
    assert second!=result and result.is_dir()
    assert not list(folder.glob('.review-*'))


@pytest.mark.parametrize('indices',[[],[True],[2],[-1],[0,0],['0'],None])
def test_invalid_or_absent_selection(project,indices):
    folder,source,_=project
    with pytest.raises(ValueError):
        create(project,indices)
    assert not list(folder.glob('ESCUCHA_REVISADA-*'))


def test_changed_original_fails(project):
    folder,source,_=project
    source.write_bytes(source.read_bytes()+b'changed')
    with pytest.raises(ValueError,match='Checkpoint integrity failed'):
        create(project,[0])
    assert not list(folder.glob('ESCUCHA_REVISADA-*'))


def test_changed_plan_fails(project):
    folder,source,_=project
    (folder/SILENCE_PLAN).write_text('{}')
    with pytest.raises(ValueError,match='Checkpoint integrity failed'):
        create(project,[0])


def test_cancelled_review_does_not_publish(project):
    folder,source,_=project
    task=Cancellation();task.cancel()
    with pytest.raises(JobCancelled):
        create(project,[0],cancel=task)
    assert not list(folder.glob('ESCUCHA_REVISADA-*'))
    assert not list(folder.glob('.review-*'))


def test_wrong_plan_version_rejected(project):
    folder,source,_=project
    with pytest.raises(ValueError,match='plan changed'):
        create_reviewed_copy(folder,folder.parent,source,[0],'0'*64,lambda *a:None)
