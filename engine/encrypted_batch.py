"""Encrypted profile batch queue ledger; metadata only, no execution or plaintext files."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import re
import uuid
from datetime import datetime,timezone

from .control import Cancellation,JobCancelled
from .encrypted_media import MAX_SOURCE
from . import job
from .encrypted_profile import EncryptedProfile
from desktop.storage import validate_local_folder

INDEX="batch-index.json"
PREFIX="batch-"
MAX_QUEUES=10
MAX_RECORDINGS=100
QUEUE_ID=re.compile(r"[0-9a-f]{32}")
ERROR_CODES=frozenset({"source_changed","source_missing","input_rejected","worker_failed","storage_error","cancelled","needs_review"})
MODELS=frozenset({"tiny","small","medium","large-v3"})
LANGUAGES=frozenset({"auto","en","es"})


def _encode(value):
    raw=json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")
    if len(raw)>2*1024*1024:
        raise ValueError("Encrypted batch queue exceeds its bound")
    return raw


def _settings(value):
    fields={"model","language","preserve_quality","cpu_only","model_identity"}
    if not isinstance(value,dict) or set(value)-fields or not {"model","language","preserve_quality","cpu_only"}.issubset(value):
        raise ValueError("Invalid encrypted batch settings")
    if not isinstance(value["model"],str) or value["model"] not in MODELS or not isinstance(value["language"],str) or value["language"] not in LANGUAGES:
        raise ValueError("Unsupported encrypted batch model or language")
    if type(value["preserve_quality"])is not bool or type(value["cpu_only"])is not bool:
        raise ValueError("Invalid encrypted batch flags")
    digest=value.get("model_identity")
    if digest is not None and (not isinstance(digest,str) or not re.fullmatch(r"[0-9a-f]{64}",digest)):
        raise ValueError("Invalid encrypted batch model identity")
    return dict(value)


def _source(path,task):
    candidate=Path(path).expanduser()
    if candidate.is_symlink():
        raise ValueError("Queued source cannot be a symbolic link")
    source=candidate.resolve(strict=True)
    validate_local_folder(source.parent)
    if not source.is_file() or source.suffix.lower() not in job.ALLOWED:
        raise ValueError("Unsupported encrypted batch recording")
    before=job._source_identity(source)
    if not 0<before[0]<=MAX_SOURCE:
        raise ValueError("Encrypted batch source exceeds its bound")
    digest=job._sha256(source,task)
    job._check_source(source,before)
    return {"source_path":str(source),"source_sha256":digest,"source_bytes":before[0],
            "source_identity":list(before)}


def _index(objects):
    raw=objects.get(INDEX)
    if raw is None:
        return []
    data=json.loads(raw.decode("utf-8"))
    if not isinstance(data,list) or len(data)>MAX_QUEUES:
        raise ValueError("Invalid encrypted batch index")
    if any(not isinstance(item,str) or not QUEUE_ID.fullmatch(item) for item in data) or len(set(data))!=len(data):
        raise ValueError("Invalid or duplicate encrypted batch ID")
    return data


def _queue(objects,identity):
    if not isinstance(identity,str) or not QUEUE_ID.fullmatch(identity):
        raise ValueError("Invalid encrypted batch identifier")
    raw=objects.get(PREFIX+identity+".json")
    if raw is None:
        raise ValueError("Encrypted batch queue not found")
    data=json.loads(raw.decode("utf-8"))
    keys={"schema","id","created","status","settings","settings_sha256","entries"}
    if not isinstance(data,dict) or set(data)!=keys or type(data["schema"])is not int or data["schema"]!=1 or data["id"]!=identity:
        raise ValueError("Invalid encrypted batch queue schema")
    if not isinstance(data["created"],str) or len(data["created"])>80:
        raise ValueError("Invalid encrypted batch creation time")
    try:
        stamp=datetime.fromisoformat(data["created"])
        if stamp.tzinfo is None: raise ValueError()
    except ValueError:
        raise ValueError("Invalid encrypted batch creation time") from None
    settings=_settings(data["settings"])
    settings_hash=hashlib.sha256(_encode(settings)).hexdigest()
    if data["settings_sha256"]!=settings_hash:
        raise ValueError("Encrypted batch settings digest mismatch")
    entries=data["entries"]
    if not isinstance(entries,list) or not 1<=len(entries)<=MAX_RECORDINGS:
        raise ValueError("Invalid encrypted batch entries")
    seen=set()
    for index,entry in enumerate(entries,1):
        required={"index","source_path","source_sha256","source_bytes","source_identity","status","project_id","error_code"}
        if not isinstance(entry,dict) or set(entry)!=required or type(entry["index"])is not int or entry["index"]!=index:
            raise ValueError("Invalid encrypted batch entry")
        if not isinstance(entry["source_path"],str) or not Path(entry["source_path"]).is_absolute():
            raise ValueError("Invalid encrypted batch source path")
        digest=entry["source_sha256"]
        if not isinstance(digest,str) or not re.fullmatch(r"[0-9a-f]{64}",digest) or digest in seen:
            raise ValueError("Invalid or duplicate encrypted batch source digest")
        if type(entry["source_bytes"])is not int or not 0<entry["source_bytes"]<=MAX_SOURCE:
            raise ValueError("Invalid encrypted batch source size")
        identity_tuple=entry["source_identity"]
        if not isinstance(identity_tuple,list) or len(identity_tuple)!=5 or any(type(v)is not int for v in identity_tuple) or identity_tuple[0]!=entry["source_bytes"]:
            raise ValueError("Invalid encrypted batch source identity")
        if entry["status"] not in ("queued","running","complete","failed","cancelled"):
            raise ValueError("Invalid encrypted batch entry status")
        project=entry["project_id"]
        if not isinstance(project,str) or not QUEUE_ID.fullmatch(project):
            raise ValueError("Invalid reserved encrypted project reference")
        error=entry["error_code"]
        if error is not None and (not isinstance(error,str) or error not in ERROR_CODES):
            raise ValueError("Unsafe encrypted batch error code")
        if entry["status"]=="complete" and project is None:
            raise ValueError("Completed encrypted batch entry has no project ID")
        if entry["status"]!="failed" and error is not None:
            raise ValueError("Unexpected encrypted batch error")
        seen.add(digest)
    if data["status"] not in ("queued","running","complete","needs_review","cancelled"):
        raise ValueError("Invalid encrypted batch status")
    expected=_status(entries)
    if data["status"]!=expected:
        raise ValueError("Encrypted batch aggregate status mismatch")
    return data


def _status(entries):
    if all(e["status"]=="complete" for e in entries): return "complete"
    if all(e["status"]=="cancelled" for e in entries): return "cancelled"
    if any(e["status"]=="running" for e in entries): return "running"
    if any(e["status"] in ("failed","cancelled") for e in entries): return "needs_review"
    return "queued"


def create_queue(profile,recordings,settings,*,expected_generation,cancel=None):
    # Validate the transcription-only allowlist before touching the vault or source.
    # In particular, never accept legacy local_summary/provider/Ollama settings.
    clean_settings=_settings(settings)
    task=cancel or Cancellation()
    generation,objects=profile.snapshot_versioned()
    if generation!=expected_generation:
        raise ValueError("Stale encrypted profile generation")
    ids=_index(objects)
    if len(ids)>=MAX_QUEUES:
        raise ValueError("Encrypted batch queue limit reached")
    if not isinstance(recordings,list) or not 1<=len(recordings)<=MAX_RECORDINGS:
        raise ValueError("Select 1–100 encrypted batch recordings")
    settings_hash=hashlib.sha256(_encode(clean_settings)).hexdigest()
    entries=[]
    seen=set()
    for index,path in enumerate(recordings,1):
        task.check()
        record=_source(path,task)
        if record["source_sha256"] in seen:
            raise ValueError("Duplicate recording content in encrypted batch")
        seen.add(record["source_sha256"])
        entries.append({"index":index,**record,"status":"queued","project_id":uuid.uuid4().hex,"error_code":None})
    identity=uuid.uuid4().hex
    queue={"schema":1,"id":identity,"created":datetime.now(timezone.utc).isoformat(),
           "status":"queued","settings":clean_settings,"settings_sha256":settings_hash,"entries":entries}
    updated=dict(objects)
    updated[INDEX]=_encode(ids+[identity])
    updated[PREFIX+identity+".json"]=_encode(queue)
    _queue(updated,identity)
    new_generation=profile.commit(updated,expected_generation=generation)
    return {"queue_id":identity,"generation":new_generation,"entries":len(entries)}


def load_queue(profile,identity):
    _,objects=profile.snapshot_versioned()
    ids=_index(objects)
    if identity not in ids:
        raise ValueError("Encrypted batch queue not indexed")
    return _queue(objects,identity)


def list_queues(profile):
    _,objects=profile.snapshot_versioned()
    return [_summary(_queue(objects,identity)) for identity in _index(objects)]


def _summary(queue):
    entries=queue["entries"]
    return {"queue_id":queue["id"],"created":queue["created"],"status":queue["status"],
            "total":len(entries),"complete":sum(e["status"]=="complete" for e in entries),
            "failed":sum(e["status"]=="failed" for e in entries),
            "cancelled":sum(e["status"]=="cancelled" for e in entries),
            "queued":sum(e["status"]=="queued" for e in entries)}


def update_entry(profile,identity,index,status,*,expected_generation,project_id=None,error_code=None):
    if status not in ("running","complete","failed","cancelled","queued"):
        raise ValueError("Invalid encrypted batch status transition")
    if project_id is not None and (not isinstance(project_id,str) or not QUEUE_ID.fullmatch(project_id)):
        raise ValueError("Invalid encrypted meeting project ID")
    if error_code is not None and (not isinstance(error_code,str) or error_code not in ERROR_CODES):
        raise ValueError("Only safe error codes may be persisted")
    generation,objects=profile.snapshot_versioned()
    if generation!=expected_generation:
        raise ValueError("Stale encrypted profile generation")
    ids=_index(objects)
    if identity not in ids:
        raise ValueError("Encrypted batch queue not indexed")
    queue=_queue(objects,identity)
    if type(index)is not int or not 1<=index<=len(queue["entries"]):
        raise ValueError("Invalid encrypted batch entry index")
    entry=queue["entries"][index-1]
    allowed={"queued":{"running","failed","cancelled"},"running":{"complete","failed","cancelled"},
             "failed":{"queued"},"cancelled":{"queued"},"complete":set()}
    if status not in allowed[entry["status"]]:
        raise ValueError("Invalid encrypted batch entry state transition")
    if project_id is not None and project_id!=entry["project_id"]:
        raise ValueError("Encrypted project ID is reserved and immutable")
    if status=="complete":
        if entry["project_id"] is None:
            raise ValueError("Completion requires a reserved encrypted project ID")
        error_code=None
    elif status=="failed":
        if error_code is None: raise ValueError("Failed entry requires a safe error code")
    elif status=="queued":
        error_code=None
    elif status=="cancelled":
        error_code=None
    entry["status"]=status
    entry["error_code"]=error_code
    queue["status"]=_status(queue["entries"])
    updated=dict(objects)
    updated[PREFIX+identity+".json"]=_encode(queue)
    _queue(updated,identity)
    new_generation=profile.commit(updated,expected_generation=generation)
    return {"generation":new_generation,"queue":_summary(queue)}


def verify_source(entry,task=None):
    task=task or Cancellation()
    path=Path(entry["source_path"])
    if path.is_symlink() or not path.is_file():
        raise ValueError("Queued source is missing or unsafe")
    validate_local_folder(path.parent)
    before=job._source_identity(path)
    if list(before)!=entry["source_identity"]:
        raise ValueError("Queued source file identity changed")
    digest=job._sha256(path,task)
    job._check_source(path,before)
    if digest!=entry["source_sha256"] or before[0]!=entry["source_bytes"]:
        raise ValueError("Queued source content changed")
    return path


def _safe_error_code(exc):
    if isinstance(exc,FileNotFoundError):
        return "source_missing"
    if isinstance(exc,JobCancelled):
        return "cancelled"
    if isinstance(exc,OSError):
        return "storage_error"
    message=str(exc).lower()
    if "source" in message or "recording" in message:
        return "source_changed"
    if isinstance(exc,ValueError):
        return "input_rejected"
    return "worker_failed"


def _run_queue_locked(profile,identity,base,ffmpeg,model_cache,*,cancel=None,
                      progress=lambda *_:None,on_status=lambda _:None,
                      model_path=None,worker_factory=None):
    """Run one encrypted queue serially; queue state and project IDs survive restarts."""
    from .encrypted_transcription import create_internal,open_existing_internal,run_internal
    task=cancel or Cancellation()
    queue=load_queue(profile,identity)
    for position,entry in enumerate(queue["entries"],1):
        project_id=entry["project_id"]
        settings=queue["settings"]
        try:
            task.check()
        except JobCancelled:
            if entry["status"] in ("queued","running"):
                try:
                    update_entry(profile,identity,position,"cancelled",
                        expected_generation=profile.snapshot_versioned()[0])
                except Exception:
                    pass
            raise
        if entry["status"]=="complete":
            if not open_existing_internal(base,project_id,
                    source_sha256=entry["source_sha256"],source_bytes=entry["source_bytes"],
                    model=settings["model"],language=settings["language"],
                    preserve_quality=settings["preserve_quality"],cpu_only=settings["cpu_only"],
                    model_identity=settings.get("model_identity"),cancel=task):
                raise ValueError("Completed encrypted queue project is missing or incomplete")
            from .encrypted_meeting import EncryptedMeeting
            _,saved_manifest,saved_checkpoints=EncryptedMeeting.open_internal(base,project_id).read()
            if saved_manifest["status"]!="complete" or len(saved_checkpoints)!=saved_manifest["part_count"]:
                raise ValueError("Completed encrypted queue entry does not match its meeting ledger")
            continue
        try:
            # A running entry may already have authenticated media and checkpoints;
            # resume from that vault without requiring the original path to remain.
            existing=False
            if entry["status"] in ("running","failed","cancelled"):
                existing=open_existing_internal(base,project_id,
                    source_sha256=entry["source_sha256"],source_bytes=entry["source_bytes"],
                    model=settings["model"],language=settings["language"],
                    preserve_quality=settings["preserve_quality"],cpu_only=settings["cpu_only"],
                    model_identity=settings.get("model_identity"),cancel=task)
            if entry["status"]!="running":
                if not existing:
                    verify_source(entry,task)
                if entry["status"] in ("failed","cancelled"):
                    update_entry(profile,identity,position,"queued",
                        expected_generation=profile.snapshot_versioned()[0])
                update_entry(profile,identity,position,"running",
                    expected_generation=profile.snapshot_versioned()[0])
            if not existing:
                source=verify_source(entry,task)
                actual=create_internal(base,source,ffmpeg,model=settings["model"],
                    language=settings["language"],preserve_quality=settings["preserve_quality"],
                    cpu_only=settings["cpu_only"],model_identity=settings.get("model_identity"),
                    project_id=project_id,cancel=task)
                if actual!=project_id:
                    raise ValueError("Encrypted meeting ID differs from reserved queue project")
            progress(f"Encrypted batch {position}/{len(queue['entries'])}: transcribing")
            kwargs={"model":settings["model"],"language":settings["language"],
                "preserve_quality":settings["preserve_quality"],"cpu_only":settings["cpu_only"],
                "model_identity":settings.get("model_identity"),"cancel":task,"on_status":on_status}
            if model_path is not None:
                kwargs["model_path"]=model_path
            if worker_factory is not None:
                kwargs["worker_factory"]=worker_factory
            run_internal(base,project_id,model_cache,**kwargs)
            update_entry(profile,identity,position,"complete",
                expected_generation=profile.snapshot_versioned()[0],project_id=project_id)
            progress(f"Encrypted batch {position}/{len(queue['entries'])}: complete")
        except JobCancelled:
            try:
                update_entry(profile,identity,position,"cancelled",
                    expected_generation=profile.snapshot_versioned()[0])
            except Exception:
                pass
            raise
        except Exception as exc:
            code=_safe_error_code(exc)
            try:
                update_entry(profile,identity,position,"failed",
                    expected_generation=profile.snapshot_versioned()[0],error_code=code)
            except Exception:
                raise
            progress(f"Encrypted batch {position}/{len(queue['entries'])}: {code}")
    return list_queues(profile)


def run_queue(profile,identity,base,ffmpeg,model_cache,*,cancel=None,
              progress=lambda *_:None,on_status=lambda _:None,
              model_path=None,worker_factory=None):
    """Allow only one active encrypted queue/model worker per profile."""
    with job._job_lock(Path(profile._vault.root)):
        return _run_queue_locked(profile,identity,base,ffmpeg,model_cache,
            cancel=cancel,progress=progress,on_status=on_status,
            model_path=model_path,worker_factory=worker_factory)
