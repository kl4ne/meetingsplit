"""Synthetic Qt probe under MSIX identity; never opens a meeting or network URL."""
import ctypes
from ctypes import wintypes
from pathlib import Path
import sys


def package_name():
    fn=ctypes.windll.kernel32.GetCurrentPackageFullName
    fn.argtypes=[ctypes.POINTER(wintypes.UINT),wintypes.LPWSTR]
    fn.restype=wintypes.LONG
    size=wintypes.UINT()
    if fn(ctypes.byref(size),None)!=122 or not size.value:
        raise RuntimeError('Package identity absent')
    name=ctypes.create_unicode_buffer(size.value)
    if fn(ctypes.byref(size),name)!=0:
        raise RuntimeError('Package identity query failed')
    return name.value


def main():
    if len(sys.argv)!=3 or sys.argv[1] not in ('seed','verify'):
        return 2
    root=Path(sys.argv[2]).resolve(strict=True)
    if not root.name.startswith('msix-runtime-') or not (root/'qa-sentinel.txt').is_file():
        return 2
    result=root/'result.txt'
    try:
        identity=package_name()
        from PySide6.QtCore import QSettings,QTimer,qVersion
        from PySide6.QtWidgets import QApplication
        from PySide6.QtWebEngineCore import QWebEngineProfile,QWebEngineUrlRequestInterceptor
        from PySide6.QtWebEngineWidgets import QWebEngineView
        from PySide6.QtMultimedia import QMediaPlayer,QAudioOutput
        app=QApplication([sys.argv[0]])
        settings=QSettings('MeetingSplit.Feasibility.QA','SyntheticQt')
        if sys.argv[1]=='seed':
            settings.setValue('storage/data_root',str(root))
            settings.setValue('ui/language','es')
            settings.sync()
            if settings.status()!=QSettings.Status.NoError:
                raise RuntimeError('QSettings sync failed')
        if settings.value('storage/data_root')!=str(root) or settings.value('ui/language')!='es':
            raise RuntimeError('QSettings data missing or altered')
        class LocalOnly(QWebEngineUrlRequestInterceptor):
            def interceptRequest(self,info):
                if info.requestUrl().scheme() not in ('data','about','qrc'):
                    info.block(True)
        view=QWebEngineView()
        blocker=LocalOnly(view)
        profile=QWebEngineProfile.defaultProfile()
        profile.setUrlRequestInterceptor(blocker)
        view.resize(480,320)
        status={'ok':False,'message':'Qt load timed out'}
        def finished():
            profile.setUrlRequestInterceptor(None)
            view.close()
            view.deleteLater()
            QTimer.singleShot(250,app.quit)
        def checked(value):
            status.update(ok=value=='MSIX-QT-OK',message='DOM value: '+str(value))
            if status['ok']:
                pix=view.grab()
                status['ok']=not pix.isNull() and pix.width()>0 and pix.height()>0
            finished()
        def loaded(ok):
            if ok:
                view.page().runJavaScript("document.getElementById('proof').textContent",checked)
            else:
                status['message']='WebEngine load failed'
                finished()
        timer=QTimer()
        timer.setSingleShot(True)
        timer.timeout.connect(finished)
        app.setQuitOnLastWindowClosed(False)
        view.loadFinished.connect(loaded)
        view.show()
        timer.start(20000)
        view.setHtml('<html><body><p id="proof">MSIX-QT-OK</p></body></html>')
        app.exec()
        timer.stop()
        if not status['ok']:
            raise RuntimeError(status['message'])
        result.write_text('PASS\n'+identity+'\nQt '+qVersion()+'; QSettings; WebEngine DOM/grab; multimedia imports\n',encoding='utf-8')
        return 0
    except Exception as exc:
        result.write_text('FAIL\n'+type(exc).__name__+': '+str(exc),encoding='utf-8')
        return 1


if __name__=='__main__':
    raise SystemExit(main())
