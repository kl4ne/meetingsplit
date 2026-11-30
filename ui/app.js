(function(){
'use strict';
const el = (id) => document.getElementById(id);
el('open-updates').addEventListener('click',()=>{
  if(!working&&bridge&&typeof bridge.openUpdates==='function')bridge.openUpdates();
});
const encryptedHistoryButton=el('encrypted-meeting-history');
if(encryptedHistoryButton)encryptedHistoryButton.addEventListener('click',()=>{
  if(!working&&bridge&&typeof bridge.openEncryptedMeetingHistory==='function')bridge.openEncryptedMeetingHistory();
});
el('setup-components').addEventListener('click',()=>{
  if(bridge && typeof bridge.configureComponents==='function')bridge.configureComponents();
});
const screens = ['home','import','settings','process','results'];
const names = {home:'Inicio',import:'Importar audio',settings:'Configuración',process:'Procesamiento',results:'Resultados'};
const enDictionary=window.MeetingSplitLocales.englishBySpanish;
let transcriptionDevice='', liveTranscriptionDevice='';
let uiLocale='en', currentPage='home', statusOriginal='', stateLabelOriginal='', currentNotice='';
const staticText=[];
const SKIP_DYNAMIC=new Set(['page-crumb','file-title','file-sub','folder-display','state-label','job-status',
'result-eyebrow','result-heading','result-description','result-path','result-files','result-minutes-status','result-device','provider-hint']);
function translate(text){
  if(uiLocale==='es')return text;
  const direct=enDictionary[text];if(direct)return direct;
  // Native processing emits useful progress from Python. Translate without discarding counts.
  let m;
  if((m=/^Grabaciones completadas: (\d+)\/(\d+)\. Revisa las colas guardadas\.$/.exec(text)))return 'Recordings completed: '+m[1]+'/'+m[2]+'. Review saved queues.';
  if((m=/^Exportando audio (\d+) de (\d+)$/.exec(text)))return `Exporting audio ${m[1]} of ${m[2]}`;
  if((m=/^Transcribiendo audio (\d+) de (\d+)$/.exec(text)))return `Transcribing audio ${m[1]} of ${m[2]}`;
  if((m=/^Analizando evidencias \/ Checking evidence: (\d+)\/(\d+)$/.exec(text)))return `Checking evidence: ${m[1]}/${m[2]}`;
  if((m=/^Dividiendo sección (\d+) \/ Splitting evidence section \d+$/.exec(text)))return `Splitting evidence section ${m[1]}`;
  if((m=/^Reintentando con CPU y modelo ([\w-]+)\. Puede tardar varios minutos por fragmento\.$/.exec(text)))return `Retrying with CPU and the ${m[1]} model. Each clip may take several minutes.`;
  if(text.startsWith('Error: '))return 'Error: '+translate(text.slice(7));
  if(text.startsWith('CUDA no disponible ('))return text.replace('CUDA no disponible (','CUDA unavailable (').replace('Usando CPU en modo seguro.','Using CPU in safe mode.');
  return text;
}
function translatePreserveWhitespace(text){const s=text.trim();return s&&enDictionary[s]?text.replace(s,translate(s)):text;}
function collectStaticText(){
  const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
  let node;
  while((node=w.nextNode())){
    const parent=node.parentElement;
    if(!parent || ['SCRIPT','STYLE'].includes(parent.tagName)||parent.closest('#developer-signature')||parent.closest('#ui-language-control'))continue;
    if(parent.closest('[id]') && SKIP_DYNAMIC.has(parent.closest('[id]').id))continue;
    const source=node.nodeValue.trim();
    if(enDictionary[source])staticText.push({node,source,original:node.nodeValue});
  }
}
function setStateLabel(spanish){stateLabelOriginal=spanish;el('state-label').textContent=translate(spanish);}
function updateLocalizedDynamicFields(){
  const initial={
    'file-title':'Seleccionar grabación',
    'folder-display':'Pendiente: elegir carpeta local',
    'state-label':'ESPERANDO GRABACIÓN',
    'job-status':'Importa una grabación para comenzar.',
    'result-eyebrow':'TODAVÍA NO HAY UNA REUNIÓN PROCESADA',
    'result-description':'Cuando termine una reunión, podrás abrir la carpeta elegida y consultar los archivos generados sin salir de MeetingSplit.'
  };
  for(const [id,source] of Object.entries(initial)){
    const node=el(id),current=node.textContent;
    if(current===source||current===enDictionary[source])node.textContent=translate(source);
  }
  // Only reset placeholder text when there is no actual meeting result.
  if(!resultPath){
    const heading=el('result-heading');
    const first=heading.firstChild,last=heading.querySelector('em');
    if(first&&last){first.textContent=translate('Tu información,')+' ';last.textContent=translate('organizada con claridad.');}
  }else{
    el('result-eyebrow').textContent=translate('PROCESAMIENTO COMPLETADO');
    el('result-heading').innerHTML=translate('Reunión lista.')+'<br><em>'+translate('Información organizada.')+'</em>';
    el('result-description').textContent=translate('El ZIP organizado reúne tus archivos por tipo. La carpeta de trabajo contiene los archivos que usa la app.');
  }
}
function saveUILocale(lang){try{localStorage.setItem('meetingsplit-ui-language',lang);}catch(_){} if(bridge && typeof bridge.setUILanguage==='function')bridge.setUILanguage(lang);}
function applyUILocale(lang,persist=true){
  uiLocale=lang==='es'?'es':'en';
  document.documentElement.lang=uiLocale;
  document.title=uiLocale==='en'?'MeetingSplit · Private Meeting Studio':'MeetingSplit · Estudio privado de reuniones';
  staticText.forEach(({node,original,source})=>{
    // Never overwrite a user-supplied path, meeting filename or changed result.
    if(node.isConnected)node.nodeValue=original.replace(source,translate(source));
  });
  document.querySelectorAll('.ui-lang-btn').forEach(b=>{
    const active=b.dataset.locale===uiLocale;
    b.classList.toggle('selected',active);b.setAttribute('aria-pressed',String(active));
  });
  el('language-label').textContent=uiLocale==='en'?'LANGUAGE':'IDIOMA';
  const support=el('support-development');
  if(support){
    support.title=uiLocale==='en'?'Open secure PayPal contribution page':'Abrir página segura de aportaciones en PayPal';
    support.setAttribute('aria-label',uiLocale==='en'?'Support MeetingSplit development':'Apoyar el desarrollo de MeetingSplit');
  }
  el('ui-language-control').setAttribute('aria-label',uiLocale==='en'?'Interface language':'Idioma de la aplicación');
  const sidebar=document.querySelector('.sidebar');
  sidebar.setAttribute('aria-label',uiLocale==='en'?'Main navigation':'Navegación principal');
  el('primary-navigation').setAttribute('aria-label',uiLocale==='en'?'Screens':'Pantallas');
  el('page-crumb').textContent=translate(names[currentPage]);
  el('screen-container').setAttribute('aria-label',translate(names[currentPage]));
  updateLocalizedDynamicFields();
  showWorking();updateJobElapsed();
  recommendation(false);
  if(statusOriginal)el('job-status').textContent=translate(statusOriginal);
  if(stateLabelOriginal)el('state-label').textContent=translate(stateLabelOriginal);
  if(resultIndexJSON)renderResults(resultIndexJSON);
  renderSummaryStatus(summaryStatus);
  renderTranscriptionDevice(transcriptionDevice);
  renderLiveTranscriptionDevice(liveTranscriptionDevice);
  if(persist)saveUILocale(uiLocale);
}
window.meetingSplitSetUILanguage=applyUILocale;
document.querySelectorAll('.ui-lang-btn').forEach(b=>b.addEventListener('click',()=>applyUILocale(b.dataset.locale)));
function savedUILocale(){try{return localStorage.getItem('meetingsplit-ui-language')||'en';}catch(_){return 'en';}}
collectStaticText();
let bridge = null, working = false, chosenFile = '', resultPath = '', resultIndexJSON = '', summaryStatus = '';
let jobStarted = 0, jobTimer = null;
function formatElapsed(seconds){const m=Math.floor(seconds/60);return String(m).padStart(2,'0')+':'+String(seconds%60).padStart(2,'0');}
function showWorking(){
  const button=el('start-job');
  button.disabled=working;el('resume-job').disabled=working;
  for(const id of ['start-batch','batch-queues','results-batch-queues'])el(id).disabled=working;button.classList.toggle('processing',working);
  button.setAttribute('aria-busy',working?'true':'false');
  button.innerHTML = working ? ('<span class="processing-spinner" aria-hidden="true"></span> '+(uiLocale==='en'?'PROCESSING…':'PROCESANDO…'))
                             : (translate('INICIAR PROCESAMIENTO')+' <span>↗</span>');
}
function updateJobElapsed(){
  const node=el('job-elapsed');if(!node)return;
  node.hidden=!working;
  if(working){const sec=Math.max(0,Math.floor((Date.now()-jobStarted)/1000));
    node.textContent=(uiLocale==='en'?'Time elapsed: ':'Tiempo transcurrido: ')+formatElapsed(sec)+
      (uiLocale==='en'?' · Working locally.':' · Trabajo local.');}
}
const navItems = Array.from(document.querySelectorAll('.nav-item'));

function navigate(page){
  if(!screens.includes(page)) return;
  currentPage=page;
  screens.forEach((key)=>{
    const node = el('view-'+key);
    node.hidden = key!==page;
    node.classList.toggle('active-screen',key===page);
  });
  navItems.forEach((node)=>{
    const selected = node.dataset.go===page;
    node.classList.toggle('active',selected);
    if(selected) node.setAttribute('aria-current','page');
    else node.removeAttribute('aria-current');
  });
  el('page-crumb').textContent=translate(names[page]);
  el('view-'+page).scrollTop=0;
  el('screen-container').setAttribute('aria-label',translate(names[page]));
}
window.meetingSplitNavigate = navigate; // Used only for UI inspection and tests.
document.querySelectorAll('[data-go]').forEach((node)=>node.addEventListener('click',()=>navigate(node.dataset.go)));

const wave=el('wave-svg');
if(wave){
  let bars='';
  for(let i=0;i<84;i++){
    const level=Math.abs(Math.sin(i*1.98)*Math.cos(i*.337))*.83+Math.abs(Math.cos(i*.71))*.13;
    const h=4+level*75;
    bars+=`<rect x="${2+i*3.67}" y="${((105-h)/2).toFixed(1)}" width="2.2" height="${h.toFixed(1)}" rx="1" fill="${i<28?'#b28343':i<58?'#f2d69b':'#bf9655'}" />`;
  }
  wave.innerHTML=bars;
}
function setStatus(message,pct){
  statusOriginal=message;
  el('job-status').textContent=translate(message);
  el('progress-fill').style.width=Math.max(0,Math.min(100,Number(pct)||0))+'%';
}
function recommendation(adjustDuration=true){
  const ai=el('provider').value,plan=el('plan').value;
  const target=ai==='gemini'&&plan==='free'?5:(ai==='gemini'?20:15);
  el('plan').disabled=ai==='generic';
  if(adjustDuration&&ai!=='generic')el('minutes').value=String(target);
  let note;
  if(ai==='generic')note='Exportación manual: selecciona la duración que prefieras. No se conecta a servicios externos.';
  else if(ai==='gemini'&&plan==='free')note='Perfil conservador: 5 minutos por fragmento. Verifica el límite total de audio de tu plan; también puedes entregar la transcripción de texto.';
  else if(ai==='chatgpt'&&plan==='free')note='ChatGPT Free puede tener restricciones para audios. MeetingSplit produce texto local para utilizarlo como alternativa.';
  else note=`Sugerencia para ${ai==='gemini'?'Gemini':'ChatGPT'} de pago: ${target} min por archivo, contando el solapamiento. Los límites reales pueden cambiar.`;
  currentNotice=note;
  el('provider-hint').lastElementChild.textContent=translate(note);
}
el('provider').addEventListener('change',recommendation);
el('plan').addEventListener('change',recommendation);

// Voluntary support opens the owner-provided PayPal NCP link ONLY on click.
// Preview: standard HTTPS anchor opens the browser tab. Native: Qt bridge
// opens the same URL in the user's system browser, with no SDK in the app.
const supportButton=el('support-development');
if(supportButton) supportButton.addEventListener('click',(event)=>{
  if(bridge && typeof bridge.openPayPalSupport==='function'){
    event.preventDefault();
    bridge.openPayPalSupport();
  }
});
el('choose-file').addEventListener('click',()=>{
  if(bridge) bridge.pickFile();
  else {navigate('process');setStatus('Esta vista previa no puede abrir archivos. La selección funciona al ejecutar la aplicación Windows.',0);}
});
el('choose-output').addEventListener('click',()=>{
  if(bridge) bridge.pickOutput();
  else {navigate('import');el('folder-display').textContent=translate('Se seleccionará desde la aplicación Windows.');}
});
function openFolder(){
  if(bridge&&resultPath) bridge.openResult();
  else {navigate('results');el('result-description').textContent=translate('La carpeta de resultados se abrirá desde MeetingSplit en Windows después de procesar una grabación.');}
}
el('open-result').addEventListener('click',()=>navigate('results'));
el('results-open-zip').addEventListener('click',()=>{
  if(bridge && resultPath) bridge.openOutputFile('RESULTADOS_COMPLETOS.zip');
});
el('results-open-folder').addEventListener('click',openFolder);
el('meeting-history').addEventListener('click',()=>{if(!working && bridge && typeof bridge.openMeetingHistory==='function')bridge.openMeetingHistory();});

function finished(){
  working=false;
  renderLiveTranscriptionDevice('');
  if(jobTimer!==null){clearInterval(jobTimer);jobTimer=null;}
  showWorking();updateJobElapsed();
  el('cancel-job').hidden=true;
  el('cancel-job').disabled=false;
}
function collectJobConfig(){
  const data={};
  for(const id of ['action','provider','plan','minutes','overlap','format','model','report'])data[id]=el(id).value;
  data.input_language=el('input-language').value;
  data.report_language=el('report-language').value;
  data.preserve_cpu_quality=el('preserve-cpu-quality').checked;
  data.local_summary=data.action!=='split' && el('local-summary').checked;
  data.zip_output=el('zip-output').checked;
  data.split_mode=el('split-mode').value;
  data.noise_reduction_db=el('noise-reduction-db').value;
  data.normalize_audio=el('normalize-audio').checked;
  data.silence_review=el('silence-review').checked;
  return data;
}
function startWorking(){
  working=true;jobStarted=Date.now();
  renderLiveTranscriptionDevice('');
  showWorking();updateJobElapsed();
  if(jobTimer!==null)clearInterval(jobTimer);
  jobTimer=setInterval(updateJobElapsed,1000);
  el('cancel-job').hidden=false;
  el('open-result').hidden=true;
  setStateLabel('PROCESANDO EN TU PC');
  setStatus('Preparando los archivos en el disco...',2);
}
function beginJob(resume=false,retryMinutes=false,reviewListening=false,editTranscript=false){
  navigate('process');
  if(working) return;
  if(!bridge){setStatus('Vista previa: instala o ejecuta MeetingSplit para procesar audio.',0);return;}
  if(!chosenFile && !resume && !retryMinutes && !reviewListening && !editTranscript){navigate('import');el('file-title').textContent=translate('Primero selecciona una grabación');return;}
  const data=collectJobConfig();
  data.resume_requested=resume;
  data.ollama_model='qwen3.5:9b';
  startWorking();
  if(editTranscript) bridge.editTranscript();
  else if(reviewListening) bridge.createReviewedListening();
  else if(retryMinutes) bridge.retryLocalMinutes();
  else bridge.startJob(JSON.stringify(data));
}
el('start-job').addEventListener('click',()=>beginJob(false));
el('resume-job').addEventListener('click',()=>beginJob(true));
el('start-batch').addEventListener('click',()=>{
  if(working||!bridge||typeof bridge.startBatch!=='function')return;
  const settings=collectJobConfig();
  delete settings.local_summary;
  bridge.startBatch(JSON.stringify(settings));
});
for(const id of ['batch-queues','results-batch-queues']){
  el(id).addEventListener('click',()=>{if(!working&&bridge&&typeof bridge.openBatchQueues==='function')bridge.openBatchQueues();});
}
el('action').addEventListener('change',()=>{el('local-summary').disabled=el('action').value==='split';});
el('retry-minutes').addEventListener('click',()=>beginJob(false,true));
el('edit-transcript').addEventListener('click',()=>{if(bridge && typeof bridge.editTranscript==='function')beginJob(false,false,false,true);});
el('speaker-analysis').addEventListener('click',()=>{if(!working&&bridge&&typeof bridge.openSpeakerAnalysis==='function')bridge.openSpeakerAnalysis();});
el('review-silences').addEventListener('click',()=>{if(bridge && typeof bridge.createReviewedListening==='function')beginJob(false,false,true);});
el('cancel-job').addEventListener('click',()=>{
  if(bridge&&working){bridge.cancelJob();el('cancel-job').disabled=true;setStatus('Solicitando cancelación segura; los resultados parciales se conservarán.',0);}
});
function renderResults(index){
  resultIndexJSON=index;
  const container=el('result-files');
  container.textContent='';
  el('edit-transcript').hidden=true;
  el('speaker-analysis').hidden=true;
  el('review-silences').hidden=true;el('listening-note').hidden=true;
  const allowed=new Set(['TRANSCRIPCION_COMPLETA.txt','TRANSCRIPCION_SUBTITULOS.srt',
    'RESUMEN_Y_MINUTA_LOCAL.md','MINUTA_NO_GENERADA.txt','MINUTA_EVIDENCIAS.json','RESULTADOS_COMPLETOS.zip','INSTRUCCIONES_CHATGPT_GEMINI.txt',
    'AUDIO_MEJORADO.wav','PLAN_REVISION_SILENCIOS.json','TRANSCRIPCION_SIN_MARCAS.txt','TRANSCRIPCION_MARCAS_TIEMPO.json']);
  let items=[];
  try { items=JSON.parse(index); }catch(_){ return; }
  if(!Array.isArray(items))return;
  el('results-open-zip').hidden=!items.some(item=>item?.name==='RESULTADOS_COMPLETOS.zip');
  const canReview=bridge && typeof bridge.createReviewedListening==='function' && items.some(item=>item?.name==='PLAN_REVISION_SILENCIOS.json');
  el('edit-transcript').hidden=!(bridge && typeof bridge.editTranscript==='function' && items.some(item=>item?.name==='TRANSCRIPCION_MARCAS_TIEMPO.json'));
  el('review-silences').hidden=!canReview;el('listening-note').hidden=!canReview;
  for(const item of items){
    if(!item || item.name==='RESULTADOS_COMPLETOS.zip' || !allowed.has(item.name) || typeof item.label!=='string')continue;
    const button=document.createElement('button');
    button.type='button';button.className='result-file';button.textContent=translate(item.label)+' ↗';
    button.addEventListener('click',()=>{if(bridge)bridge.openOutputFile(item.name);});
    container.appendChild(button);
  }
  container.hidden=container.children.length===0;
  if(bridge && typeof bridge.getSpeakerSidecarIndex==='function'){
    bridge.getSpeakerSidecarIndex(raw=>{
      let analyses=[];
      try{analyses=JSON.parse(raw);}catch(_){}
      el('speaker-analysis').hidden=!(Array.isArray(analyses)&&analyses.length>0);
    });
  }
}
function renderLiveTranscriptionDevice(device){
  liveTranscriptionDevice=device;
  const status={
    'NVIDIA GPU':'Dispositivo de transcripción: NVIDIA GPU',
    'CPU':'Dispositivo de transcripción: CPU'
  }[device];
  const label=el('job-device');
  label.hidden=!status;
  label.textContent=status?translate(status):'';
}
function renderTranscriptionDevice(device){
  transcriptionDevice=device;
  const message={
    'NVIDIA GPU':'Transcripción procesada con NVIDIA GPU.',
    'CPU':'Transcripción procesada con CPU.'
  }[device];
  const label=el('result-device');
  label.hidden=!message;
  label.textContent=message?translate(message):'';
}
function renderSummaryStatus(state){
  summaryStatus=state;
  const message={
    failed:'La minuta local no se generó. Los demás resultados están disponibles.',
    needs_review:'La minuta es un borrador. Revisa la cobertura de acuerdos y montos.',
    excluded:'Solo dividir no genera una minuta local.'
  }[state];
  const notice=el('result-minutes-status');
  notice.hidden=!message;
  notice.textContent=message?translate(message):'';
  if(message && resultPath){
    el('result-heading').textContent=translate('Archivos disponibles.');
    setStatus(message,100);
  }
  el('retry-minutes').hidden=!(bridge && typeof bridge.retryLocalMinutes==='function' &&
    (state==='failed'||state==='needs_review'));
}
function showResult(folder){
  finished();
  resultPath=folder;
  el('open-result').hidden=false;
  setStateLabel('PROCESAMIENTO COMPLETADO');
  setStatus('Resultados listos. Puedes abrir la carpeta local.',100);
  el('result-eyebrow').textContent=translate('PROCESAMIENTO COMPLETADO');
  el('result-heading').innerHTML=translate('Reunión lista.')+'<br><em>'+translate('Información organizada.')+'</em>';
  el('result-description').textContent=translate('El ZIP organizado reúne tus archivos por tipo. La carpeta de trabajo contiene los archivos que usa la app.');
  el('result-path').textContent=folder;
  el('result-path').hidden=false;
  el('results-open-folder').hidden=false;
  renderResults('[]');
  renderTranscriptionDevice('');
  if(bridge && typeof bridge.getTranscriptionDevice==='function') bridge.getTranscriptionDevice(renderTranscriptionDevice);
  renderSummaryStatus('');
  if(bridge && typeof bridge.getSummaryStatus==='function') bridge.getSummaryStatus(renderSummaryStatus);
  if(bridge && typeof bridge.getResultIndex==='function') bridge.getResultIndex(renderResults);
  navigate('results');
}
if(typeof QWebChannel!=='undefined' && typeof qt!=='undefined' && qt.webChannelTransport){
  new QWebChannel(qt.webChannelTransport,function(channel){
    bridge=channel.objects.desktop;
    bridge.fileSelected.connect(function(path){
      chosenFile=path;
      if(!path){
        el('file-title').textContent=translate('Seleccionar grabación');
        el('file-sub').textContent='MP3 · M4A · WAV · AAC · FLAC · OGG';
        return;
      }
      el('file-title').textContent=path.split(/[\\/]/).pop();
      el('file-sub').textContent=path;
      setStateLabel('GRABACIÓN LISTA');
      setStatus('Grabación cargada. Revisa las opciones e inicia el procesamiento.',0);
    });
    bridge.folderSelected.connect(path=>{el('folder-display').textContent=path;});
    bridge.progress.connect((msg,pct)=>{setStatus(msg,pct);});
    if(bridge.transcriptionDeviceChanged) bridge.transcriptionDeviceChanged.connect(renderLiveTranscriptionDevice);
    bridge.completed.connect((path)=>showResult(path));
    if(bridge.batchStarted)bridge.batchStarted.connect(()=>{
      navigate('process');startWorking();setStatus('Preparando cola de grabaciones',0);
    });
    if(bridge.batchFinished)bridge.batchFinished.connect((raw)=>{
      finished();navigate('process');
      let state;
      try{state=JSON.parse(raw);}catch(_){setStatus('Revisa las colas guardadas.',0);return;}
      setStateLabel(state.status==='complete'?'COLA COMPLETADA':'COLA REQUIERE REVISIÓN');
      setStatus('Grabaciones completadas: '+state.complete+'/'+state.total+'. Revisa las colas guardadas.',100);
    });
    bridge.failed.connect((msg)=>{
      finished();
      setStateLabel('REVISAR PROCESAMIENTO');
      setStatus('Error: '+msg,0);
      navigate('process');
    });
    bridge.cancelled.connect((msg)=>{
      finished();
      setStateLabel('CANCELADO');
      setStatus(msg,0);
      navigate('process');
    });
    if(el('encrypted-meeting-history')&&typeof bridge.getEncryptedStorageQAEnabled==='function'){
      bridge.getEncryptedStorageQAEnabled(enabled=>{el('encrypted-meeting-history').hidden=!enabled;});
    }
    bridge.getDefaultOutput(path=>{
      el('folder-display').textContent=path||translate('Pendiente: elegir carpeta local');
      if(!path)bridge.ensureOutput();
    });
    if(typeof bridge.getUILanguage==='function')bridge.getUILanguage(value=>applyUILocale(value||'en',false));
  });
}
recommendation();applyUILocale(savedUILocale(),false);navigate('home');
})();
