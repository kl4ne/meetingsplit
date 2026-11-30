"""Private framed-stdio Whisper worker for encrypted in-memory windows.

No request/response files, no audio paths, and no transcript diagnostics on disk.
"""
from __future__ import annotations
import ctypes
import hashlib
import json
import math
import os
from pathlib import Path
import queue
import struct
import subprocess
import sys
import threading
import time

from .control import JobCancelled
from .planning import Clip

MAGIC=b"MSP1"
HEADER=struct.Struct(">4sBQI")
LENGTH=struct.Struct(">I")
REQUEST,RESPONSE,ERROR=1,2,3
MAX_FRAME=4*1024*1024
MAX_WINDOW_SAMPLES=60*16000
RATE=16000
SENTINEL=Path("__meetingsplit_authenticated_memory_only__")


class EncryptedWorkerError(RuntimeError):
    pass


def _read_exact(stream,count):
    result=bytearray()
    while len(result)<count:
        chunk=stream.read(count-len(result))
        if not chunk:
            raise EncryptedWorkerError("Encrypted worker pipe closed")
        result.extend(chunk)
    return bytes(result)


def _read_frame(stream):
    magic,kind,ident,size=HEADER.unpack(_read_exact(stream,HEADER.size))
    if magic!=MAGIC or kind not in (REQUEST,RESPONSE,ERROR) or ident<=0 or size>MAX_FRAME:
        raise EncryptedWorkerError("Invalid encrypted worker frame")
    return kind,ident,_read_exact(stream,size)


def _write_all(stream,data):
    view=memoryview(data)
    while view:
        count=stream.write(view)
        if not isinstance(count,int) or not 0<count<=len(view):
            raise EncryptedWorkerError("Encrypted worker pipe write failed")
        view=view[count:]


def _write_frame(stream,kind,ident,payload):
    if kind not in (REQUEST,RESPONSE,ERROR) or not 0<ident<2**64 or not isinstance(payload,bytes) or len(payload)>MAX_FRAME:
        raise EncryptedWorkerError("Invalid encrypted worker response")
    _write_all(stream,HEADER.pack(MAGIC,kind,ident,len(payload)))
    _write_all(stream,payload)
    stream.flush()


def _stdio():
    source=getattr(sys,"stdin",None)
    sink=getattr(sys,"stdout",None)
    if source is not None and sink is not None:
        return source.buffer,sink.buffer
    if os.name!="nt":
        raise EncryptedWorkerError("Private worker standard pipes unavailable")
    import msvcrt
    from ctypes import wintypes
    kernel=ctypes.WinDLL("kernel32",use_last_error=True)
    kernel.GetStdHandle.argtypes=[wintypes.DWORD]
    kernel.GetStdHandle.restype=wintypes.HANDLE
    input_handle=kernel.GetStdHandle(0xfffffff6)
    output_handle=kernel.GetStdHandle(0xfffffff5)
    if not input_handle or not output_handle:
        raise EncryptedWorkerError("Private worker handles unavailable")
    in_fd=msvcrt.open_osfhandle(int(input_handle),os.O_RDONLY|os.O_BINARY)
    out_fd=msvcrt.open_osfhandle(int(output_handle),os.O_WRONLY|os.O_BINARY)
    return os.fdopen(in_fd,"rb",buffering=0),os.fdopen(out_fd,"wb",buffering=0)


def _watch_owner(owner_pid):
    if os.name=="nt":
        from ctypes import wintypes
        kernel=ctypes.WinDLL("kernel32",use_last_error=True)
        kernel.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD]
        kernel.OpenProcess.restype=wintypes.HANDLE
        kernel.WaitForSingleObject.argtypes=[wintypes.HANDLE,wintypes.DWORD]
        kernel.WaitForSingleObject.restype=wintypes.DWORD
        kernel.CloseHandle.argtypes=[wintypes.HANDLE]
        handle=kernel.OpenProcess(0x00100000,False,owner_pid)
        if not handle:
            os._exit(3)
        try:
            status=kernel.WaitForSingleObject(handle,0xffffffff)
            os._exit(0 if status==0 else 3)
        finally:
            kernel.CloseHandle(handle)
    while os.getppid()==owner_pid:
        time.sleep(.05)
    os._exit(0)


class _ArrayInput:
    def __init__(self,model,waveform):
        self.model=getattr(model,"model",None)
        self._model=model
        self._waveform=waveform
    def transcribe(self,path,**options):
        if Path(path)!=SENTINEL:
            raise ValueError("Unexpected encrypted audio path")
        return self._model.transcribe(self._waveform,**options)


