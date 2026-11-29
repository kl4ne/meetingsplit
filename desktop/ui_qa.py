"""Headless frozen WebEngine render test; no settings, dialogs or meeting data."""
import json
from pathlib import Path
from desktop.version import VERSION
from desktop.main import MainWindow
from PySide6.QtCore import QSettings,QTimer
from PySide6.QtWidgets import QApplication


def main(output_path):
    app=QApplication.instance() or QApplication([])
    # Keep Qt alive long enough to dispose the WebEngine view before the
    # default profile and Chromium are shut down.
    app.setQuitOnLastWindowClosed(False)
    settings_path=str(Path(output_path).parent/'qa-settings')
    QSettings.setDefaultFormat(QSettings.Format.IniFormat)
    for scope in (QSettings.Scope.UserScope,QSettings.Scope.SystemScope):
        QSettings.setPath(QSettings.Format.IniFormat,scope,settings_path)
    settings=QSettings('MeetingSplit','MeetingSplit')
    settings.setValue('storage/data_root',str(Path(output_path).resolve().parent))
    settings.sync()
    view=MainWindow()
    result={'ok':False,'teardown_complete':False,
            'test':'isolated MainWindow paint on open, maximize, restore and teardown'}
    closing=False
    timer=QTimer()
    timer.setSingleShot(True)

    def destroyed(*_):
        result['teardown_complete']=True
        # Quit on the next event turn, after QObject child destruction.
        QTimer.singleShot(0,app.quit)

    def finish():
        nonlocal closing
        if closing:
            return
        closing=True
        timer.stop()
        view.web.loadFinished.disconnect(done)
        view.web.stop()
        page=view.page()
        page.setWebChannel(None)
        page.profile().setUrlRequestInterceptor(None)
        view.destroyed.connect(destroyed)
        view.close()
        view.deleteLater()

    def timeout():
        result['error']='UI render timed out'
        finish()

    def rendered():
        image=view.web.grab().toImage()
        if image.isNull():
            return False
        samples={image.pixelColor(x*image.width()//10,y*image.height()//10).name()
                 for x in range(1,10) for y in range(1,10)}
        return len(samples)>3 and sum(color!='#000000' for color in samples)>3

    def inspect_window(state):
        if closing:
            return
        result[state]=rendered()
        if state=='initial_frame':
            view.showMaximized()
            QTimer.singleShot(700,lambda:inspect_window('maximized_frame'))
        elif state=='maximized_frame':
            view.showNormal()
            QTimer.singleShot(700,lambda:inspect_window('restored_frame'))
        else:
            result['ok']=result['dom_ok'] and all(result[key] for key in
                ('initial_frame','maximized_frame','restored_frame'))
            finish()

    def done(state):
        if closing:
            return
        if not state:
            result['error']='HTML load failed';finish();return
        def inspect(data):
            if closing:
                return
            data=json.loads(data) if isinstance(data,str) and data else {}
            result.update(data)
            result['dom_ok']=bool(data.get('screens')==5 and data.get('active')==1 and data.get('language')=='en'
                              and data.get('version_label','').endswith('v'+VERSION))
            QTimer.singleShot(700,lambda:inspect_window('initial_frame'))
        view.page().runJavaScript('JSON.stringify({screens:document.querySelectorAll(".screen").length,active:document.querySelectorAll(".active-screen").length,language:document.documentElement.lang,version_label:document.querySelector(".version-chip").textContent.trim()})',inspect)
    view.web.loadFinished.connect(done)
    timer.timeout.connect(timeout);timer.start(30000)
    view.show()
    app.exec()
    result['ok']=result['ok'] and result['teardown_complete']
    Path(output_path).write_text(json.dumps(result,indent=2),encoding='utf-8')
    return 0 if result['ok'] else 2
