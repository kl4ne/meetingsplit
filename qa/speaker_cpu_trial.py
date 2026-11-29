"""QA-only first CPU run, one fresh process per fixed synthetic fixture.

No real recordings, no automatic download, no tuning. The Windows workflow
provisions only the pinned wheels and model files before blocking networking.
"""
import ctypes
from ctypes import wintypes
import hashlib
import importlib.metadata
import json
from pathlib import Path
import os
import sys
import tarfile
import time
import wave
from array import array
from zipfile import ZipFile

from speaker_der import score_der
from verify_speaker_assets import PIN, verify


def metadata(wheel):
    with ZipFile(wheel) as z:
        names = [n for n in z.namelist() if n.endswith('.dist-info/METADATA')]
        if len(names) != 1:
            raise ValueError('Unexpected wheel metadata')
        fields = z.read(names[0]).decode('utf-8').splitlines()
        notices = [{'path':n,'sha256':hashlib.sha256(z.read(n)).hexdigest()}
                   for n in z.namelist() if not n.endswith('/') and
                   any(x in Path(n).name.lower() for x in ('license','notice','copying'))]
        return {'fields':[x for x in fields if x.startswith(('Name:', 'Version:', 'License:', 'License-Expression:', 'Requires-Dist:'))],
                'notices':notices}


def preflight(assets, fixtures):
    assets, fixtures = Path(assets), Path(fixtures)
    for key in ('runtime','core'):
        spec = PIN[key]
        verify(assets/spec['filename'],spec['sha256'])
        print(key, json.dumps(metadata(assets/spec['filename'])), flush=True)
    for key in ('segmentation','embedding'):
        spec = PIN[key]
        verify(assets/spec['name'],spec['sha256'],spec['bytes'])
    seg = PIN['segmentation']
    with tarfile.open(assets/seg['name'],'r:bz2') as z:
        member = z.getmember(seg['model_member'])
        if not member.isfile() or member.size != seg['model_bytes']:
            raise ValueError('Unexpected segmentation member')
        data = z.extractfile(member).read()
        if hashlib.sha256(data).hexdigest() != seg['model_sha256']:
            raise ValueError('Segmentation model mismatch')
        (assets/'segmentation.onnx').write_bytes(data)
    for name, hashes in PIN['fixed_fixtures'].items():
        for ext, expected in hashes.items():
            verify(fixtures/(name+'.'+ext),expected)
    print('PREFLIGHT: four assets and four fixed fixture files verified', flush=True)


def peak_working_set():
    class Counters(ctypes.Structure):
        _fields_ = [('cb',wintypes.DWORD), ('PageFaultCount',wintypes.DWORD)] + [
            (name,ctypes.c_size_t) for name in ('PeakWorkingSetSize','WorkingSetSize',
            'QuotaPeakPagedPoolUsage','QuotaPagedPoolUsage','QuotaPeakNonPagedPoolUsage',
            'QuotaNonPagedPoolUsage','PagefileUsage','PeakPagefileUsage')]
    kernel = ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    psapi = ctypes.WinDLL('psapi',use_last_error=True)
    psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD]
    psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
    counters = Counters()
    counters.cb = ctypes.sizeof(counters)
    if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(),ctypes.byref(counters),counters.cb):
        raise ctypes.WinError(ctypes.get_last_error())
    return counters.PeakWorkingSetSize


def run(assets, fixtures, name, output):
    if sys.platform != 'win32' or name not in PIN['fixed_fixtures']:
        raise ValueError('Restricted to Windows and fixed synthetic fixtures')
    assets, fixtures = Path(assets), Path(fixtures)
    hashes = PIN['fixed_fixtures'][name]
    for ext, expected in hashes.items():
        verify(fixtures/(name+'.'+ext),expected)
    verify(assets/'segmentation.onnx',PIN['segmentation']['model_sha256'])
    verify(assets/PIN['embedding']['name'],PIN['embedding']['sha256'])
    def deny_network(event,args):
        if event.startswith('socket.'):
            raise RuntimeError('Python socket activity blocked during offline QA')
    sys.addaudithook(deny_network)
    started = time.perf_counter()
    import sherpa_onnx as sh
    for package in ('sherpa-onnx','sherpa-onnx-core'):
        if importlib.metadata.version(package) != '2.0.3':
            raise ValueError('Unexpected installed package version')
    cfg = PIN['cpu_config']
    config = sh.OfflineSpeakerDiarizationConfig(
        segmentation=sh.OfflineSpeakerSegmentationModelConfig(
            pyannote=sh.OfflineSpeakerSegmentationPyannoteModelConfig(
                model=str(assets/'segmentation.onnx'),window_shift_ratio=cfg['window_shift_ratio']),
            num_threads=cfg['num_threads'],provider=cfg['provider']),
        embedding=sh.SpeakerEmbeddingExtractorConfig(
            model=str(assets/PIN['embedding']['name']),num_threads=cfg['num_threads'],provider=cfg['provider']),
        clustering=sh.FastClusteringConfig(num_clusters=cfg['num_clusters'],threshold=cfg['threshold']),
        min_duration_on=cfg['min_duration_on'],min_duration_off=cfg['min_duration_off'])
    if not config.validate():
        raise ValueError('Invalid Sherpa configuration')
    sd = sh.OfflineSpeakerDiarization(config)
    load_seconds = time.perf_counter()-started
    with wave.open(str(fixtures/(name+'.wav')),'rb') as w:
        if w.getnchannels()!=1 or w.getsampwidth()!=2 or w.getframerate()!=sd.sample_rate or sd.sample_rate!=16000:
            raise ValueError('Unexpected fixture format')
        duration = w.getnframes()/w.getframerate()
        samples = array('h',w.readframes(w.getnframes()))
    if sys.byteorder!='little':
        samples.byteswap()
    started = time.perf_counter()
    segments = sd.process([v/32768 for v in samples]).sort_by_start_time()
    elapsed = time.perf_counter()-started
    hypothesis = [{'start':float(s.start),'end':float(s.end),'speaker':str(s.speaker)} for s in segments]
    reference = json.loads((fixtures/(name+'.json')).read_text(encoding='utf-8'))
    if reference['duration'] != duration:
        raise ValueError('Reference duration mismatch')
    score = score_der(reference['intervals'],hypothesis,duration)
    peak = peak_working_set()
    result = {'fixture':name,'audio_seconds':duration,'config':cfg,'load_seconds':load_seconds,
              'process_seconds':elapsed,'rtf':elapsed/duration,'peak_working_set_bytes':peak,
              'platform':str(sys.getwindowsversion()),'processor':os.environ.get('PROCESSOR_IDENTIFIER','unknown'),
              'score':score,'hypothesis':hypothesis,
              'fixture_hashes':hashes,'reference_scope':reference['reference_scope'],
              'python_socket_block':True,'gpu_tested':False,'legal_clearance':False}
    result['provisional_gate_pass'] = (score['der']<=PIN['acceptance']['der_max'] and
        elapsed/duration<=PIN['acceptance']['cpu_rtf_max'] and
        peak<=PIN['acceptance']['peak_ram_bytes_max'])
    Path(output).write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('RESULT',json.dumps(result),flush=True)


if __name__=='__main__':
    if sys.argv[1]=='preflight':
        preflight(*sys.argv[2:])
    elif sys.argv[1]=='run':
        run(*sys.argv[2:])
    else:
        raise ValueError('Unknown QA command')