def _transcribe(model,payload):
    if len(payload)<LENGTH.size:
        raise ValueError("Invalid window request")
    size,=LENGTH.unpack_from(payload)
    if not 0<size<=4096 or LENGTH.size+size>=len(payload):
        raise ValueError("Invalid window metadata length")
    meta=json.loads(payload[LENGTH.size:LENGTH.size+size])
    if not isinstance(meta,dict) or set(meta)!={"clip","language","preserve_quality"}:
        raise ValueError("Invalid window request fields")
    clip_data=meta["clip"]
    fields=("number","core_start_sample","core_end_sample","export_start_sample","export_end_sample")
    if not isinstance(clip_data,dict) or set(clip_data)!=set(fields):
        raise ValueError("Invalid window coordinates")
    number,core_start,core_end,export_start,export_end=(clip_data[k] for k in fields)
    if (any(type(x)is not int for x in (number,core_start,core_end,export_start,export_end))
            or not 1<=number<=256 or not 0<=export_start<=core_start<core_end<=export_end
            or export_end-export_start>MAX_WINDOW_SAMPLES):
        raise ValueError("Window outside worker bounds")
    language=meta["language"]
    preserve=meta["preserve_quality"]
    if language not in ("auto","en","es") or type(preserve)is not bool:
        raise ValueError("Invalid transcription options")
    pcm=payload[LENGTH.size+size:]
    if len(pcm)!=(export_end-export_start)*2:
        raise ValueError("PCM length mismatch")
    import numpy as np
    waveform=np.frombuffer(pcm,dtype="<i2").astype(np.float32)/32768.0
    clip=Clip(number,core_start/RATE,core_end/RATE,export_start/RATE,export_end/RATE)
    from .transcription import transcribe_clip
    rows=transcribe_clip(_ArrayInput(model,waveform),clip,SENTINEL,
                         language=language,preserve_quality=preserve)
    return {"rows":rows,"pcm_sha256":hashlib.sha256(pcm).hexdigest()}


def child(owner_pid):
    threading.Thread(target=_watch_owner,args=(int(owner_pid),),daemon=True).start()
    source,sink=_stdio()
    model=None
    expected=1
    while True:
        kind,ident,payload=_read_frame(source)
        if kind!=REQUEST or ident!=expected or not payload:
            return 4
        expected+=1
        operation,data=payload[:1],payload[1:]
        try:
            if operation==b"L" and model is None:
                settings=json.loads(data)
                if not isinstance(settings,dict) or set(settings)!={"model","cache","model_path","preserve_quality","cpu_only"}:
                    raise ValueError("Invalid model request")
                name=settings["model"]
                if not isinstance(name,str) or name not in ("tiny","small","medium","large-v3"):
                    raise ValueError("Invalid model name")
                cache=Path(settings["cache"])
                model_path=settings["model_path"]
                if model_path is not None:
                    if settings["cpu_only"] is not True or not isinstance(model_path,str):
                        raise ValueError("Pinned model path is CPU-QA only")
                    from faster_whisper import WhisperModel
                    path=Path(model_path).resolve(strict=True)
                    if not path.is_dir() or not (path/"model.bin").is_file():
                        raise ValueError("Pinned model directory unavailable")
                    model=WhisperModel(str(path),device="cpu",compute_type="int8",cpu_threads=2,num_workers=1)
                    device="CPU"
                elif settings["cpu_only"] is True:
                    from .transcription import load_cpu_whisper
                    model=load_cpu_whisper(name,model_cache=cache)
                    device="CPU"
                elif settings["cpu_only"] is False:
                    from .transcription import load_whisper
                    model,device=load_whisper(name,model_cache=cache,
                        preserve_quality=settings["preserve_quality"],probe_runtime=True)
                else:
                    raise ValueError("Invalid CPU-only setting")
                response=json.dumps({"device":device}).encode("utf-8")
            elif operation==b"T" and model is not None:
                response=json.dumps(_transcribe(model,data),ensure_ascii=False,allow_nan=False).encode("utf-8")
            elif operation==b"Q":
                _write_frame(sink,RESPONSE,ident,b"bye")
                return 0
            else:
                raise ValueError("Unsupported encrypted worker operation")
            _write_frame(sink,RESPONSE,ident,response)
        except Exception:
            try:
                _write_frame(sink,ERROR,ident,b"Encrypted transcription worker rejected the request")
            except Exception:
                pass
            return 5


