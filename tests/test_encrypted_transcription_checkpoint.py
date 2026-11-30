"""Synthetic-only encrypted resume, no real model download."""
import hashlib
import json
import os
import pytest

pytestmark=pytest.mark.skipif(os.name!="nt",reason="Windows DPAPI only")
PROJECT="a"*32
BATCH="b"*32
MODEL="c"*64


def setup(tmp_path):
    from qa.encrypted_atomic_publication import Vault
    from qa.encrypted_window_timing import Window
    from qa.encrypted_window_contract import unpack
    from qa.encrypted_transcription_checkpoint import run_windows
    vault=Vault.create(tmp_path/"vault",PROJECT)
    class Reader:
        samples=48000
        def read_samples(self,start,end):
            return b"\x01\x00"*(end-start)
    reader=Reader()
    windows=[Window(1,0,16000,0,24000),Window(2,16000,32000,8000,40000),Window(3,32000,48000,24000,48000)]
    calls=[]
    def infer(request):
        w,pcm,_,_=unpack(request)
        calls.append(w.number)
        return {"rows":[{"start":w.core_start/16000,"end":w.core_end/16000,
                         "text":"synthetic-private-word-"+str(w.number),"part":w.number}],
                "sha256":hashlib.sha256(pcm).hexdigest()}
    def run(fn=infer,**kw):
        return run_windows(vault,reader,windows,fn,batch_id=kw.pop("batch_id",BATCH),
                           model_sha256=kw.pop("model_sha256",MODEL),**kw)
    return vault,reader,calls,infer,run


def test_resume_skips_verified_windows(tmp_path):
    vault,reader,calls,infer,run=setup(tmp_path)
    def interrupt(request):
        if calls==[1]:
            raise RuntimeError("synthetic worker failure")
        return infer(request)
    with pytest.raises(RuntimeError):
        run(interrupt)
    assert calls==[1]
    assert len(json.loads(vault.recover()["checkpoint.json"])["completed"])==1
    rows=run()
    assert calls==[1,2,3] and [r["part"] for r in rows]==[1,2,3]
    assert run()==rows and calls==[1,2,3]
    for path in vault.root.iterdir():
        assert b"synthetic-private-word" not in path.read_bytes()


@pytest.mark.parametrize("point,expected", [("before_pointer_replace",[1]),("after_pointer_replace",[2])])
def test_uncertain_commit_recovery(tmp_path,point,expected):
    vault,reader,calls,infer,run=setup(tmp_path)
    def fault(step):
        if step==point:
            raise OSError("synthetic publication interruption")
    with pytest.raises(OSError):
        run(fault=fault)
    calls.clear()
    assert len(run())==3
    assert calls[0]==expected[0]


@pytest.mark.parametrize("change",["model","batch","language","device","audio"])
def test_resume_rejects_changed_identity_or_audio(tmp_path,change):
    vault,reader,calls,infer,run=setup(tmp_path)
    run()
    before=list(calls)
    options={}
    if change=="model":options["model_sha256"]="d"*64
    elif change=="batch":options["batch_id"]="e"*32
    elif change=="language":options["language"]="es"
    elif change=="device":options["device"]="cuda"
    else:reader.read_samples=lambda start,end:b"\x02\x00"*(end-start)
    with pytest.raises(ValueError):
        run(**options)
    assert calls==before


@pytest.mark.parametrize("bad",["hash","time","part","nan"])
def test_invalid_result_not_committed(tmp_path,bad):
    vault,reader,calls,infer,run=setup(tmp_path)
    def broken(request):
        result=infer(request)
        if bad=="hash":result["sha256"]="0"*64
        elif bad=="time":result["rows"][0]["end"]=100
        elif bad=="nan":result["rows"][0]["start"]=float("nan")
        else:result["rows"][0]["part"]=99
        return result
    with pytest.raises(ValueError):
        run(broken)
    assert vault.recover()=={}


def test_cancel_after_inference(tmp_path):
    vault,reader,calls,infer,run=setup(tmp_path)
    with pytest.raises(RuntimeError,match="cancelled"):
        run(cancelled=lambda:bool(calls))
    assert vault.recover()=={}
