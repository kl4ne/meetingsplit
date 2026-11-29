from array import array
import math
from pathlib import Path
import sys
import wave

import pytest

from engine import audio_quality as quality
from engine.audio_listening import make_listening_copy
from engine.audio_timeline import flexible_clips, normalize_silences, silence_edit_map, copy_to_original
from engine.control import Cancellation, JobCancelled


def write_wav(path, samples, channels=1, rate=16000):
    data=array('h',samples)
    if sys.byteorder!='little':
        data.byteswap()
    with wave.open(str(path),'wb') as w:
        w.setparams((channels,2,rate,0,'NONE','not compressed'))
        w.writeframes(data.tobytes())


@pytest.fixture
def stereo(tmp_path):
    source=tmp_path/'stereo.wav'
    # Opposite-phase stereo: accidental mono downmix would destroy the tone.
    values=[]
    for i in range(32000):
        a=round(1800*math.sin(2*math.pi*440*i/16000))
        values.extend([a,-a])
    write_wav(source,values,2)
    return source


def test_metadata_and_peak_measurement(stereo):
    info=quality.inspect_audio(stereo)
    assert info.duration==pytest.approx(2)
    assert info.channels==2 and info.sample_rate==16000
    assert quality.peak_db(stereo)==pytest.approx(-25.2,abs=.2)


@pytest.mark.parametrize('measured,expected',[(-25,12),(-6,3),(-1,-2),(-91,0)])
def test_bounded_peak_gain(measured,expected):
    assert quality.normalization_gain(measured)==expected


@pytest.mark.parametrize('kwargs',[{'normalize':True},{'noise_reduction_db':6},
                                   {'normalize':True,'noise_reduction_db':6}])
def test_real_quality_copy_preserves_original_and_stereo(stereo,tmp_path,kwargs):
    original=stereo.read_bytes()
    result=tmp_path/'copy.wav'
    receipt=quality.make_quality_copy(stereo,result,**kwargs)
    assert stereo.read_bytes()==original
    assert receipt['channels']==2 and receipt['sample_rate']==16000
    assert receipt['duration']==pytest.approx(2,abs=.05)
    assert receipt['source_sha256']!=receipt['output_sha256']
    assert receipt['output_peak_db']>-70
    if kwargs.get('normalize'):
        assert receipt['gain_db']<=12 and receipt['output_peak_db']<=-2.8


def test_normalization_reduces_loud_input(tmp_path):
    source=tmp_path/'loud.wav'
    write_wav(source,[round(32000*math.sin(2*math.pi*440*i/16000)) for i in range(16000)])
    receipt=quality.make_quality_copy(source,tmp_path/'copy.wav',normalize=True)
    assert receipt['gain_db']<0
    assert receipt['output_peak_db']==pytest.approx(-3,abs=.2)


def test_silent_audio_not_amplified(tmp_path):
    source=tmp_path/'silent.wav'
    write_wav(source,[0]*16000)
    r=quality.make_quality_copy(source,tmp_path/'copy.wav',normalize=True)
    assert r['gain_db']==0 and r['output_peak_db']<=-90


@pytest.mark.parametrize('kwargs',[{}, {'normalize':1},{'noise_reduction_db':25},
                                    {'normalize':True,'target_peak_db':float('nan')}])
def test_invalid_treatments_fail_without_output(stereo,tmp_path,kwargs):
    dest=tmp_path/'copy.wav'
    with pytest.raises(ValueError):
        quality.make_quality_copy(stereo,dest,**kwargs)
    assert not dest.exists()


def test_no_overwrite_and_cancel(stereo,tmp_path):
    dest=tmp_path/'copy.wav'
    dest.write_bytes(b'previous')
    with pytest.raises(FileExistsError):
        quality.make_quality_copy(stereo,dest,normalize=True)
    assert dest.read_bytes()==b'previous'
    task=Cancellation()
    task.cancel()
    with pytest.raises(JobCancelled):
        quality.make_quality_copy(stereo,tmp_path/'cancelled.wav',normalize=True,cancel=task)
    assert not (tmp_path/'cancelled.wav').exists()


def test_normalize_silence_ranges():
    assert normalize_silences(20,[(5,9),(1,6),(-1,.5),(18,25)])==[(0,.5),(1,9),(18,20)]


@pytest.mark.parametrize('mode',['fixed','silence'])
def test_flexible_export_limit_and_full_four_hour_core(mode):
    clips=flexible_clips(14400,target_seconds=275,maximum_seconds=300,overlap_seconds=12,
                         mode=mode,silence_ranges=[(271,275),(550,556),(800,803)])
    assert clips[0].core_start==0 and clips[-1].core_end==14400
    assert all(a.core_end==b.core_start for a,b in zip(clips,clips[1:]))
    assert all(c.export_end-c.export_start<=300.0000001 for c in clips)


def test_fixed_mode_ignores_silence_and_silence_mode_uses_it():
    kw=dict(target_seconds=100,maximum_seconds=150,overlap_seconds=10,silence_ranges=[(93,95)])
    assert flexible_clips(350,mode='fixed',**kw)[0].core_end==100
    assert flexible_clips(350,mode='silence',**kw)[0].core_end==95


def test_invalid_total_limit():
    with pytest.raises(ValueError):
        flexible_clips(600,target_seconds=100,maximum_seconds=110,overlap_seconds=12)


def test_silence_edit_mapping_crosses_gap_without_interpolation():
    plan=silence_edit_map(10,[(2,6)],minimum_silence=2,edge_padding=.25)
    assert [(p.original_start,p.original_end) for p in plan]==[(0,2.25),(5.75,10)]
    assert copy_to_original(plan,2,3)==[(2,2.25),(5.75,6.5)]


def test_short_silence_preserved_and_entire_removal_rejected():
    plan=silence_edit_map(5,[(1,2)],minimum_silence=2)
    assert len(plan)==1 and plan[0].copy_end==5
    with pytest.raises(ValueError):
        silence_edit_map(5,[(0,5)],edge_padding=0)


def test_listening_copy_retains_exact_samples_and_map(tmp_path):
    rate=1000
    source=tmp_path/'pcm.wav'
    samples=array('h',(i%1000-500 for i in range(10000)))
    write_wav(source,samples,rate=rate)
    before=source.read_bytes()
    dest=tmp_path/'listen.wav'
    r=make_listening_copy(source,dest,[(2,6)],minimum_silence=2,edge_padding=.25)
    assert source.read_bytes()==before
    assert r['removed_frames']==3500 and r['retained_frames']==6500
    assert r['intervals']==[
        {'original_start_frame':0,'original_end_frame':2250,'copy_start_frame':0,'copy_end_frame':2250},
        {'original_start_frame':5750,'original_end_frame':10000,'copy_start_frame':2250,'copy_end_frame':6500}]
    with wave.open(str(dest),'rb') as w:
        actual=array('h',w.readframes(w.getnframes()))
        if sys.byteorder!='little':
            actual.byteswap()
    assert actual==samples[:2250]+samples[5750:]


def test_listening_copy_no_overwrite_and_cancel(tmp_path):
    source=tmp_path/'source.wav'
    write_wav(source,[0]*16000)
    dest=tmp_path/'copy.wav'
    dest.write_bytes(b'old')
    with pytest.raises(FileExistsError):
        make_listening_copy(source,dest,[])
    assert dest.read_bytes()==b'old'
    task=Cancellation()
    task.cancel()
    with pytest.raises(JobCancelled):
        make_listening_copy(source,tmp_path/'cancel.wav',[],cancel=task)
