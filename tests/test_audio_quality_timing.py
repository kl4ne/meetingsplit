"""Measure filter timing and stereo separation with synthetic signals.
This does not establish intelligibility on human speech.
"""
from array import array
import json
import math
import subprocess
import wave

import pytest
from engine import audio_quality as q
from engine.audio import bundled_exe


def wav(path,values,channels=1,rate=16000):
    with wave.open(str(path),'wb') as w:
        w.setparams((channels,2,rate,0,'NONE','not compressed'))
        w.writeframes(array('h',values).tobytes())


def decode(path,channel=0):
    data=subprocess.check_output([bundled_exe('ffmpeg'),'-hide_banner','-loglevel','error',
        '-i',str(path),'-map','0:a:0','-f','s16le','-c:a','pcm_s16le','-'])
    info=q.inspect_audio(path)
    return array('h',data)[channel::info.channels]


@pytest.mark.parametrize('normalize,reduction',[(True,0),(False,6),(True,6)])
def test_real_filter_transient_location(tmp_path,normalize,reduction):
    source=tmp_path/'transient.wav'
    values=[0]*32000
    # A 100ms tone burst with a unique high amplitude transient at 0.8s.
    for i in range(12800,14400):
        values[i]=round(12000*math.sin(2*math.pi*400*(i-12800)/16000))
    wav(source,values)
    dest=tmp_path/'filtered.wav'
    q.make_quality_copy(source,dest,normalize=normalize,noise_reduction_db=reduction)
    out=decode(dest)
    assert len(out)==len(values)
    first=next(i for i,x in enumerate(out) if abs(x)>1000)
    original=next(i for i,x in enumerate(values) if abs(x)>1000)
    lag=(first-original)/16000
    print('TIMING',json.dumps({'normalize':normalize,'noise_reduction_db':reduction,
         'first_threshold_lag_seconds':lag,'frames':len(out)}))
    # Diagnostic bound, not permission to use enhanced audio for ASR.
    assert abs(lag)<=.1


def test_stereo_opposite_phase_is_not_destroyed(tmp_path):
    source=tmp_path/'anti.wav'
    values=[]
    for i in range(16000):
        a=round(1800*math.sin(2*math.pi*440*i/16000))
        values.extend((a,-a))
    wav(source,values,channels=2)
    dest=tmp_path/'normalized.wav'
    q.make_quality_copy(source,dest,normalize=True)
    l,r=decode(dest,0),decode(dest,1)
    assert len(l)==len(r)==16000
    assert max(map(abs,l))>1800 and max(map(abs,r))>1800
    assert max(abs(a+b) for a,b in zip(l,r))<=2