class EncryptedInferenceWorker:
    def __init__(self,model_cache,cancel=None,*,executable=None):
        self.cancel=cancel
        self.process=None
        self._stdin=None
        self._stdout=None
        self._next=1
        self._closed=False
        self._lock=threading.Lock()
        if executable is None:
            command=[sys.executable]
            if not getattr(sys,"frozen",False):
                command.append(str(Path(__file__).resolve().parents[1]/"run.py"))
        else:
            worker_executable=Path(executable).expanduser().resolve(strict=True)
            if not worker_executable.is_file():
                raise ValueError("Encrypted worker executable must be a regular file")
            command=[str(worker_executable)]
        command.extend(["--encrypted-inference-worker",str(os.getpid())])
        try:
            self.process=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,bufsize=0,shell=False,close_fds=True,
                creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            self._stdin,self._stdout=self.process.stdin,self.process.stdout
        except BaseException:
            self.close()
            raise

    def _cancelled(self):
        return self.cancel is not None and self.cancel.event.is_set()

    def _stop(self,reader=None):
        self._closed=True
        if self.process is not None and self.process.poll() is None:
            self.process.kill()
        if self.process is not None:
            self.process.wait(timeout=5)
        for stream in (self._stdin,self._stdout):
            if stream is not None:
                try: stream.close()
                except OSError: pass
        if reader is not None:
            reader.join(timeout=5)
            if reader.is_alive():
                raise EncryptedWorkerError("Encrypted worker reader did not stop")

    def exchange(self,operation,payload=b"",*,timeout=120):
        if not isinstance(operation,bytes) or len(operation)!=1 or not isinstance(payload,bytes) or len(payload)+1>MAX_FRAME or not math.isfinite(timeout) or not 0<timeout<=3600:
            raise ValueError("Invalid encrypted worker exchange")
        if not self._lock.acquire(blocking=False):
            raise EncryptedWorkerError("Concurrent encrypted worker requests rejected")
        try:
            if self._closed or self.process is None or self.process.poll() is not None:
                raise EncryptedWorkerError("Encrypted worker unavailable")
            if self._cancelled():
                self._stop()
                raise JobCancelled("Encrypted transcription cancelled")
            ident=self._next
            self._next+=1
            result=queue.Queue(maxsize=1)
            def read_response():
                try: result.put((True,_read_frame(self._stdout)))
                except Exception: result.put((False,None))
            reader=threading.Thread(target=read_response,daemon=True)
            try:
                _write_frame(self._stdin,REQUEST,ident,operation+payload)
                reader.start()
                deadline=time.monotonic()+timeout
                while True:
                    if self._cancelled():
                        self._stop(reader)
                        raise JobCancelled("Encrypted transcription cancelled")
                    remaining=deadline-time.monotonic()
                    if remaining<=0:
                        self._stop(reader)
                        raise EncryptedWorkerError("Encrypted worker timed out")
                    try: ok,frame=result.get(timeout=min(.05,remaining))
                    except queue.Empty:
                        if self.process.poll() is not None:
                            self._stop(reader)
                            raise EncryptedWorkerError("Encrypted worker exited")
                        continue
                    reader.join(timeout=1)
                    if reader.is_alive() or not ok:
                        self._stop(reader)
                        raise EncryptedWorkerError("Encrypted worker pipe failed")
                    kind,received,response=frame
                    if received!=ident or kind not in (RESPONSE,ERROR):
                        self._stop()
                        raise EncryptedWorkerError("Encrypted worker response mismatch")
                    if kind==ERROR:
                        self._stop()
                        raise EncryptedWorkerError("Encrypted transcription worker rejected request")
                    return response
            except BaseException:
                if not self._closed:
                    self._stop(reader if reader.is_alive() else None)
                raise
        finally:
            self._lock.release()

    def load(self,model,cache,*,preserve_quality=False,cpu_only=False,model_path=None):
        payload=json.dumps({"model":model,"cache":str(Path(cache).resolve()),
            "model_path":str(Path(model_path).resolve()) if model_path is not None else None,
            "preserve_quality":bool(preserve_quality),"cpu_only":bool(cpu_only)},
            separators=(",",":")).encode("utf-8")
        result=json.loads(self.exchange(b"L",payload,timeout=3600))
        return result["device"]

    def transcribe(self,payload,*,timeout=3600):
        return json.loads(self.exchange(b"T",payload,timeout=timeout))

    def close(self):
        if self._closed:
            return
        try:
            if self.process is not None and self.process.poll() is None:
                try: self.exchange(b"Q",timeout=5)
                except Exception: self._stop()
                else:
                    try: self.process.wait(timeout=5)
                    except subprocess.TimeoutExpired: self._stop()
        finally:
            if self.process is not None and self.process.poll() is not None:
                for stream in (self._stdin,self._stdout):
                    if stream is not None:
                        try: stream.close()
                        except OSError: pass
            self._closed=True

    def __enter__(self): return self
    def __exit__(self,*_): self.close()
