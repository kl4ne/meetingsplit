"""Batch queue acceptance: serial work, deterministic recovery, no duplicate jobs."""
import json
from pathlib import Path
from types import SimpleNamespace
import wave
import shutil
import pytest

from engine import batch_processing as batch,job
from engine.control import Cancellation,JobCancelled
import desktop.storage as storage


@pytest.fixture
def recordings(tmp_path,monkeypatch):
    validate=lambda p:Path(p).resolve(strict=True)
    monkeypatch.setattr(storage,'validate_local_folder',validate)
    monkeypatch.setattr(job,'validate_local_folder',validate)
    monkeypatch.setattr(job.shutil,'disk_usage',lambda p:SimpleNamespace(free=10*1024**3))
    paths=[]
    for i in range(3):
        p=tmp_path/f'recording-{i}.wav'
        with wave.open(str(p),'wb') as w:
            w.setparams((1,2,8000,0,'NONE','not compressed'))
            w.writeframes(bytes([i,0])*8000)
        paths.append(str(p))
    return tmp_path,paths


def ledger(queue):
    return json.loads((queue/'queue.json').read_text(encoding='utf-8'))


@pytest.fixture
def queue(recordings):
    root,paths=recordings
    return batch.create_batch(root,paths,{'action':'split','format':'wav','minutes':5,'zip_output':True})


@pytest.fixture
def simulated_job(monkeypatch):
    calls=[]
    fail=set()
    stop=set()
    def run(config,progress,task,*,on_transcription_device,new_job_folder=None,expected_source_sha256=None):
        root=Path(config['output'])
        folder=Path(config['resume_folder']) if 'resume_folder' in config else root/new_job_folder
        calls.append((folder.name,'resume_folder' in config))
        folder.mkdir(exist_ok='resume_folder' in config)
        signature=job._resume_signature(Path(config['file']),job._validate(config),config,task)
        assert signature['source_sha256']==expected_source_sha256
        manifest={'status':'started','resume_signature':signature,'clips':[{'number':1}],'exports':[]}
        job._write_json(folder/'manifest.json',manifest)
        if folder.name in stop:
            manifest['status']='cancelled'
            job._write_json(folder/'manifest.json',manifest)
            raise JobCancelled('stopped')
        if folder.name in fail:
            manifest['status']='failed'
            job._write_json(folder/'manifest.json',manifest)
            raise RuntimeError('simulated failure')
        audio=folder/'parte_01.wav'
        audio.write_bytes(b'completed synthetic export')
        manifest['exports']=[{'file':audio.name,'sha256':job._sha256(audio,task)}]
        manifest['status']='complete'
        (folder/'RESULTADOS_COMPLETOS.zip').write_bytes(b'synthetic package; existence check only')
        job._write_json(folder/'manifest.json',manifest)
        progress('done',100)
        return folder
    monkeypatch.setattr(job,'run_job',run)
    return calls,fail,stop


def test_failure_continues_and_resume_only_retries_failed(queue,simulated_job):
    calls,fail,_=simulated_job
    entries=ledger(queue)['entries']
    fail.add(entries[1]['folder'])
    first=batch.run_batch(queue,queue.parent,lambda *_:None)
    assert [e['status'] for e in first['entries']]==['complete','failed','complete']
    assert first['status']=='needs_review'
    fail.clear()
    final=batch.run_batch(queue,queue.parent,lambda *_:None)
    assert final['status']=='complete'
    assert len(calls)==4 and calls[-1]==(entries[1]['folder'],True)
    assert len(list(queue.parent.glob('MeetingSplit-batch-*')))==3


def test_cancel_and_resume(queue,simulated_job):
    calls,_,stop=simulated_job
    entries=ledger(queue)['entries']
    stop.add(entries[1]['folder'])
    with pytest.raises(JobCancelled):
        batch.run_batch(queue,queue.parent,lambda *_:None)
    assert [e['status'] for e in ledger(queue)['entries']]==['complete','cancelled','queued']
    stop.clear()
    assert batch.run_batch(queue,queue.parent,lambda *_:None)['status']=='complete'
    assert len(calls)==4 and calls[2]==(entries[1]['folder'],True)


