"""Sequential, persisted batch processing using independent ordinary MeetingSplit jobs."""
from __future__ import annotations
import json
from pathlib import Path
import re
import uuid
from .control import Cancellation,JobCancelled
from .storage_policy import require_legacy,require_legacy_location
from . import job
from .meeting_history import _linked
from .audio_options import recorded_copies,expected_names

MAX_RECORDINGS=100
BATCH=re.compile(r'MeetingSplitQueue-([0-9a-f]{32})')
OPTIONS=frozenset(('action','format','minutes','overlap','model','input_language','report','report_language',
    'zip_output','preserve_cpu_quality','provider','plan','split_mode','normalize_audio','noise_reduction_db',
    'silence_review','isolated_inference','storage_mode'))


def _base(path):
    from desktop.storage import validate_local_folder
    return require_legacy_location(validate_local_folder(Path(path)))


def _save(queue,state):
    job._write_json(queue/'queue.json',state)


def _source(path,task):
    p=Path(path).expanduser()
    if p.is_symlink():
        raise ValueError('Queued source cannot be a symbolic link')
    p=p.resolve(strict=True)
    if not p.is_file() or p.suffix.lower() not in job.ALLOWED or p.stat().st_size<=0:
        raise ValueError('Invalid queued recording')
    before=job._source_identity(p)
    digest=job._sha256(p,task)
    job._check_source(p,before)
    return p,digest,before[0]


def create_batch(base,recordings,settings,task=None):
    """Validate every recording before publishing a durable queue; no processing yet."""
    require_legacy(settings)
    task=task or Cancellation()
    base=_base(base)
    if not isinstance(recordings,list) or not 1<=len(recordings)<=MAX_RECORDINGS:
        raise ValueError('Select 1–100 recordings')
    if not isinstance(settings,dict) or set(settings)-OPTIONS:
        raise ValueError('Unsupported batch settings')
    ident=uuid.uuid4().hex
    entries=[]
    seen=set()
    for index,source in enumerate(recordings,1):
        task.check()
        path,digest,size=_source(source,task)
        if digest in seen:
            raise ValueError('Duplicate recording content in batch')
        seen.add(digest)
        config=dict(settings,file=str(path),output=str(base),local_summary=False)
        normalized=job._validate(config)
        signature=job._resume_signature(path,normalized,config,task)
        if (signature['source_sha256'],signature['source_bytes'])!=(digest,size):
            raise ValueError('Source changed while preparing queue')
        entries.append({'index':index,'source':str(path),'sha256':digest,'bytes':size,
            'folder':f'MeetingSplit-batch-{ident}-{index:03d}','signature':signature,'status':'queued'})
    queue=base/f'MeetingSplitQueue-{ident}'
    queue.mkdir(exist_ok=False)
    _save(queue,{'schema':1,'id':ident,'status':'queued','settings':settings,'entries':entries})
    return queue


