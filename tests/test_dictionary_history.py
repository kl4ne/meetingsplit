"""Local dictionary and history contract; no model or private data."""
import json
from pathlib import Path
import pytest
from engine import custom_dictionary as d, meeting_history as h
import desktop.storage as storage


@pytest.fixture(autouse=True)
def local(tmp_path,monkeypatch):
    monkeypatch.setattr(storage,'validate_local_folder',lambda p:Path(p).resolve(strict=True))


def test_dictionary_round_trip_and_stale_writer(tmp_path):
    empty=d.load_dictionary(tmp_path)
    assert empty=={'rules':[],'sha256':None}
    rules=[{'from':'san juan','to':'San Juan'},{'from':'iglecia','to':'iglesia'}]
    saved=d.save_dictionary(tmp_path,rules,None)
    assert d.load_dictionary(tmp_path)==saved
    assert saved['rules']==rules
    with pytest.raises(ValueError,match='Dictionary changed'):
        d.save_dictionary(tmp_path,[],None)
    assert d.load_dictionary(tmp_path)==saved
    assert d.save_dictionary(tmp_path,[],saved['sha256'])['rules']==[]


@pytest.mark.parametrize('rules',[None,[{'from':'x','to':'x'}],[{'from':'x','to':'y'},{'from':'x','to':'z'}],
    [{'from':'x','to':'a\nb'}],[{'from':'x','to':''}],[{'from':' x','to':'y'}],
    [{'from':'x','to':'y','extra':True}]])
def test_dictionary_validation(rules):
    with pytest.raises(ValueError):
        d.validate_rules(rules)


def test_literal_case_sensitive_non_recursive_suggestion():
    rules=[{'from':'iglecia','to':'iglesia'},{'from':'iglesia','to':'congregación'}]
    text='iglecia, iglecias e Iglecia; iglecia.'
    assert d.suggestions(text,rules)==[{'from':'iglecia','to':'iglesia','count':2,
        'preview':'iglesia, iglecias e Iglecia; iglesia.'}]
    assert d.suggestions('A+B', [{'from':'A+B','to':'A y B'}])[0]['preview']=='A y B'


def test_dictionary_malformed_file_not_overwritten(tmp_path):
    p=tmp_path/d.NAME
    p.write_text('{',encoding='utf-8')
    with pytest.raises(ValueError):
        d.save_dictionary(tmp_path,[],None)
    assert p.read_text(encoding='utf-8')=='{'


def meeting(root,name,status,**extra):
    p=root/name
    p.mkdir()
    (p/'manifest.json').write_text(json.dumps(dict(status=status,source_name='Reunión.wav',**extra)),encoding='utf-8')
    return p


def test_history_lists_only_direct_valid_local_meetings(tmp_path):
    completed=meeting(tmp_path,'MeetingSplit-good','complete',duration_seconds=60,transcript_ready=True)
    failed=meeting(tmp_path,'MeetingSplit-failed','failed')
    meeting(tmp_path,'unrelated','complete')
    meeting(completed,'MeetingSplit-nested','complete')
    invalid=meeting(tmp_path,'MeetingSplit-invalid','unknown')
    before=(completed/'manifest.json').read_bytes()
    result=h.list_meetings(tmp_path)
    assert {e['folder'] for e in result['meetings']}=={completed.name,failed.name}
    assert result['skipped']==1
    assert h.completed_meeting(tmp_path,completed.name)==completed
    assert (completed/'manifest.json').read_bytes()==before
    with pytest.raises(ValueError,match='completed meetings'):
        h.completed_meeting(tmp_path,failed.name)


@pytest.mark.parametrize('name',['../MeetingSplit-out','MeetingSplit-../bad','C:/MeetingSplit-test',None,'unrelated'])
def test_history_rejects_path_traversal(tmp_path,name):
    with pytest.raises(ValueError):
        h.completed_meeting(tmp_path,name)


def test_history_treats_manifest_source_as_label_only(tmp_path):
    p=meeting(tmp_path,'MeetingSplit-sample','complete')
    (p/'manifest.json').write_text(json.dumps({'status':'complete','source_name':'../../private.wav'}),encoding='utf-8')
    assert h.list_meetings(tmp_path)['meetings'][0]['source_name']=='../../private.wav'
    assert h.completed_meeting(tmp_path,p.name)==p


def test_history_rechecks_changed_status(tmp_path):
    p=meeting(tmp_path,'MeetingSplit-sample','complete')
    assert h.list_meetings(tmp_path)['meetings'][0]['status']=='complete'
    (p/'manifest.json').write_text('{"status":"cancelled"}',encoding='utf-8')
    with pytest.raises(ValueError):
        h.completed_meeting(tmp_path,p.name)
