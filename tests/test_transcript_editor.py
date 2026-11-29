"""Manual revisions preserve original evidence and timeline, without AI."""
import hashlib
import json
from pathlib import Path

import pytest
from engine import job
from engine import transcript_editor as editor
from engine.control import Cancellation, JobCancelled
import desktop.storage as storage


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def completed(tmp_path,monkeypatch):
    validate=lambda p:Path(p).resolve(strict=True)
    monkeypatch.setattr(job,'validate_local_folder',validate)
    monkeypatch.setattr(storage,'validate_local_folder',validate)
    folder=tmp_path/'MeetingSplit-editor'
    folder.mkdir()
    rows=[{'start':.1,'end':1.5,'text':'Hola, buenos días 2026.','part':1},
          {'start':2.,'end':3.8,'text':'The amount is $150.','part':2}]
    checkpoints={}
    for row in rows:
        part=row['part']
        path=folder/f'transcripcion_parte_{part:02}.json'
        job._write_json(path,{'segments':[row],'device':'CPU'})
        checkpoints[str(part)]=sha(path)
    job._write_json(folder/editor.AGGREGATE,{'segments':rows})
    job._write_json(folder/'manifest.json',{'status':'complete','transcript_ready':True,
        'resume_signature':{'settings':{'action':'both'}},'transcription_segments':len(rows),
        'clips':[{'number':1},{'number':2}],'checkpoints':checkpoints})
    (folder/'TRANSCRIPCION_COMPLETA.txt').write_text('Original transcript',encoding='utf-8')
    (folder/'RESULTADOS_COMPLETOS.zip').write_bytes(b'original package')
    return folder,rows


def save(folder,edits,**kw):
    snapshot=editor.load_editor_snapshot(folder)
    return editor.save_manual_revision(folder,folder.parent,edits,
        snapshot['source_transcript_sha256'],lambda *args:None,**kw)


def test_snapshot_reconciles_checkpoints(completed):
    folder,rows=completed
    snapshot=editor.load_editor_snapshot(folder)
    assert snapshot['segments']==rows
    assert snapshot['source_transcript_sha256']==sha(folder/editor.AGGREGATE)


def test_edit_revision_preserves_exact_original_timeline_and_files(completed):
    folder,rows=completed
    before={p.name:sha(p) for p in folder.iterdir() if p.is_file()}
    new=save(folder,[{'index':0,'text':'Hola, buenos días. Año 2026.'}])
    result=json.loads((new/'TRANSCRIPCION_EDITADA.json').read_text(encoding='utf-8'))['segments']
    assert result[0]['text']=='Hola, buenos días. Año 2026.'
    assert result[1]==rows[1]
    for i,r in enumerate(result):
        assert (r['start'],r['end'],r['part'])==(rows[i]['start'],rows[i]['end'],rows[i]['part'])
    assert '00:00:00,100 --> 00:00:01,500' in (new/'TRANSCRIPCION_EDITADA.srt').read_text(encoding='utf-8')
    assert '$150' in (new/'TRANSCRIPCION_EDITADA_SIN_MARCAS.txt').read_text(encoding='utf-8')
    receipt=json.loads((new/'REVISION_MANUAL.json').read_text(encoding='utf-8'))
    assert receipt['changed_indices']==[0]
    assert receipt['source_transcript_sha256']==before[editor.AGGREGATE]
    assert all(sha(new/name)==digest for name,digest in receipt['output_sha256'].items())
    assert before=={name:sha(folder/name) for name in before}
    other=save(folder,[{'index':1,'text':'The amount is $151.'}])
    assert other!=new and new.exists()
    assert not list(folder.glob('.revision-*'))


@pytest.mark.parametrize('edits',[[],None,[{'index':-1,'text':'x'}],
    [{'index':True,'text':'x'}],[{'index':2,'text':'x'}],
    [{'index':0,'text':'x','start':0}],
    [{'index':0,'text':'x'},{'index':0,'text':'y'}],
    [{'index':0,'text':' '}],[{'index':0,'text':'x\nx'}],
    [{'index':0,'text':'Hola, buenos días 2026.'}]])
def test_invalid_or_no_change_rejected(completed,edits):
    folder,_=completed
    with pytest.raises(ValueError):
        save(folder,edits)
    assert not list(folder.glob('REVISION_TRANSCRIPCION-*'))


