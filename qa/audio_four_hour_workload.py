"""QA-only four-hour synthetic PCM workload; no recording or model download."""
import argparse
from array import array
import hashlib
import json
import math
from pathlib import Path
import time
import wave

from engine.audio_quality import make_quality_copy, inspect_audio
from engine.audio_listening import make_listening_copy


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        while chunk:=f.read(1024*1024):
            h.update(chunk)
    return h.hexdigest()


def run(root):
    root=Path(root)
    root.mkdir(exist_ok=False,parents=True)
    rate=8000
    duration=4*3600
    source=root/'four-hour.wav'
    # Per minute: 50 s of low-level tone, then 10 s digital silence.
    tone=array('h',(round(1500*math.sin(2*math.pi*440*i/rate)) for i in range(rate))).tobytes()
    silence=b'\0'*(rate*2)
    with wave.open(str(source),'wb') as w:
        w.setparams((1,2,rate,0,'NONE','not compressed'))
        block=tone*50+silence*10
        for _ in range(duration//60):
            w.writeframesraw(block)
    before=digest(source)
    t=time.perf_counter()
    enhanced=make_quality_copy(source,root/'enhanced.wav',normalize=True)
    norm_time=time.perf_counter()-t
    assert enhanced['sample_rate']==rate and enhanced['channels']==1
    assert abs(enhanced['duration']-duration)<.05
    assert enhanced['source_sha256']==before
    ranges=[(float(i+50),float(i+60)) for i in range(0,duration,60)]
    t=time.perf_counter()
    review=make_listening_copy(source,root/'listening.wav',ranges)
    copy_time=time.perf_counter()-t
    expected_removed=round(len(ranges)*9.5*rate)
    assert review['removed_frames']==expected_removed
    assert review['original_frames']==duration*rate
    assert review['retained_frames']==duration*rate-expected_removed
    assert before==digest(source)
    assert digest(root/'enhanced.wav')==enhanced['output_sha256']
    assert digest(root/'listening.wav')==review['output_sha256']
    result={'source_seconds':duration,'sample_rate':rate,'channels':1,
            'source_bytes':source.stat().st_size,'enhanced_bytes':(root/'enhanced.wav').stat().st_size,
            'listening_bytes':(root/'listening.wav').stat().st_size,
            'normalization_seconds':norm_time,'listening_copy_seconds':copy_time,
            'retained_frames':review['retained_frames'],'removed_frames':review['removed_frames'],
            'source_unchanged':True,'scope':'four-hour mono synthetic PCM, normalization and explicitly selected silent intervals, not speech or denoising'}
    print('LONG_AUDIO_RESULT '+json.dumps(result),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    run(p.parse_args().folder)
