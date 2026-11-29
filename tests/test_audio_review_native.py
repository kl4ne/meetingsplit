"""Native Qt widget contract for review dialog; no packaged app or actual inference."""
from pathlib import Path
from types import SimpleNamespace
import os

import pytest

os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
pytest.importorskip('PySide6')
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QDialog, QListWidget
from desktop import main
from engine import audio_review, job


@pytest.fixture
def bridge(tmp_path,monkeypatch):
    app=QApplication.instance() or QApplication([])
    folder=tmp_path/'MeetingSplit-review'
    folder.mkdir()
    source=tmp_path/'original.wav'
    source.write_bytes(b'fixture; actual copy tested separately')
    monkeypatch.setattr(main,'QSettings',lambda *a:SimpleNamespace(value=lambda key,default=None:default))
    monkeypatch.setattr(main,'validate_local_folder',lambda p:Path(p).resolve(strict=True))
    monkeypatch.setattr(job,'_project_folder',lambda p,base:Path(p))
    monkeypatch.setattr(audio_review,'review_plan',lambda folder:{'intervals':[(1.,4.),(8.,12.)],
        'plan_sha256':'a'*64,'source_sha256':'b'*64,'duration_seconds':15.})
    monkeypatch.setattr(main.QFileDialog,'getOpenFileName',lambda *a,**k:(str(source),'WAV'))
    instance=main.DesktopBridge()
    instance._last_folder=str(folder)
    instance._output=str(tmp_path)
    started=[]; errors=[]; cancellations=[]
    monkeypatch.setattr(instance,'_start_worker',started.append)
    instance.failed.connect(errors.append)
    instance.cancelled.connect(cancellations.append)
    yield instance,started,errors,cancellations,source
    app.processEvents()


@pytest.mark.parametrize('select',[False,True])
def test_real_qt_checkboxes_default_unchecked_and_explicit_choice(bridge,monkeypatch,select):
    instance,started,errors,cancellations,source=bridge
    def review(dialog):
        choices=dialog.findChild(QListWidget)
        assert choices.count()==2
        assert all(choices.item(i).checkState()==Qt.CheckState.Unchecked for i in range(2))
        if select:
            choices.item(1).setCheckState(Qt.CheckState.Checked)
        return QDialog.DialogCode.Accepted
    monkeypatch.setattr(main.QDialog,'exec',review)
    instance.createReviewedListening()
    assert errors==[]
    if select:
        assert not cancellations and len(started)==1
        data=started[0]['review_listening']
        assert data['indices']==[1]
        assert data['source']==str(source)
        assert data['expected_plan_hash']=='a'*64
    else:
        assert not started and len(cancellations)==1


def test_native_cancel_never_starts_worker(bridge,monkeypatch):
    instance,started,errors,cancellations,_=bridge
    monkeypatch.setattr(main.QDialog,'exec',lambda dialog:QDialog.DialogCode.Rejected)
    instance.createReviewedListening()
    assert not errors and not started and len(cancellations)==1