def test_tampered_checkpoint_rejected(completed):
    folder,_=completed
    (folder/'transcripcion_parte_01.json').write_text('{}')
    with pytest.raises(ValueError,match='checkpoint integrity'):
        editor.load_editor_snapshot(folder)


def test_tampered_aggregate_rejected(completed):
    folder,_=completed
    job._write_json(folder/editor.AGGREGATE,{'segments':[]})
    with pytest.raises(ValueError,match='differs from verified'):
        editor.load_editor_snapshot(folder)


def test_incomplete_job_rejected(completed):
    folder,_=completed
    manifest=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
    manifest['status']='cancelled'
    job._write_json(folder/'manifest.json',manifest)
    with pytest.raises(ValueError,match='completed transcription'):
        editor.load_editor_snapshot(folder)


def test_stale_snapshot_rejected(completed):
    folder,_=completed
    with pytest.raises(ValueError,match='Transcript changed'):
        editor.save_manual_revision(folder,folder.parent,[{'index':0,'text':'Changed'}],
                                    '0'*64,lambda *args:None)


def test_cancel_during_revision_removes_staging(completed):
    folder,_=completed
    task=Cancellation()
    snapshot=editor.load_editor_snapshot(folder)
    def progress(message,pct):
        if pct==60:
            task.cancel()
    with pytest.raises(JobCancelled):
        editor.save_manual_revision(folder,folder.parent,[{'index':0,'text':'Changed'}],
                                    snapshot['source_transcript_sha256'],progress,task)
    assert not list(folder.glob('.revision-*'))
    assert not list(folder.glob('REVISION_TRANSCRIPCION-*'))


def test_reopen_revision_and_save_child(completed):
    folder,original=completed
    first=save(folder,[{'index':0,'text':'Primera revisión: año 2026.'}])
    before={p.name:sha(p) for p in first.iterdir()}
    assert editor.list_revisions(folder)==[first.name]
    reopened=editor.load_revision_snapshot(folder,first.name)
    assert reopened['segments'][0]['text']=='Primera revisión: año 2026.'
    child=save(folder,[{'index':1,'text':'The amount is $152.'}],
               parent_revision=first.name,
               expected_revision_hash=reopened['revision_receipt_sha256'])
    snap=editor.load_revision_snapshot(folder,child.name)
    assert snap['segments'][0]==reopened['segments'][0]
    assert snap['segments'][1]['text']=='The amount is $152.'
    receipt=json.loads((child/'REVISION_MANUAL.json').read_text(encoding='utf-8'))
    assert receipt['changed_indices']==[0,1]
    assert receipt['parent_revision']==first.name
    assert receipt['parent_revision_receipt_sha256']==reopened['revision_receipt_sha256']
    assert before=={p.name:sha(p) for p in first.iterdir()}
    assert editor.load_editor_snapshot(folder)['segments']==original


def test_revert_child_to_original(completed):
    folder,original=completed
    first=save(folder,[{'index':0,'text':'Changed.'}])
    reopened=editor.load_revision_snapshot(folder,first.name)
    second=save(folder,[{'index':0,'text':original[0]['text']}],
                parent_revision=first.name,
                expected_revision_hash=reopened['revision_receipt_sha256'])
    assert editor.load_revision_snapshot(folder,second.name)['segments']==original
    receipt=json.loads((second/'REVISION_MANUAL.json').read_text(encoding='utf-8'))
    assert receipt['changed_indices']==[]


@pytest.mark.parametrize('revision',['../outside','REVISION_TRANSCRIPCION-other',None,'C:/Windows'])
def test_unsafe_revision_identifier(completed,revision):
    folder,_=completed
    with pytest.raises(ValueError,match='Invalid revision identifier'):
        editor.load_revision_snapshot(folder,revision)


def test_modified_revision_export_rejected(completed):
    folder,_=completed
    first=save(folder,[{'index':0,'text':'Changed.'}])
    (first/'TRANSCRIPCION_EDITADA_SIN_MARCAS.txt').write_text('tampered',encoding='utf-8')
    with pytest.raises(ValueError,match='Revision export integrity'):
        editor.load_revision_snapshot(folder,first.name)


def test_stale_parent_revision_rejected(completed):
    folder,_=completed
    first=save(folder,[{'index':0,'text':'Changed.'}])
    with pytest.raises(ValueError,match='Parent revision changed'):
        save(folder,[{'index':1,'text':'Changed.'}],parent_revision=first.name,expected_revision_hash='0'*64)
