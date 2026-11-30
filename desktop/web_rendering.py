"""Process-local WebEngine paint settings for the Windows desktop UI."""
import os
import sys


def configure_web_rendering():
    if sys.platform=='win32':
        flags=os.environ.get('QTWEBENGINE_CHROMIUM_FLAGS','')
        for flag in ('--disable-gpu','--disable-gpu-compositing'):
            if flag not in flags.split():
                flags=(flags+' '+flag).strip()
        os.environ['QTWEBENGINE_CHROMIUM_FLAGS']=flags


def harden_page_settings(settings):
    """Disable unused WebGL for MeetingSplit's local HTML UI.

    Does not alter the Chromium sandbox or transcription GPU configuration.
    This is defense in depth, not a substitute for patched WebEngine binaries.
    """
    from PySide6.QtWebEngineCore import QWebEngineSettings
    settings.setAttribute(QWebEngineSettings.WebAttribute.WebGLEnabled, False)
