"""Internal encrypted transcription orchestration; deliberately not dispatched to UI jobs.

Only authenticated PCM windows cross private stdio IPC. Every accepted window
is committed with its request/PCM receipts to the encrypted meeting generation.
Current 40 s core / 10 s overlap windows are an integration QA profile, not the
production 5–20 minute planning policy.
"""
from __future__ import annotations
import hashlib
import json
import math
from pathlib import Path
import struct
import uuid

from .audio import bundled_exe
import subprocess
from .control import JobCancelled
from .encrypted_meeting import EncryptedMeeting
from .encrypted_media import import_internal,open_internal
from .encrypted_media_decode import SAMPLE_RATE
from .encrypted_inference import EncryptedInferenceWorker
from .planning import Clip

CORE_SECONDS=40
OVERLAP_SECONDS=10
MAX_WINDOWS=256
MAX_WINDOW_SECONDS=60
MAX_WINDOW_BYTES=MAX_WINDOW_SECONDS*SAMPLE_RATE*2
_META=struct.Struct(">I")


class SimulatedInterruption(RuntimeError):
    pass


def probe(path):
    """Protected admission probe: no disk-backed stdout/stderr or raw errors."""
    args=[bundled_exe("ffprobe"),"-v","error","-select_streams","a:0",
          "-show_entries","stream=index,duration,start_time:format=duration,start_time",
          "-of","json",str(path)]
    flags={"creationflags":getattr(subprocess,"CREATE_NO_WINDOW",0)}
    try:
        result=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
            timeout=75,check=True,**flags)
        if len(result.stdout)>65536:
            raise ValueError("Protected audio probe output exceeded bound")
        data=json.loads(result.stdout)
        streams=data.get("streams",[])
        if not streams:
            raise ValueError("No audio stream")
        duration=streams[0].get("duration")
        if duration in (None,"N/A"):
            duration=data.get("format",{}).get("duration","0")
        seconds=float(duration)
        if not math.isfinite(seconds) or not 0<seconds<=86400:
            raise ValueError("Invalid duration")
        return seconds
    except (OSError,subprocess.SubprocessError,ValueError,TypeError,AttributeError,IndexError):
        raise ValueError("Protected audio probe failed") from None


def _settings(model,language,preserve,cpu_only,model_identity=None):
    if model not in ("tiny","small","medium","large-v3") or language not in ("auto","en","es"):
        raise ValueError("Invalid encrypted transcription settings")
    if type(preserve)is not bool or type(cpu_only)is not bool:
        raise ValueError("Invalid encrypted transcription flags")
    if model_identity is not None and (not isinstance(model_identity,str) or len(model_identity)!=64 or any(ch not in "0123456789abcdef" for ch in model_identity)):
        raise ValueError("Invalid pinned model identity")
    return {"model":model,"model_identity":model_identity,"language":language,"preserve_quality":preserve,
            "cpu_only":cpu_only,"core_seconds":CORE_SECONDS,"overlap_seconds":OVERLAP_SECONDS}


def _settings_hash(settings):
    return hashlib.sha256(json.dumps(settings,sort_keys=True,separators=(",",":")).encode("utf-8")).hexdigest()


