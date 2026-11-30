"""Bounded local-only Community-1 QA runner. Not a production feature.

Only independently annotated QA audio, not private meetings. Model directory
must be provisioned from official authorized weights and independently pinned.
The caller must enforce OS-level outbound blocking before invoking this module.
"""
from __future__ import annotations
import argparse
from array import array
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import time
import wave

from .community1_output import normalize_output
from .community1_evaluation import evaluate

MAX_SECONDS = 300
MAX_JSON = 4 * 1024 * 1024
SHA = re.compile(r'[0-9a-f]{64}')
BLOCKED_SOCKET_EVENTS = {'socket.connect', 'socket.sendto', 'socket.sendmsg'}


def deny_outbound_socket(event, unused):
    """Block socket egress while allowing non-network address resolution."""
    if event in BLOCKED_SOCKET_EVENTS:
        raise RuntimeError('Python outbound socket operation prohibited: ' + event)


def safe_file(path):
    path = Path(path)
    for part in (path, *path.parents):
        info = part.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & 0x400:
            raise ValueError('Linked or reparse-point input rejected')
    if not path.is_file():
        raise ValueError('Expected ordinary local file')
    return path


def digest(path):
    with safe_file(path).open('rb') as stream:
        result = hashlib.sha256()
        for data in iter(lambda: stream.read(1024 * 1024), b''):
            result.update(data)
        return result.hexdigest()


def checked_json(path, expected):
    path = safe_file(path)
    with path.open('rb') as stream:
        raw = stream.read(MAX_JSON + 1)
    if len(raw) > MAX_JSON or not SHA.fullmatch(expected) or hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Invalid pinned JSON input')
    def unique(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError('Duplicate JSON key')
            out[key] = value
        return out
    return json.loads(raw.decode('utf-8'), object_pairs_hook=unique)


def verify_model(root, manifest_path, manifest_sha):
    root = Path(root).absolute()
    manifest = checked_json(manifest_path, manifest_sha)
    if manifest.get('model') != 'pyannote/speaker-diarization-community-1':
        raise ValueError('Unexpected model identity')
    if not re.fullmatch(r'[a-f0-9]{40}', manifest.get('revision', '')):
        raise ValueError('Exact model revision required')
    files = manifest.get('files')
    if not isinstance(files, dict) or 'config.yaml' not in files:
        raise ValueError('Missing model config or file manifest')
    if not root.is_dir() or root.is_symlink():
        raise ValueError('Invalid local model root')
    for rel, expected in files.items():
        if (not isinstance(rel,str) or any(p in ('','.','..') for p in rel.split('/'))
                or '\\' in rel or ':' in rel or not isinstance(expected,str)
                or not SHA.fullmatch(expected)):
            raise ValueError('Invalid model receipt path or digest')
        if digest(root/rel) != expected:
            raise ValueError('Model file digest mismatch')
    actual = set()
    for p in root.rglob('*'):
        info = p.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info,'st_file_attributes',0) & 0x400:
            raise ValueError('Linked model entry rejected')
        if p.is_file():
            actual.add(p.relative_to(root).as_posix())
        elif not p.is_dir():
            raise ValueError('Unexpected model entry')
    if actual != set(files):
        raise ValueError('Unexpected or missing model files')
    return root, manifest['revision']


def load_audio(path, expected):
    path = safe_file(path)
    if not SHA.fullmatch(expected) or digest(path) != expected:
        raise ValueError('Audio digest mismatch')
    with wave.open(str(path),'rb') as w:
        if (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getcomptype()) != (1,2,16000,'NONE'):
            raise ValueError('Expected mono PCM16 16kHz WAV')
        n = w.getnframes()
        if not 0 < n <= MAX_SECONDS * 16000:
            raise ValueError('Fixture exceeds bounded duration')
        data = w.readframes(n)
    if len(data) != n*2 or digest(path) != expected:
        raise ValueError('Truncated or changed audio')
    samples = array('h',data)
    if sys.byteorder != 'little':
        samples.byteswap()
    return samples, n/16000


