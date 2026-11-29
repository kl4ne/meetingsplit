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
  for(const event of ['fileSelected','folderSelected','progress','completed','failed','cancelled','transcriptionDeviceChanged','batchStarted','batchFinished']){
    desktop[event]={connect:fn=>window.audioQA.signals[event]=fn};
  }
  desktop.getDefaultOutput=fn=>fn('C:/QA');
  desktop.getUILanguage=fn=>fn('en');
  desktop.setUILanguage=()=>{};
  desktop.startJob=value=>window.audioQA.payload=JSON.parse(value);
  desktop.startBatch=value=>window.audioQA.batch=JSON.parse(value);
  desktop.openBatchQueues=()=>window.audioQA.queues=true;
  desktop.openUpdates=()=>window.audioQA.updates=(window.audioQA.updates||0)+1;
  desktop.editTranscript=()=>window.audioQA.editRequested=true;
  desktop.openMeetingHistory=()=>window.audioQA.historyRequested=true;
  desktop.createReviewedListening=()=>window.audioQA.reviewRequested=true;
  desktop.getResultIndex=fn=>fn(JSON.stringify([
    {name:'AUDIO_MEJORADO.wav',label:'Copia de audio mejorado (WAV)'},
    {name:'PLAN_REVISION_SILENCIOS.json',label:'Plan de revisión de silencios (JSON)'},
    {name:'TRANSCRIPCION_SIN_MARCAS.txt',label:'Transcripción sin marcas de tiempo'},
    {name:'TRANSCRIPCION_MARCAS_TIEMPO.json',label:'Transcripción con marcas (JSON)'},
    {name:'personal.txt',label:'Unrelated file'}]));
  desktop.openOutputFile=name=>window.audioQA.opened=name;
  ready({objects:{desktop}});
};
</script>
"""


def test_update_dialog_entry_bilingual_and_busy_guard():
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=BROWSER,headless=True,args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':1366,'height':768})
        errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.set_content(HTML.read_text(encoding='utf-8').replace('<head>','<head>'+BRIDGE,1),wait_until='load')
        page.locator('.nav-item[data-go="settings"]').click()
        assert page.locator('#open-updates').inner_text()=='MeetingSplit updates'
        page.locator('#open-updates').click()
        assert page.evaluate('window.audioQA.updates')==1
        page.locator('#lang-es').click()
        assert page.locator('#open-updates').inner_text()=='Actualizaciones de MeetingSplit'
        page.evaluate('window.audioQA.signals.batchStarted()')
        page.locator('.nav-item[data-go="settings"]').click()
        page.locator('#open-updates').click()
        assert page.evaluate('window.audioQA.updates')==1
        assert not errors
        browser.close()
