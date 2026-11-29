"""Native Qt tests for the dictionary and meeting-history entry controls."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from pathlib import Path
import pytest
pytest.importorskip('PySide6')
from PySide6.QtWidgets import QApplication,QDialog
from desktop.dictionary_dialog import DictionaryDialog
from desktop.history_dialog import MeetingHistoryDialog
from desktop.transcript_dialog import TranscriptDialog
import desktop.storage as storage
import json


@pytest.fixture
def app(tmp_path,monkeypatch):
    instance=QApplication.instance() or QApplication([])
    monkeypatch.setattr(storage,'validate_local_folder',lambda p:Path(p).resolve(strict=True))
    yield instance
    instance.processEvents()


def test_dictionary_dialog_saves_only_explicitly(app,tmp_path):
    from engine.custom_dictionary import load_dictionary
    dialog=DictionaryDialog(tmp_path,lambda en,es:es)
    dialog.field.setPlainText('iglecia\tiglesia')
    assert load_dictionary(tmp_path)['rules']==[]
    dialog.save()
    assert dialog.result()==QDialog.DialogCode.Accepted
    assert load_dictionary(tmp_path)['rules']==[{'from':'iglecia','to':'iglesia'}]
    dialog.deleteLater()


def test_dictionary_suggestion_changes_draft_only(app,tmp_path,monkeypatch):
    folder=tmp_path/'MeetingSplit-qa';folder.mkdir()
    snapshot={'segments':[{'start':0.,'end':2.,'text':'iglecia','part':1}]}
    dialog=TranscriptDialog(folder,snapshot,[],lambda en,es:es)
    dialog.rows.setCurrentRow(0)
    import desktop.dictionary_dialog as module
    monkeypatch.setattr(module,'suggest_correction',lambda *args:None)
    dialog.suggest_dictionary()
    assert dialog.edits()==[]
    monkeypatch.setattr(module,'suggest_correction',lambda *args:'iglesia')
    dialog.suggest_dictionary()
    assert dialog.edits()==[{'index':0,'text':'iglesia'}]
    assert snapshot['segments'][0]['text']=='iglecia'
    dialog.deleteLater()


def test_history_filters_and_disables_incomplete_selection(app,tmp_path):
    for name,status in [('MeetingSplit-finished','complete'),('MeetingSplit-stopped','cancelled')]:
        folder=tmp_path/name;folder.mkdir()
        (folder/'manifest.json').write_text(json.dumps({'status':status,'source_name':name}),encoding='utf-8')
    dialog=MeetingHistoryDialog(tmp_path,lambda en,es:es)
    assert dialog.rows.count()==2
    for i in range(dialog.rows.count()):
        item=dialog.rows.item(i)
        dialog.rows.setCurrentRow(i)
        if 'stopped' in item.text():
            assert not dialog.open_button.isEnabled()
        else:
            assert dialog.open_button.isEnabled()
            assert dialog.selected_name()=='MeetingSplit-finished'
    dialog.search.setText('not found')
    assert not dialog.open_button.isEnabled()
    dialog.deleteLater()