def peak_ram():
    if sys.platform != 'win32':
        raise ValueError('Windows QA runner required')
    import ctypes
    from ctypes import wintypes
    class Counters(ctypes.Structure):
        _fields_ = [('cb',wintypes.DWORD),('PageFaultCount',wintypes.DWORD)] + [
            (name,ctypes.c_size_t) for name in ('PeakWorkingSetSize','WorkingSetSize',
             'QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage','QuotaPeakNonPagedPoolUsage',
             'QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage')]
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.GetCurrentProcess.restype=wintypes.HANDLE
    psapi=ctypes.WinDLL('psapi',use_last_error=True)
    psapi.GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD]
    psapi.GetProcessMemoryInfo.restype=wintypes.BOOL
    c=Counters()
    c.cb=ctypes.sizeof(c)
    if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(),ctypes.byref(c),c.cb):
        raise ctypes.WinError(ctypes.get_last_error())
    return c.PeakWorkingSetSize


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('model-dir','model-manifest','model-manifest-sha','audio','audio-sha',
                'reference','reference-sha','output'):
        parser.add_argument('--'+arg,required=True)
    parser.add_argument('--independent-qa-fixture',action='store_true',required=True)
    args=parser.parse_args()
    if sys.platform != 'win32':
        raise ValueError('Windows QA runner required')
    if Path(args.output).exists():
        raise ValueError('Refusing to overwrite QA output')
    root,revision=verify_model(args.model_dir,args.model_manifest,args.model_manifest_sha)
    samples,duration=load_audio(args.audio,args.audio_sha)
    reference=checked_json(args.reference,args.reference_sha)
    if reference.get('duration') != duration or not isinstance(reference.get('intervals'),list):
        raise ValueError('Reference duration or intervals invalid')
    # Validate reference and its scoreability before expensive model work.
    from .speaker_der import score_der
    score_der(reference['intervals'],[],duration)
    os.environ.update(PYANNOTE_METRICS_ENABLED='0',HF_HUB_OFFLINE='1',
                      HF_HUB_DISABLE_TELEMETRY='1',TRANSFORMERS_OFFLINE='1',
                      HF_DATASETS_OFFLINE='1',WANDB_DISABLED='true',DO_NOT_TRACK='1')
    import importlib.metadata as metadata
    import torch
    from pyannote.audio import Pipeline
    if metadata.version('pyannote.audio') != '4.1.1' or str(torch.__version__) != '2.15.0+cpu':
        raise ValueError('Unexpected CPU QA runtime')
    torch.set_num_threads(2)
    # Block actual socket egress operations, not harmless getaddrinfo/name
    # resolution events that libraries may call while loading local metadata.
    # The temporary Windows Firewall rules remain the OS-level outbound deny.
    sys.addaudithook(deny_outbound_socket)
    started=time.perf_counter()
    pipeline=Pipeline.from_pretrained(str(root))
    pipeline.to(torch.device('cpu'))
    load_seconds=time.perf_counter()-started
    waveform=torch.tensor(samples,dtype=torch.float32).unsqueeze(0)/32768.0
    started=time.perf_counter()
    result=pipeline({'waveform':waveform,'sample_rate':16000})
    elapsed=time.perf_counter()-started
    hypothesis=normalize_output(result,duration)
    report=evaluate(reference['intervals'],hypothesis,duration=duration,
                    process_seconds=elapsed,peak_ram_bytes=peak_ram())
    report.update(model_revision=revision,load_seconds=load_seconds,
                  audio_seconds=duration,model_manifest_sha256=args.model_manifest_sha,
                  qa_audio_sha256=args.audio_sha,qa_reference_sha256=args.reference_sha,
                  device='cpu',python_socket_block=True)
    # No audio, transcript, paths, names, per-turn outputs or tokens in report.
    with Path(args.output).open('x',encoding='utf-8') as stream:
        json.dump(report,stream,indent=2)
        stream.write('\n')
    print('QA metrics saved; no distribution approval')


if __name__=='__main__':
    main()