def _load(queue,base):
    queue=Path(queue).expanduser()
    if _linked(queue) or not BATCH.fullmatch(queue.name) or queue.resolve().parent!=base:
        raise ValueError('Invalid batch directory')
    queue=queue.resolve(strict=True)
    path=queue/'queue.json'
    if _linked(path) or not path.is_file() or path.stat().st_size>2*1024**2:
        raise ValueError('Invalid batch ledger')
    state=json.loads(path.read_text(encoding='utf-8'))
    ident=BATCH.fullmatch(queue.name).group(1)
    if (not isinstance(state,dict) or state.get('schema')!=1 or state.get('id')!=ident
            or state.get('status') not in ('queued','running','complete','needs_review','cancelled')):
        raise ValueError('Invalid batch schema')
    settings=state.get('settings')
    if not isinstance(settings,dict) or set(settings)-OPTIONS:
        raise ValueError('Invalid persisted settings')
    require_legacy(settings)
    require_legacy_location(queue)
    entries=state.get('entries')
    if not isinstance(entries,list) or not 1<=len(entries)<=MAX_RECORDINGS:
        raise ValueError('Invalid batch entries')
    seen=set()
    for i,entry in enumerate(entries,1):
        if not isinstance(entry,dict) or entry.get('index')!=i or entry.get('folder')!=f'MeetingSplit-batch-{ident}-{i:03d}':
            raise ValueError('Invalid batch entry folder')
        digest=entry.get('sha256')
        if (not isinstance(digest,str) or not re.fullmatch(r'[0-9a-f]{64}',digest) or digest in seen or
            not isinstance(entry.get('source'),str) or not Path(entry['source']).is_absolute() or
            type(entry.get('bytes')) is not int or entry['bytes']<=0 or
            entry.get('status') not in ('queued','running','complete','failed','cancelled')):
            raise ValueError('Invalid batch entry')
        signature=entry.get('signature')
        if (not isinstance(signature,dict) or signature.get('schema')!=1 or signature.get('source_sha256')!=digest
                or signature.get('source_bytes')!=entry['bytes'] or not isinstance(signature.get('settings'),dict)
                or signature['settings'].get('local_summary') is not False):
            raise ValueError('Invalid queued job signature')
        seen.add(digest)
    return queue,state


def list_batches(base):
    """Return only validated local queue records; never trust a path from the UI."""
    base=_base(base)
    records=[]
    skipped=0
    for folder in base.iterdir():
        if not BATCH.fullmatch(folder.name):
            continue
        try:
            _,state=_load(folder,base)
            records.append({'name':folder.name,'status':state['status'],'total':len(state['entries']),
                'complete':sum(e['status']=='complete' and not e.get('error') for e in state['entries']),
                'mtime_ns':(folder/'queue.json').stat().st_mtime_ns})
        except (OSError,ValueError,TypeError,KeyError):
            skipped+=1
    records.sort(key=lambda item:(item['mtime_ns'],item['name']),reverse=True)
    return {'queues':records,'skipped':skipped}


def inspect_batch(base,name):
    if not isinstance(name,str) or not BATCH.fullmatch(name):
        raise ValueError('Invalid queue identifier')
    base=_base(base)
    queue,state=_load(base/name,base)
    return queue,state


def open_batch_result(base,name,index,task=None):
    """Recheck a completed result before returning its local folder."""
    task=task or Cancellation()
    base=_base(base)
    queue,state=inspect_batch(base,name)
    if type(index) is not int or not 1<=index<=len(state['entries']):
        raise ValueError('Invalid batch result index')
    entry=state['entries'][index-1]
    if entry['status']!='complete' or entry.get('error'):
        raise ValueError('Only verified completed entries may be opened')
    folder=base/entry['folder']
    with job._job_lock(queue):
        _,current=_load(queue,base)
        if current['entries'][index-1]!=entry:
            raise ValueError('Queue changed; reopen its results')
        manifest=_existing(folder,entry)
        if manifest.get('status')!='complete':
            raise ValueError('Result is not completed')
        _verify_complete(folder,manifest,task)
    return folder


def _existing(folder,entry):
    """Validate deterministic result folder and recorded identity; never adopt unrelated jobs."""
    if _linked(folder) or folder.resolve().parent!=folder.parent or not folder.is_dir():
        raise ValueError('Unsafe batch result folder')
    manifest=job._read_manifest(folder)
    signature=manifest.get('resume_signature',{})
    if not job._matches_resume_signature(signature,entry['signature']):
        raise ValueError('Existing result belongs to a different recording')
    return manifest


