"""Browser regression for optional audio settings and real bridge payload."""
from pathlib import Path
import os
import shutil
import pytest
from playwright.sync_api import sync_playwright

HTML=Path(__file__).resolve().parents[1]/'MEETINGSPLIT_PREVIEW_v0.8.6.html'
BROWSER=os.environ.get('CHROMIUM_BINARY') or shutil.which('chromium') or shutil.which('google-chrome')
pytestmark=pytest.mark.skipif(not BROWSER,reason='Chromium required')

BRIDGE = r"""
<script>
window.audioQA={payload:null,signals:{}};
window.qt={webChannelTransport:{}};
window.QWebChannel=function(transport,ready){
  const desktop={};
  for(const event of ['fileSelected','folderSelected','progress','completed','failed','cancelled','transcriptionDeviceChanged']){
    desktop[event]={connect:fn=>window.audioQA.signals[event]=fn};
  }
  desktop.getDefaultOutput=fn=>fn('C:/QA');
  desktop.getUILanguage=fn=>fn('en');
  desktop.setUILanguage=()=>{};
  desktop.startJob=value=>window.audioQA.payload=JSON.parse(value);
  desktop.createReviewedListening=()=>window.audioQA.reviewRequested=true;
  desktop.getResultIndex=fn=>fn(JSON.stringify([
    {name:'AUDIO_MEJORADO.wav',label:'Copia de audio mejorado (WAV)'},
    {name:'PLAN_REVISION_SILENCIOS.json',label:'Plan de revisión de silencios (JSON)'},
    {name:'TRANSCRIPCION_SIN_MARCAS.txt',label:'Transcripción sin marcas de tiempo'},
    {name:'personal.txt',label:'Unrelated file'}]));
  desktop.openOutputFile=name=>window.audioQA.opened=name;
  ready({objects:{desktop}});
};
</script>
"""


def test_audio_controls_and_payload_in_both_languages():
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=BROWSER,headless=True,args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':1366,'height':768})
        errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        html=HTML.read_text(encoding='utf-8').replace('<head>','<head>'+BRIDGE,1)
        page.set_content(html,wait_until='load')
        page.locator('.nav-item[data-go="settings"]').click()
        page.locator('.audio-options summary').click()
        assert page.locator('.audio-options summary').inner_text()=='Advanced audio options'
        assert page.locator('#split-mode').input_value()=='silence'
        assert page.locator('#noise-reduction-db').input_value()=='0'
        assert not page.locator('#normalize-audio').is_checked()
        assert not page.locator('#silence-review').is_checked()
        page.locator('#split-mode').select_option('fixed')
        page.locator('#noise-reduction-db').select_option('6')
        page.locator('#normalize-audio').check()
        page.locator('#silence-review').check()
        page.locator('#lang-es').click()
        assert page.locator('.audio-options summary').inner_text()=='Opciones avanzadas de audio'
        assert page.locator('#split-mode').input_value()=='fixed'
        assert page.locator('#normalize-audio').is_checked()
        assert page.locator('#silence-review').is_checked()
        assert page.evaluate('document.documentElement.scrollHeight <= innerHeight + 1')
        page.evaluate("window.audioQA.signals.fileSelected('C:/QA/test.wav')")
        page.locator('.nav-item[data-go="process"]').click()
        page.locator('#start-job').click()
        data=page.evaluate('window.audioQA.payload')
        assert data['split_mode']=='fixed'
        assert data['noise_reduction_db']=='6'
        assert data['normalize_audio'] is True and data['silence_review'] is True
        assert data['local_summary'] is False
        page.evaluate("window.audioQA.signals.completed('C:/QA/MeetingSplit-test')")
        assert page.locator('#result-files button').count()==3
        assert page.locator('#result-files button').filter(has_text='Copia de audio mejorado').count()==1
        page.locator('#lang-en').click()
        page.locator('#result-files button').filter(has_text='Enhanced audio copy').click()
        assert page.evaluate('window.audioQA.opened')=='AUDIO_MEJORADO.wav'
        assert not page.locator('#result-files').get_by_text('Unrelated file').count()
        assert page.locator('#review-silences').is_visible()
        page.locator('#review-silences').click()
        assert page.evaluate('window.audioQA.reviewRequested') is True
        assert page.locator('#view-process').is_visible()
        page.evaluate("window.audioQA.signals.cancelled('Cancelled')")
        assert not page.locator('#start-job').is_disabled()
        assert not errors
        browser.close()
