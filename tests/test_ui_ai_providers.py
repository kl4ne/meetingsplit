"""Chrome UI acceptance. Separate screens, no stacked long home page."""
from pathlib import Path
import os, shutil
import pytest
from playwright.sync_api import sync_playwright

HTML=Path(__file__).resolve().parents[1]/'MEETINGSPLIT_PREVIEW_v0.8.6.html'
BROWSER=os.environ.get('CHROMIUM_BINARY') or shutil.which('chromium') or shutil.which('google-chrome')
pytestmark=pytest.mark.skipif(not BROWSER,reason='Requires Chromium browser for visual QA')

@pytest.mark.parametrize('width,height',[ (1440,900),(1366,768),(1920,1080) ])
def test_manual_generic_profile_does_not_enable_local_ai():
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=BROWSER,headless=True,args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':1366,'height':768})
        errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.set_content(HTML.read_text(encoding='utf-8'),wait_until='load')
        page.locator('.nav-item[data-go="settings"]').click()
        page.locator('#minutes').select_option('5')
        page.locator('#provider').select_option('generic')
        assert page.locator('#minutes').input_value()=='5'
        assert page.locator('#plan').is_disabled()
        assert 'No connection to external services' in page.locator('#provider-hint').inner_text()
        assert not page.locator('#local-summary').is_checked()
        page.locator('#lang-es').click()
        assert 'No se conecta a servicios externos' in page.locator('#provider-hint').inner_text()
        page.locator('#provider').select_option('gemini')
        assert not page.locator('#plan').is_disabled()
        assert not page.locator('#local-summary').is_checked()
        assert not errors
        browser.close()
