"""Explicit, synthetic-only frozen protected NVIDIA acceptance.

Requires an isolated prepared QA root; never runs on normal startup or uses
user recordings. No Ollama, component installation, or public activation.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import wave

from desktop.storage import validate_local_folder
from desktop.version import VERSION

GPU = "Encrypted inference worker ready: NVIDIA GPU"
CPU = "Encrypted inference worker ready: CPU"
FIRST = "Encrypted window 1/2 committed"
SECOND = "Encrypted window 2/2 committed"
ROOT_PATTERN = re.compile(r"MeetingSplit-Protected-QA-[A-Za-z0-9-]+")
REPORT = "protected-gpu-qa.json"


def _root(path):
    if not getattr(sys,"frozen",False):
        raise ValueError("Frozen executable required")
    root = validate_local_folder(Path(path))
    if not ROOT_PATTERN.fullmatch(root.name):
        raise ValueError("Dedicated protected QA root required")
    for child in root.iterdir():
        if child.name not in ("Modelos","Componentes") or child.is_symlink() or not child.is_dir():
            raise ValueError("QA root must contain only prepared model and component directories")
    if not all((root/name).is_dir() for name in ("Modelos","Componentes")):
        raise ValueError("Prepared offline model and GPU components required")
    return root


def _digest(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""):
            digest.update(chunk)
    return digest.hexdigest()


def _synthetic():
    # Fixed public test phrase, no user-supplied script or recording.
    script = """
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$m = New-Object System.IO.MemoryStream
try {
  $v = $s.GetInstalledVoices() | Where-Object { $_.Enabled -and $_.VoiceInfo.Culture.Name.StartsWith('en') } | Select-Object -First 1
  if ($null -eq $v) { throw 'English test voice unavailable' }
  $s.SelectVoice($v.VoiceInfo.Name)
  $s.SetOutputToWaveStream($m)
  $s.Speak('This is a meeting test. The meeting starts at ten. Please review the audio pipeline.')
  $s.SetOutputToNull()
  $b = $m.ToArray()
  [Console]::OpenStandardOutput().Write($b,0,$b.Length)
} finally { $s.Dispose(); $m.Dispose() }
"""
    encoded=base64.b64encode(script.encode("utf-16le")).decode("ascii")
    result=subprocess.run(["powershell.exe","-NoLogo","-NoProfile","-NonInteractive",
        "-EncodedCommand",encoded],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
        timeout=45,check=True,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    with wave.open(io.BytesIO(result.stdout),"rb") as inp:
        channels,width,rate=inp.getnchannels(),inp.getsampwidth(),inp.getframerate()
        speech=inp.readframes(inp.getnframes())
    if channels not in (1,2) or width!=2 or not 2*rate*channels*width<=len(speech)<=12*rate*channels*width:
        raise ValueError("Unexpected synthetic speech format")
    pcm=bytearray(65*rate*channels*width)
    for second in (3,32,50):
        start=second*rate*channels*width
        pcm[start:start+len(speech)]=speech
    output=io.BytesIO()
    with wave.open(output,"wb") as wav:
        wav.setnchannels(channels);wav.setsampwidth(width);wav.setframerate(rate)
        wav.writeframes(pcm)
    return output.getvalue()


def _events(events, *, first):
    commits=[m for m in events if m.startswith("Encrypted window ")]
    devices=[m for m in events if m.startswith("Encrypted inference worker ready: ")]
    if devices!=[GPU] or commits!=([FIRST] if first else [SECOND]):
        raise RuntimeError("GPU and committed-window acceptance failed")


def run(root, report):
    from engine.control import Cancellation,JobCancelled
    from engine.protected_dispatch import dispatch_protected_queue
    from engine.encrypted_profile import EncryptedProfile
    from engine.encrypted_batch import list_queues,load_queue
    from engine.encrypted_meeting import EncryptedMeeting
    with tempfile.TemporaryDirectory(prefix="ms-protected-synthetic-",dir=root.parent) as temporary:
        workspace=Path(temporary)
        source=workspace/"synthetic-protected.wav"
        source.write_bytes(_synthetic())
        original=_digest(source)
        previous={key:os.environ.get(key) for key in ("HF_HUB_OFFLINE","HF_HUB_DISABLE_TELEMETRY")}
        os.environ.update(HF_HUB_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1")
        try:
            report["stage"]="first-window"
            control=Cancellation()
            events=[]
            def notify(message,_):
                events.append(message)
                if message==CPU:
                    raise RuntimeError("CPU fallback is not accepted")
                if message==FIRST:
                    control.cancel()
            try:
                dispatch_protected_queue(root,{"operation":"create","recordings":[str(source)],
                    "settings":{"model":"medium","language":"en","preserve_quality":True,"cpu_only":False}},
                    qa_enabled=True,cancel=control,progress=notify)
            except JobCancelled:
                pass
            else:
                raise RuntimeError("Expected first-window cancellation")
            _events(events,first=True)
            profile=EncryptedProfile.find_or_create_internal(root)
            queues=list_queues(profile)
            if len(queues)!=1 or queues[0]["cancelled"]!=1:
                raise RuntimeError("Cancelled queue missing")
            queue_id=queues[0]["queue_id"]
            entry=load_queue(profile,queue_id)["entries"][0]
            meeting=EncryptedMeeting.open_internal(root,entry["project_id"])
            _,manifest,first=meeting.read()
            if manifest["status"]!="cancelled" or len(first)!=1 or not first[0]["rows"]:
                raise RuntimeError("Checkpoint cancellation failed")
            held=workspace/"synthetic-held.wav"
            source.rename(held)
            report["stage"]="resume"
            resumed=[]
            def resume_progress(message,_):
                resumed.append(message)
                if message==CPU:
                    raise RuntimeError("CPU fallback is not accepted")
            result=dispatch_protected_queue(root,{"operation":"resume","profile_id":profile.identity,
                "queue_id":queue_id},qa_enabled=True,progress=resume_progress)
            _events(resumed,first=False)
            _,manifest,final=meeting.read()
            if result["status"]!="complete" or result["complete"]!=1 or manifest["status"]!="complete" or len(final)!=2 or final[0]!=first[0]:
                raise RuntimeError("GPU checkpoint resume failed")
            transcript=" ".join(r["text"] for e in final for r in e["rows"]).lower()
            if "meeting" not in transcript or "audio" not in transcript or _digest(held)!=original:
                raise RuntimeError("Synthetic speech or source verification failed")
            report.update(ok=True,stage="complete",device="NVIDIA GPU",cancelled_after_window=1,
                resumed_windows=[2],checkpoint_preserved=True,source_unchanged=True,
                resumed_without_original_path=True)
        finally:
            for key,value in previous.items():
                if value is None: os.environ.pop(key,None)
                else: os.environ[key]=value


def main(root_path):
    root=_root(root_path)
    started=time.monotonic()
    report={"ok":False,"version":VERSION,"packaged":True,"synthetic_only":True,
        "exe_sha256":_digest(Path(sys.executable)),"stage":"prepare","release_gate_changed":False}
    try:
        run(root,report)
    except Exception as exc:
        report["error_type"]=type(exc).__name__
    report["seconds"]=round(time.monotonic()-started,3)
    with (root/REPORT).open("x",encoding="utf-8") as output:
        json.dump(report,output,indent=2)
    return 0 if report["ok"] else 2