def test_completed_ledger_recovery_and_tamper(queue,simulated_job):
    calls,_,_=simulated_job
    batch.run_batch(queue,queue.parent,lambda *_:None)
    state=ledger(queue)
    first=state['entries'][0]
    first['status']='running'
    job._write_json(queue/'queue.json',state)
    assert batch.run_batch(queue,queue.parent,lambda *_:None)['status']=='complete'
    assert len(calls)==3
    (queue.parent/first['folder']/'parte_01.wav').write_bytes(b'altered')
    final=batch.run_batch(queue,queue.parent,lambda *_:None)
    assert final['status']=='needs_review'
    assert 'Checkpoint integrity' in final['entries'][0]['error']
    assert len(calls)==3


def test_changed_source_rejected_and_others_continue(queue,simulated_job):
    calls,_,_=simulated_job
    first=ledger(queue)['entries'][0]
    Path(first['source']).write_bytes(b'different')
    result=batch.run_batch(queue,queue.parent,lambda *_:None)
    assert [e['status'] for e in result['entries']]==['failed','complete','complete']
    assert len(calls)==2


def test_duplicate_source_and_unsafe_settings(recordings):
    root,paths=recordings
    with pytest.raises(ValueError,match='Duplicate'):
        batch.create_batch(root,[paths[0],paths[0]],{})
    with pytest.raises(ValueError,match='Unsupported'):
        batch.create_batch(root,paths,{'local_summary':True})
    assert not list(root.glob('MeetingSplitQueue-*'))


def test_tampered_reserved_folder_rejected(queue,simulated_job):
    state=ledger(queue)
    state['entries'][0]['folder']='../unrelated'
    job._write_json(queue/'queue.json',state)
    with pytest.raises(ValueError,match='Invalid batch entry folder'):
        batch.run_batch(queue,queue.parent,lambda *_:None)
    assert simulated_job[0]==[]


@pytest.mark.skipif(not shutil.which('ffmpeg') or not shutil.which('ffprobe'),reason='FFmpeg required')
def test_real_split_batch_and_repeat(queue):
    result=batch.run_batch(queue,queue.parent,lambda *_:None)
    assert result['status']=='complete',result
    entries=result['entries']
    assert all((queue.parent/e['folder']/'RESULTADOS_COMPLETOS.zip').is_file() for e in entries)
    assert batch.run_batch(queue,queue.parent,lambda *_:None)['status']=='complete'
    assert len(list(queue.parent.glob('MeetingSplit-batch-*')))==3


def test_queue_browser_and_result_revalidation(queue,simulated_job):
    assert batch.list_batches(queue.parent)['queues'][0]['complete']==0
    with pytest.raises(ValueError,match='verified completed'):
        batch.open_batch_result(queue.parent,queue.name,1)
    batch.run_batch(queue,queue.parent,lambda *_:None)
    assert batch.list_batches(queue.parent)['queues'][0]['complete']==3
    folder=batch.open_batch_result(queue.parent,queue.name,1)
    (folder/'parte_01.wav').write_bytes(b'changed')
    with pytest.raises(ValueError,match='Checkpoint integrity'):
        batch.open_batch_result(queue.parent,queue.name,1)
    with pytest.raises(ValueError,match='Invalid queue identifier'):
        batch.inspect_batch(queue.parent,'../other')


def test_corrupt_queue_and_orphan_result_are_not_adopted(queue,simulated_job):
    first=ledger(queue)['entries'][0]
    orphan=queue.parent/first['folder']
    orphan.mkdir()
    result=batch.run_batch(queue,queue.parent,lambda *_:None)
    assert result['entries'][0]['status']=='failed'
    assert orphan.is_dir() and not list(orphan.iterdir())
    (queue/'queue.json').write_text('{bad json',encoding='utf-8')
    assert batch.list_batches(queue.parent)=={'queues':[],'skipped':1}
