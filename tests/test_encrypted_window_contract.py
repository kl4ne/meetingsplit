"""Synthetic model contract tests, no downloads or real audio."""
import hashlib
import struct
from types import SimpleNamespace as N
import numpy as np
import pytest
from engine.transcription import transcribe_clip
from qa.encrypted_window_timing import Window
from qa.encrypted_window_contract import pack,unpack,execute,prepare

W=Window(2,16000,32000,8000,40000)
PCM=struct.pack("<h",-16384)*32000


class Fake:
    def __init__(self,device):
        self.model=N(device=device)
        self.segments=[N(start=.1,end=.3,text="excluded",words=[]),
            N(start=.6,end=1.5,text="ignored",words=[
                N(start=.6,end=.8,word=" hello"),
                N(start=1.1,end=1.3,word=" mundo")])]
    def transcribe(self,audio,**kwargs):
        self.audio=audio
        self.options=kwargs
        return iter(self.segments),None


@pytest.mark.parametrize("language",["auto","es","en"])
@pytest.mark.parametrize("device,preserve,beam",[("cpu",False,2),("cpu",True,5),("cuda",False,5)])
def test_production_contract(language,device,preserve,beam):
    model=Fake(device)
    result=execute(model,pack(W,PCM,language=language,preserve_quality=preserve))
    baseline=Fake(device)
    expected=transcribe_clip(baseline,W.as_clip(),"synthetic",language=language,preserve_quality=preserve)
    assert result["rows"]==expected
    assert result["sha256"]==hashlib.sha256(PCM).hexdigest()
    assert model.options==baseline.options
    assert model.options["beam_size"]==beam
    assert model.options["word_timestamps"] is True
    assert isinstance(model.audio,np.ndarray) and model.audio.dtype==np.float32
    assert model.audio.shape==(32000,) and np.all(model.audio==-.5)


def test_roundtrip_and_read_window():
    class Reader:
        def read_samples(self,start,end):
            assert (start,end)==(8000,40000)
            return PCM
    assert unpack(prepare(Reader(),W,language="es"))==(W,PCM,"es",False)


@pytest.mark.parametrize("payload",[b"",b"\x00\x00\x00\x00",b"\xff"*4,pack(W,PCM)[:-1],pack(W,PCM)+b"x"])
def test_bad_payload(payload):
    with pytest.raises(ValueError):
        unpack(payload)


@pytest.mark.parametrize("window",[Window(0,1,2,0,3),Window(1,1,2,2,3),Window(1,1,1,0,3),Window(1,1,2,0,960001)])
def test_bad_window(window):
    with pytest.raises(ValueError):
        pack(window,b"")
