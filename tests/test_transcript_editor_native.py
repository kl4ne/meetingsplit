"""Native Qt editor widget QA, no model or packaged binary."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
import pytest
pytest.importorskip('PySide6')
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox
from desktop import transcript_dialog


@pytest.fixture
def dialog(tmp_path):
    app=QApplication.instance() or QApplication([])
    snapshot={'schema':1,'source_transcript_sha256':'a'*64,'segments':[
        {'start':.1,'end':1.2,'text':'Buenos días.','part':1},
        {'start':3.2,'end':4.1,'text':'Amount $150.','part':1}]}
    d=transcript_dialog.TranscriptDialog(tmp_path,snapshot,['REVISION_TRANSCRIPCION-'+'b'*32],lambda en,es:es)
    yield d
    d.deleteLater()
    app.processEvents()


def test_search_edit_save_and_revert(dialog):
    d=dialog
    assert d.windowTitle()=='Editor de transcripciones'
    assert not d.save_button.isEnabled()
    d.search.setText('amount')
    assert d.rows.item(0).isHidden() and not d.rows.item(1).isHidden()
    assert d.editor.text()=='Amount $150.'
    d.editor.setText('Amount $151.')
    d.editor.textEdited.emit('Amount $151.')
    assert d.edits()==[{'index':1,'text':'Amount $151.'}]
    assert d.save_button.isEnabled()
    d.editor.setText('Amount $150.')
    d.editor.textEdited.emit('Amount $150.')
    assert d.edits()==[] and not d.save_button.isEnabled()
    d.editor.setText('Amount $152.')
    d.editor.textEdited.emit('Amount $152.')
    d.accept_checked()
    assert d.result()==QDialog.DialogCode.Accepted


def test_revision_switch_requires_discard(dialog,monkeypatch):
    d=dialog
    d.rows.setCurrentRow(0)
    d.editor.textEdited.emit('Buenos días, corregido.')
    monkeypatch.setattr(QMessageBox,'question',lambda *a:QMessageBox.StandardButton.No)
    d.versions.setCurrentIndex(1)
    assert d.versions.currentIndex()==0 and len(d.edits())==1
    monkeypatch.setattr(QMessageBox,'question',lambda *a:QMessageBox.StandardButton.Yes)
    snapshot=dict(d.original,revision='REVISION_TRANSCRIPCION-'+'b'*32,
                  revision_receipt_sha256='c'*64)
    monkeypatch.setattr(transcript_dialog,'load_revision_snapshot',lambda *a,**k:snapshot)
    d.versions.setCurrentIndex(1)
    assert d.snapshot==snapshot and d.edits()==[]


def test_empty_search_result_cannot_edit(dialog):
    d=dialog
    d.search.setText('not present')
    assert not d.editor.isEnabled()
    assert not d.save_button.isEnabled()
