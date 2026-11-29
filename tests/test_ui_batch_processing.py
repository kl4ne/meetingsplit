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


def test_batch_progress_and_bilingual_queue_access():
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=BROWSER,headless=True,args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':1366,'height':768})
        errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.set_content(HTML.read_text(encoding='utf-8').replace('<head>','<head>'+BRIDGE,1),wait_until='load')
        page.locator('.nav-item[data-go="process"]').click()
        page.locator('#start-batch').click()
        data=page.evaluate('window.audioQA.batch')
        assert data and 'local_summary' not in data and 'resume_requested' not in data
        page.evaluate('window.audioQA.signals.batchStarted()')
        assert page.locator('#start-batch').is_disabled()
        assert page.locator('#cancel-job').is_visible()
        page.evaluate("""window.audioQA.signals.batchFinished(JSON.stringify({complete:2,total:3,status:'needs_review'}))""")
        assert not page.locator('#start-batch').is_disabled()
        assert '2/3' in page.locator('#job-status').inner_text()
        assert page.locator('#state-label').inner_text()=='QUEUE NEEDS REVIEW'
        page.locator('#lang-es').click()
        assert page.locator('#state-label').inner_text()=='COLA REQUIERE REVISIÓN'
        page.locator('#batch-queues').click()
        assert page.evaluate('window.audioQA.queues') is True
        assert not errors
        browser.close()
