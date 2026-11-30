"""Compare deterministic QA sample windows against existing production policy."""
from types import SimpleNamespace as N
import pytest
from engine.transcription import transcribe_clip
from qa.encrypted_window_timing import RATE, MAX_WINDOW, plan_windows, read_window, owned_rows


@pytest.mark.parametrize("samples", [1, 40*RATE, 40*RATE+1, 80*RATE+7, 141*RATE+3, 3600*RATE+13])
def test_sample_exact_coverage(samples):
    windows=plan_windows(samples)
    assert windows[0].core_start==0
    assert windows[-1].core_end==samples
    assert sum(w.core_end-w.core_start for w in windows)==samples
    for i,w in enumerate(windows):
        assert w.number==i+1
        assert 0<=w.export_start<=w.core_start<w.core_end<=w.export_end<=samples
        assert w.export_end-w.export_start<=MAX_WINDOW
        if i:
            assert windows[i-1].core_end==w.core_start


def test_silence_cut_and_overlap():
    w=plan_windows(100*RATE,[(34.125,35.25),(69.5,70.5)])
    assert w[0].core_end==round(35.25*RATE)
    assert w[1].export_start==w[0].core_end-10*RATE
    assert w[0].export_end==w[0].core_end+10*RATE


def test_read_exact_cross_boundary():
    class Reader:
        def read_samples(self,start,end):
            self.request=(start,end)
            return b"x"*(2*(end-start))
    reader=Reader()
    w=plan_windows(100*RATE)[1]
    data=read_window(reader,w)
    assert reader.request==(w.export_start,w.export_end)
    assert len(data)==2*(w.export_end-w.export_start)


def test_short_read():
    class Reader:
        def read_samples(self,start,end):
            return b"x"
    with pytest.raises(ValueError):
        read_window(Reader(),plan_windows(RATE)[0])


def _word(start,end,text):
    return N(start=start,end=end,word=text)


def _seg(start,end,text,words=None):
    return N(start=start,end=end,text=text,words=words)


class Model:
    def __init__(self,segments):
        self.segments=segments
    def transcribe(self,*args,**kwargs):
        return iter(self.segments),None


def test_midpoint_boundary_and_production_parity():
    windows=plan_windows(75*RATE)
    cut=windows[0].core_end/RATE
    all_rows=[]
    for w in windows:
        offset=w.export_start/RATE
        words=[_word(cut-1-offset,cut-.5-offset," before"),
               _word(cut-.25-offset,cut+.25-offset," boundary"),
               _word(cut+.5-offset,cut+1-offset," after")]
        segments=[_seg(words[0].start,words[-1].end,"unused",words)]
        actual=owned_rows(segments,w)
        expected=transcribe_clip(Model(segments),w.as_clip(),"synthetic",language="en")
        assert actual==expected
        all_rows.extend(actual)
    assert " ".join(r["text"] for r in all_rows)=="before boundary after"


def test_clamped_segment_and_nonfinite_parity():
    w=plan_windows(20*RATE)[0]
    segments=[_seg(-2,1,"first"),_seg(19,30,"last"),
              _seg(float("nan"),2,"bad"),_seg(4,4,"zero"),
              _seg(2,3,"  "),_seg(20,21,"outside")]
    assert owned_rows(segments,w)==transcribe_clip(Model(segments),w.as_clip(),"synthetic",language="es")
    assert [r["text"] for r in owned_rows(segments,w)]==["first","last"]


@pytest.mark.parametrize("args,kwargs",[(0,{}),(True,{}),(100,{"maximum":50,"overlap":10}),
    (100,{"target":29}),(100,{"overlap":-1}),(100,{"silences":[(0,1)]})])
def test_invalid(args,kwargs):
    with pytest.raises(ValueError):
        plan_windows(args,**kwargs)
