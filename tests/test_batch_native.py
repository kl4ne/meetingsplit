"""Qt queue selection and worker dispatch; no private audio or models."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from pathlib import Path
import pytest
pytest.importorskip('PySide6')
from PySide6.QtWidgets import QApplication,QMessageBox
from desktop import main
from desktop import batch_dialog


@pytest.fixture
def app():
    app=QApplication.instance() or QApplication([])
    yield app
    app.processEvents()


def test_native_queue_actions_respect_status(app,tmp_path,monkeypatch):
    name='MeetingSplitQueue-'+'a'*32
    monkeypatch.setattr(batch_dialog,'list_batches',lambda base:{'queues':[
        {'name':name,'status':'needs_review','complete':1,'total':2,'mtime_ns':0}], 'skipped':0})
    monkeypatch.setattr(batch_dialog,'inspect_batch',lambda base,name:(tmp_path/name,{'status':'needs_review','entries':[
        {'index':1,'source':'C:/QA/a.wav','status':'complete'},
        {'index':2,'source':'C:/QA/b.wav','status':'failed','error':'Synthetic failure'}]}))
    dialog=batch_dialog.BatchDialog(tmp_path,lambda en,es:es)
    assert dialog.selected_name==name
    assert dialog.resume.isEnabled() and dialog.open.isEnabled()
    dialog.entries.setCurrentRow(1)
    assert not dialog.open.isEnabled()
    dialog.entries.setCurrentRow(0)
    dialog.open_selected()
    assert dialog.result()==dialog.OPEN_RESULT
    assert dialog.selected_index==1
    dialog.deleteLater()


def test_start_batch_native_confirmation_and_payload(app,tmp_path,monkeypatch):
    bridge=main.DesktopBridge()
    bridge._output=str(tmp_path)
    monkeypatch.setattr(main,'validate_local_folder',lambda p:Path(p).resolve(strict=True))
    monkeypatch.setattr(main.QFileDialog,'getOpenFileNames',lambda *a,**k:(['a.wav','b.wav'],''))
    dispatched=[]
    monkeypatch.setattr(bridge,'_start_worker',lambda conf:dispatched.append(conf))
    monkeypatch.setattr(main.QMessageBox,'question',lambda *a:QMessageBox.StandardButton.No)
    bridge.startBatch('{"action":"split"}')
    assert not dispatched
    monkeypatch.setattr(main.QMessageBox,'question',lambda *a:QMessageBox.StandardButton.Yes)
    bridge.startBatch('{"action":"split"}')
    assert len(dispatched)==1
    config=dispatched[0]['batch_processing']
    assert config['recordings']==['a.wav','b.wav']
    assert config['settings']=={'action':'split','isolated_inference':True}
    bridge.deleteLater()
