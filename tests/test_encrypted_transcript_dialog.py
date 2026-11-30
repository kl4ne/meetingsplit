"""Native encrypted meeting history/editor QA; Windows vault and Qt required."""
import os
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
import pytest
pytestmark=pytest.mark.skipif(os.name!="nt",reason="Windows CNG/DPAPI required")


@pytest.fixture
def app():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


@pytest.fixture
def root(tmp_path,monkeypatch):
    from desktop import storage
    monkeypatch.setattr(storage,"validate_local_folder",lambda p:p)
    return tmp_path


def completed_meeting(root):
    from engine.encrypted_meeting import EncryptedMeeting
    meeting=EncryptedMeeting.create_internal(root,source_name="private-meeting.wav",
        source_sha256="a"*64,source_bytes=123,settings_sha256="b"*64,
        duration_seconds=10,part_count=2)
    rows=[
        {"part":1,"start":1.0,"end":2.0,"text":"PRIVATE ORIGINAL ALPHA"},
        {"part":2,"start":5.0,"end":6.0,"text":"PRIVATE ORIGINAL BETA"},
    ]
    generation=meeting.append({"part":1,"request_sha256":"c"*64,"pcm_sha256":"d"*64,
        "rows":[rows[0]]},expected_generation=meeting.read()[0])
    generation=meeting.append({"part":2,"request_sha256":"e"*64,"pcm_sha256":"f"*64,
        "rows":[rows[1]]},expected_generation=generation)
    meeting.set_status("complete",expected_generation=generation)
    return meeting


def test_history_dialog_lists_only_authenticated_projects(app,root):
    from desktop.encrypted_transcript_dialog import EncryptedMeetingHistoryDialog
    meeting=completed_meeting(root)
    dialog=EncryptedMeetingHistoryDialog(root,lambda en,es:en)
    assert dialog.items.count()==1
    item=dialog.items.item(0)
    assert "private-meeting.wav" in item.text()
    assert item.data(256)==meeting.identity
    assert dialog.open_button.isEnabled()
    dialog.open_selected()
    assert dialog.selected_project_id==meeting.identity
    dialog.deleteLater();app.processEvents()


def test_encrypted_editor_saves_immutable_revision_and_locks_original(app,root,monkeypatch):
    from PySide6.QtWidgets import QMessageBox
    from desktop.encrypted_transcript_dialog import EncryptedTranscriptDialog
    meeting=completed_meeting(root)
    monkeypatch.setattr(QMessageBox,"information",lambda *args,**kwargs:QMessageBox.StandardButton.Ok)
    dialog=EncryptedTranscriptDialog(root,meeting.identity,lambda en,es:en)
    assert dialog.rows.count()==2
    assert dialog.save_button.isEnabled() is False
    dialog.rows.setCurrentRow(0)
    dialog.editor.setText("PRIVATE CORRECTED ALPHA")
    dialog.edit_row("PRIVATE CORRECTED ALPHA")
    assert dialog.save_button.isEnabled()
    dialog.save_revision()
    reopened=meeting.__class__.open_internal(root,meeting.identity)
    revisions=reopened.list_revisions()
    assert len(revisions)==1
    assert reopened.load_revision(revisions[0]["id"])[0]["text"]=="PRIVATE CORRECTED ALPHA"
    assert reopened.read()[2][0]["rows"][0]["text"]=="PRIVATE ORIGINAL ALPHA"
    assert dialog.current_revision_id==revisions[0]["id"]
    dialog.versions.setCurrentIndex(0)
    assert not dialog.editor.isEnabled() and not dialog.save_button.isEnabled()
    dialog.deleteLater();app.processEvents()


def test_only_latest_encrypted_revision_is_editable(app,root):
    from desktop.encrypted_transcript_dialog import EncryptedTranscriptDialog
    meeting=completed_meeting(root)
    generation,_,checkpoints=meeting.read()
    original=[dict(row) for entry in checkpoints for row in entry["rows"]]
    original.sort(key=lambda row:(row["start"],row["part"]))
    digest=meeting.transcript_sha256()
    first=[dict(row) for row in original];first[0]["text"]="FIRST REVISION"
    saved=meeting.save_revision(first,expected_generation=generation,
        expected_transcript_sha256=digest,expected_parent_revision_id=None)
    current=meeting.__class__.open_internal(root,meeting.identity)
    second=[dict(row) for row in first];second[1]["text"]="SECOND REVISION"
    current.save_revision(second,expected_generation=current.read()[0],
        expected_transcript_sha256=digest,expected_parent_revision_id=saved["revision_id"])
    dialog=EncryptedTranscriptDialog(root,meeting.identity,lambda en,es:en)
    assert dialog.current_revision_id==dialog.latest_revision_id
    assert dialog.editor.isEnabled()
    dialog.versions.setCurrentIndex(1)
    assert dialog.current_revision_id==saved["revision_id"]
    assert not dialog.editor.isEnabled()
    dialog.deleteLater();app.processEvents()


def test_encrypted_player_uses_authenticated_device_without_file_picker(app,root,monkeypatch):
    from desktop import encrypted_transcript_dialog as module
    from desktop.transcript_player import TranscriptPlayer
    meeting=completed_meeting(root)
    dialog=module.EncryptedTranscriptDialog(root,meeting.identity,lambda en,es:en)
    class Reader:
        samples=16000
    monkeypatch.setattr(module,"open_internal",lambda *_:Reader())
    loaded=[]
    original=TranscriptPlayer.load_encrypted
    monkeypatch.setattr(TranscriptPlayer,"load_encrypted",lambda self,reader:loaded.append(reader))
    dialog.open_player()
    assert len(loaded)==1 and loaded[0].samples==16000
    assert dialog.player_panel.choose.isEnabled() is False
    dialog.player_panel.shutdown()
    dialog.deleteLater();app.processEvents()


def test_encrypted_history_bridge_is_disabled_by_default(app):
    from desktop.main import DesktopBridge
    bridge=DesktopBridge()
    assert bridge.getEncryptedStorageQAEnabled() is False
    messages=[]
    bridge.failed.connect(messages.append)
    bridge.openEncryptedMeetingHistory()
    assert len(messages)==1 and "disabled" in messages[0].lower()


def test_encrypted_editor_rejects_incomplete_meeting(app,root):
    from engine.encrypted_meeting import EncryptedMeeting
    from desktop.encrypted_transcript_dialog import EncryptedTranscriptDialog
    meeting=EncryptedMeeting.create_internal(root,source_name="unfinished.wav",
        source_sha256="1"*64,source_bytes=123,settings_sha256="2"*64,
        duration_seconds=10,part_count=1)
    meeting.append({"part":1,"request_sha256":"3"*64,"pcm_sha256":"4"*64,
        "rows":[{"part":1,"start":1.0,"end":2.0,"text":"unfinished"}]},
        expected_generation=meeting.read()[0])
    with pytest.raises(ValueError,match="completed encrypted transcript"):
        EncryptedTranscriptDialog(root,meeting.identity,lambda en,es:en)
