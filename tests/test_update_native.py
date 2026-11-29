"""Native offline update readiness: production actions remain unavailable."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
import pytest
pytest.importorskip('PySide6')
from PySide6.QtWidgets import QApplication
from desktop import update_dialog,main
from desktop.version import VERSION

@pytest.fixture
def app():
    instance=QApplication.instance() or QApplication([])
    yield instance
    instance.processEvents()


@pytest.mark.parametrize('language',['en','es'])
def test_update_dialog_fails_closed(app,language,monkeypatch):
    from engine import update_transport
    monkeypatch.setattr(update_transport,'_connect',lambda *_:pytest.fail('No update connection allowed'))
    dialog=update_dialog.UpdateDialog(lambda en,es:en if language=='en' else es)
    assert dialog.windowTitle()==('MeetingSplit updates' if language=='en' else 'Actualizaciones de MeetingSplit')
    assert not dialog.check_button.isEnabled()
    assert not dialog.download_button.isEnabled()
    dialog.check_button.click()
    dialog.download_button.click()
    assert ('not configured' if language=='en' else 'no está configurado') in dialog.status.text()
    dialog.deleteLater()


def test_native_bridge_does_not_open_update_dialog_while_processing(app,monkeypatch):
    bridge=main.DesktopBridge()
    calls=[]
    monkeypatch.setattr(update_dialog.UpdateDialog,'exec',lambda self:calls.append(self.windowTitle()))
    bridge.openUpdates()
    assert len(calls)==1
    from types import SimpleNamespace
    bridge._thread=SimpleNamespace(isRunning=lambda:True)
    bridge.openUpdates()
    assert len(calls)==1
    bridge._thread=None
    bridge.deleteLater()
