import os
from pathlib import Path

import pytest


def test_local_webengine_disables_webgl():
    from PySide6.QtWidgets import QApplication
    from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineSettings
    from desktop.web_rendering import harden_page_settings
    app = QApplication.instance() or QApplication([])
    page = QWebEnginePage()
    attribute = QWebEngineSettings.WebAttribute.WebGLEnabled
    page.settings().setAttribute(attribute, True)
    harden_page_settings(page.settings())
    assert not page.settings().testAttribute(attribute)
    del page
    app.processEvents()


def test_main_window_applies_policy_before_loading_html():
    source = (Path(__file__).resolve().parents[1] / 'desktop' / 'main.py').read_text(encoding='utf-8')
    assert source.index('harden_page_settings(self.page().settings())') < source.index('self.web.load(QUrl.fromLocalFile')


def test_paint_flags_do_not_disable_sandbox(monkeypatch):
    from desktop import web_rendering
    monkeypatch.setattr(web_rendering.sys, 'platform', 'win32')
    monkeypatch.delenv('QTWEBENGINE_DISABLE_SANDBOX', raising=False)
    monkeypatch.delenv('QTWEBENGINE_CHROMIUM_FLAGS', raising=False)
    web_rendering.configure_web_rendering()
    assert '--no-sandbox' not in os.environ['QTWEBENGINE_CHROMIUM_FLAGS'].split()
    assert 'QTWEBENGINE_DISABLE_SANDBOX' not in os.environ