def _file_digest(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()


def _windows(samples):
    if type(samples)is not int or samples<=0:
        raise ValueError("Invalid authenticated sample count")
    step=CORE_SECONDS*SAMPLE_RATE
    overlap=OVERLAP_SECONDS*SAMPLE_RATE
    result=[]
    start=0
    while start<samples:
        end=min(samples,start+step)
        export_start=max(0,start-overlap)
        export_end=min(samples,end+overlap)
        if export_end-export_start>MAX_WINDOW_SECONDS*SAMPLE_RATE:
            raise ValueError("Encrypted inference window exceeds bound")
        number=len(result)+1
        result.append(Clip(number,start/SAMPLE_RATE,end/SAMPLE_RATE,
                           export_start/SAMPLE_RATE,export_end/SAMPLE_RATE))
        start=end
    if len(result)>MAX_WINDOWS:
        raise ValueError("Meeting exceeds encrypted checkpoint window limit")
    return result


def _request(reader,clip,language,preserve):
    start=round(clip.export_start*SAMPLE_RATE)
    end=round(clip.export_end*SAMPLE_RATE)
    pcm=reader.read_samples(start,end)
    if len(pcm)>MAX_WINDOW_BYTES or len(pcm)!=(end-start)*2:
        raise ValueError("Authenticated PCM window length mismatch")
    meta={"clip":{"number":clip.number,
        "core_start_sample":round(clip.core_start*SAMPLE_RATE),
        "core_end_sample":round(clip.core_end*SAMPLE_RATE),
        "export_start_sample":start,"export_end_sample":end},
        "language":language,"preserve_quality":preserve}
    raw=json.dumps(meta,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")
    if len(raw)>4096:
        raise ValueError("Encrypted inference metadata exceeds bound")
    return _META.pack(len(raw))+raw+pcm,pcm


def _validate_response(response,clip,pcm):
    if not isinstance(response,dict) or set(response)!={"rows","pcm_sha256"} or response["pcm_sha256"]!=hashlib.sha256(pcm).hexdigest():
        raise ValueError("Encrypted inference PCM receipt mismatch")
    rows=response["rows"]
    if not isinstance(rows,list) or len(rows)>10000:
        raise ValueError("Invalid encrypted inference rows")
    for row in rows:
        if not isinstance(row,dict) or set(row)!={"start","end","text","part"}:
            raise ValueError("Invalid encrypted inference row")
        if type(row["part"])is not int or row["part"]!=clip.number or not isinstance(row["text"],str) or not row["text"].strip():
            raise ValueError("Invalid encrypted inference row identity")
        if type(row["start"])not in (int,float) or type(row["end"])not in (int,float):
            raise ValueError("Invalid encrypted inference timestamps")
        if not math.isfinite(row["start"]) or not math.isfinite(row["end"]) or not clip.export_start-1e-6<=row["start"]<row["end"]<=clip.export_end+1e-6:
            raise ValueError("Encrypted inference timestamp outside window")
    return rows


def create_internal(base,source,ffmpeg,*,model="tiny",language="en",preserve_quality=False,cpu_only=False,model_identity=None,project_id=None,cancel=None):
    """Create an opaque project and admit the original recording read-only as ciphertext."""
    from .encrypted_media import MAX_SOURCE,_regular
    source=Path(source).resolve(strict=True)
    before=_regular(source)
    if not 0<before.st_size<=MAX_SOURCE:
        raise ValueError("Original recording exceeds encrypted admission bound")
    settings=_settings(model,language,preserve_quality,cpu_only,model_identity)
    digest=_file_digest(source)
    after=_regular(source)
    if (before.st_size,before.st_mtime_ns,before.st_ino,before.st_dev)!=(after.st_size,after.st_mtime_ns,after.st_ino,after.st_dev):
        raise ValueError("Original recording changed during hashing")
    duration=probe(source)
    after_probe=_regular(source)
    if (before.st_size,before.st_mtime_ns,before.st_ino,before.st_dev)!=(after_probe.st_size,after_probe.st_mtime_ns,after_probe.st_ino,after_probe.st_dev):
        raise ValueError("Original recording changed during media probe")
    count=len(_windows(round(duration*SAMPLE_RATE)))
    identity=project_id or uuid.uuid4().hex
    meeting=EncryptedMeeting.create_or_open_internal(base,project_id=identity,
        source_name=source.name,source_sha256=digest,source_bytes=before.st_size,
        settings_sha256=_settings_hash(settings),duration_seconds=duration,part_count=count)
    from .encrypted_objects import NAMESPACE,_root
    media=_root(base)/(NAMESPACE+meeting.identity)/"media"
    generation,manifest,_=meeting.read()
    if not media.exists() and not media.is_symlink():
        if manifest["status"] in ("failed","cancelled"):
            generation=meeting.set_status("started",expected_generation=generation)
        elif manifest["status"]!="started":
            raise ValueError("Encrypted project is complete but its media object is missing")
        try:
            import_internal(base,meeting.identity,source,ffmpeg,cancelled=cancel.check if cancel else None)
        except BaseException:
            try:
                current,meta,_=meeting.read()
                if meta["status"]=="started":
                    meeting.set_status("failed",expected_generation=current)
            except Exception:
                pass
            raise
    else:
        open_internal(base,meeting.identity,cancelled=cancel.check if cancel else None)
    return meeting.identity


def open_existing_internal(base,project_id,*,source_sha256,source_bytes,model="tiny",
                            language="en",preserve_quality=False,cpu_only=False,
                            model_identity=None,cancel=None):
    """Open a preallocated queue project without needing the original source path."""
    from .encrypted_objects import EncryptedObjects,NAMESPACE
    settings=_settings(model,language,preserve_quality,cpu_only,model_identity)
    try:
        store=EncryptedObjects.open_internal(base,project_id)
    except FileNotFoundError:
        return False
    generation,objects=store.snapshot_versioned()
    if not objects:
        return False
    meeting=EncryptedMeeting(store)
    _,manifest,_=meeting.read()
    if manifest["source_sha256"]!=source_sha256 or manifest["source_bytes"]!=source_bytes or manifest["settings_sha256"]!=_settings_hash(settings):
        raise ValueError("Reserved encrypted queue project identity mismatch")
    media=Path(base)/(NAMESPACE+project_id)/"media"
    if not media.exists() and not media.is_symlink():
        return False
    open_internal(base,project_id,cancelled=cancel.check if cancel else None)
    return True


def run_internal(base,identity,model_cache,*,model="tiny",language="en",
                 preserve_quality=False,cpu_only=False,model_identity=None,model_path=None,
                 cancel=None,on_status=lambda _:None,interrupt_after=None,
                 worker_factory=EncryptedInferenceWorker):
    """Resume verified windows and persist each result only in the encrypted ledger."""
    settings=_settings(model,language,preserve_quality,cpu_only,model_identity)
    settings_sha=_settings_hash(settings)
    meeting=EncryptedMeeting.open_internal(base,identity)
    generation,manifest,completed=meeting.read()
    if manifest["settings_sha256"]!=settings_sha:
        raise ValueError("Encrypted transcription settings changed")
    reader=open_internal(base,identity,cancelled=cancel.check if cancel else None)
    windows=_windows(reader.samples)
    if len(windows)!=manifest["part_count"]:
        raise ValueError("Encrypted window plan changed")
    request_hashes=[]
    pcm_hashes=[]
    for clip in windows[:len(completed)]:
        payload,pcm=_request(reader,clip,language,preserve_quality)
        request_hashes.append(hashlib.sha256(payload).hexdigest())
        pcm_hashes.append(hashlib.sha256(pcm).hexdigest())
    generation,verified=meeting.resume_prefix(source_sha256=manifest["source_sha256"],
        settings_sha256=settings_sha,request_sha256s=request_hashes,pcm_sha256s=pcm_hashes)
    if verified!=completed:
        raise ValueError("Encrypted checkpoint prefix changed")
    if manifest["status"]=="complete":
        if len(completed)!=len(windows):
            raise ValueError("Completed meeting has incomplete checkpoints")
        return [row for entry in completed for row in entry["rows"]]
    if manifest["status"] in ("failed","cancelled"):
        generation=meeting.set_status("started",expected_generation=generation)
    elif manifest["status"]!="started":
        raise ValueError("Encrypted meeting cannot resume")
    worker=None
    try:
        if len(completed)<len(windows):
            worker=worker_factory(model_cache,cancel)
            device=worker.load(model,model_cache,preserve_quality=preserve_quality,cpu_only=cpu_only,model_path=model_path)
            on_status(f"Encrypted inference worker ready: {device}")
            for index in range(len(completed),len(windows)):
                if cancel: cancel.check()
                clip=windows[index]
                payload,pcm=_request(reader,clip,language,preserve_quality)
                response=worker.transcribe(payload)
                rows=_validate_response(response,clip,pcm)
                entry={"part":index+1,"request_sha256":hashlib.sha256(payload).hexdigest(),
                       "pcm_sha256":hashlib.sha256(pcm).hexdigest(),"rows":rows}
                generation=meeting.append(entry,expected_generation=generation)
                completed.append(entry)
                on_status(f"Encrypted window {index+1}/{len(windows)} committed")
                if interrupt_after is not None and len(completed)==interrupt_after:
                    raise SimulatedInterruption("Synthetic interruption after encrypted checkpoint")
        generation=meeting.set_status("complete",expected_generation=generation)
        return [row for entry in completed for row in entry["rows"]]
    except SimulatedInterruption:
        raise
    except JobCancelled:
        try: meeting.set_status("cancelled",expected_generation=meeting.read()[0])
        except Exception: pass
        raise
    except BaseException:
        try:
            current,meta,_=meeting.read()
            if meta["status"]=="started":
                meeting.set_status("failed",expected_generation=current)
        except Exception:
            pass
        raise
    finally:
        if worker is not None:
            try: worker.close()
            except Exception: pass