def _verify_complete(folder,manifest,task):
    settings=manifest['resume_signature']['settings']
    clips=manifest.get('clips')
    if not isinstance(clips,list) or not clips:
        raise ValueError('Completed job missing clip plan')
    numbers=[clip['number'] for clip in clips]
    if numbers!=list(range(1,len(clips)+1)):
        raise ValueError('Invalid completed clip plan')
    exports=job._recorded_exports(manifest)
    if settings['action'] in ('split','both'):
        expected={f"parte_{i:02d}.{settings['fmt']}" for i in numbers}
        if set(exports)!=expected:
            raise ValueError('Completed batch audio missing')
    for name,digest in exports.items():
        job._verify_checkpoint(folder/name,digest,task)
    copies=recorded_copies(manifest)
    if set(copies)!=expected_names(settings):
        raise ValueError('Completed optional audio missing')
    for name,digest in copies.items():
        job._verify_checkpoint(folder/name,digest,task)
    if settings['action'] in ('transcribe','both'):
        from .transcript_editor import load_editor_snapshot
        load_editor_snapshot(folder,task)
    if settings.get('zip_output') and (not (folder/'RESULTADOS_COMPLETOS.zip').is_file()
            or (folder/'RESULTADOS_COMPLETOS.zip').is_symlink()):
        raise ValueError('Completed batch archive missing')


def run_batch(queue,base,progress,cancel=None,*,on_transcription_device=lambda _:None):
    """Continue serially, preserve successes, retry failed/interrupted entries on explicit rerun."""
    task=cancel or Cancellation()
    base=_base(base)
    queue,state=_load(queue,base)
    with job._job_lock(queue):
        queue,state=_load(queue,base)
        entries=state['entries']
        state['status']='running'
        _save(queue,state)
        for i,entry in enumerate(entries):
            folder=base/entry['folder']
            try:
                task.check()
                manifest=None
                if folder.exists() or folder.is_symlink():
                    manifest=_existing(folder,entry)
                if manifest and manifest.get('status')=='complete':
                    # Recover a completion after a crash only from its exact job signature.
                    _verify_complete(folder,manifest,task)
                    entry['status']='complete'
                    entry.pop('error',None)
                    _save(queue,state)
                    continue
                if entry['status']=='complete':
                    raise ValueError('Previously completed job missing or changed; no automatic duplicate')
                path,digest,size=_source(entry['source'],task)
                if (digest,size)!=(entry['sha256'],entry['bytes']):
                    raise ValueError('Queued recording changed')
                entry['status']='running'
                entry.pop('error',None)
                _save(queue,state)
                config=dict(state['settings'],file=str(path),output=str(base),local_summary=False)
                current=job._resume_signature(path,job._validate(config),config,task)
                if current!=entry['signature']:
                    raise ValueError('Queued settings or source changed')
                kwargs={'expected_source_sha256':digest}
                if manifest is not None:
                    config['resume_folder']=str(folder)
                else:
                    kwargs['new_job_folder']=entry['folder']
                def notify(message,pct):
                    progress(f'[{i+1}/{len(entries)}] {message}',int((i+max(0,min(100,pct))/100)*100/len(entries)))
                result=job.run_job(config,notify,task,on_transcription_device=on_transcription_device,**kwargs)
                if result!=folder:
                    raise ValueError('Batch job used the wrong reserved folder')
                completed=_existing(folder,entry)
                if completed.get('status')!='complete':
                    raise ValueError('Batch job did not complete in its reserved folder')
                _verify_complete(folder,completed,task)
                entry['status']='complete'
                _save(queue,state)
            except JobCancelled:
                if entry['status']!='complete':
                    entry['status']='cancelled'
                state['status']='cancelled'
                _save(queue,state)
                raise
            except Exception as exc:
                # Preserve previously completed status to avoid recreating a missing
                # result on the next run; error remains visible in the ledger.
                if entry['status']!='complete':
                    entry['status']='failed'
                entry['error']=str(exc)[:800]
                _save(queue,state)
        state['status']='complete' if all(e['status']=='complete' and 'error' not in e for e in entries) else 'needs_review'
        _save(queue,state)
        progress('Batch finished; inspect queue results',100)
        return state
