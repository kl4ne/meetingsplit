"""Native options, explicit export decision and preservation of unsaved edits."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
import pytest
pytest.importorskip('PySide6')
from PySide6.QtWidgets import QApplication,QDialog,QMessageBox,QDialogButtonBox
from desktop.document_export_dialog import DocumentExportDialog
from desktop.transcript_dialog import TranscriptDialog
from desktop import document_export_dialog as module


@pytest.fixture
def app():
    app=QApplication.instance() or QApplication([])
    yield app
    app.processEvents()


def test_native_export_options(app):
    dialog=DocumentExportDialog(lambda en,es:es)
    assert dialog.options()=={'formats':['docx'],'language':'es','include_timestamps':True}
    dialog.word.setChecked(False)
    assert not dialog.pdf.isEnabled()
    assert not dialog.pdf.isChecked()
    assert not dialog.buttons.button(QDialogButtonBox.StandardButton.Ok).isEnabled()
    dialog.word.setChecked(True)
    dialog.timestamps.setChecked(False)
    dialog.language.setCurrentIndex(1)
    assert dialog.options()=={'formats':['docx'],'language':'en','include_timestamps':False}
    dialog.deleteLater()


def test_unsaved_edits_block_document_export(app,tmp_path,monkeypatch):
    snapshot={'segments':[{'start':0.,'end':1.,'text':'Original','part':1}]}
    editor=TranscriptDialog(tmp_path,snapshot,[],lambda en,es:es)
    editor.rows.setCurrentRow(0)
    editor.editor.textEdited.emit('Changed')
    notices=[]
    monkeypatch.setattr(QMessageBox,'information',lambda *a:notices.append(a))
    editor.export_documents()
    assert notices and editor.document_options is None
    assert editor.edits()==[{'index':0,'text':'Changed'}]
    editor.deleteLater()


def test_explicit_native_export_decision(app,tmp_path,monkeypatch):
    snapshot={'segments':[{'start':0.,'end':1.,'text':'Original','part':1}]}
    editor=TranscriptDialog(tmp_path,snapshot,[],lambda en,es:es)
    monkeypatch.setattr(module.DocumentExportDialog,'exec',lambda self:QDialog.DialogCode.Rejected)
    editor.export_documents()
    assert editor.document_options is None
    monkeypatch.setattr(module.DocumentExportDialog,'exec',lambda self:QDialog.DialogCode.Accepted)
    editor.export_documents()
    assert editor.result()==editor.EXPORT_DOCUMENTS
    assert editor.document_options=={'formats':['docx'],'language':'es','include_timestamps':True}
    editor.deleteLater()
