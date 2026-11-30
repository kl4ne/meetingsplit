"""Protected dispatch admission and native result isolation tests."""
import json
import os
from pathlib import Path
import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows protected runtime only")


def test_dispatch_rejects_unavailable_and_ai_requests_before_io(monkeypatch):
    from engine import protected_dispatch as dispatch
    def forbidden(*args, **kwargs):
        pytest.fail("invalid request reached storage")
    monkeypatch.setattr(dispatch,"_root",forbidden)
    settings={"model":"tiny","language":"en","preserve_quality":False,"cpu_only":True}
    request={"operation":"create","recordings":["unused.wav"],"settings":settings}
    with pytest.raises(ValueError,match="disabled"):
        dispatch.dispatch_protected_queue(None,request)
    for key,value in (("local_summary",True),("provider","ollama"),("storage_mode","legacy")):
        with pytest.raises(ValueError):
            dispatch.dispatch_protected_queue(None,dict(request,settings=dict(settings,**{key:value})),qa_enabled=True)
    with pytest.raises(ValueError):
        dispatch.dispatch_protected_queue(None,dict(request,output="plaintext"),qa_enabled=True)


def test_dispatch_create_and_resume_reuse_encrypted_queue(tmp_path,monkeypatch):
    from desktop import storage
    from engine import protected_dispatch as dispatch
    from engine.encrypted_profile import EncryptedProfile
    from engine.encrypted_batch import load_queue
    monkeypatch.setattr(storage,"validate_local_folder",lambda p:Path(p))
    monkeypatch.setattr(dispatch,"bundled_exe",lambda _: "ffmpeg")
    source=tmp_path/"PRIVATE-DISPATCH.wav"
    source.write_bytes(b"synthetic recording")
    calls=[]
    def fake_run(profile,identity,base,ffmpeg,cache,**kwargs):
        queue=load_queue(profile,identity)
        calls.append((profile.identity,identity,queue))
        return [{"queue_id":identity,"status":"queued","total":1,"complete":0,"failed":0,"cancelled":0,"queued":1}]
    monkeypatch.setattr(dispatch,"run_queue",fake_run)
    request={"operation":"create","recordings":[str(source)],"settings":{
        "model":"tiny","language":"en","preserve_quality":False,"cpu_only":True}}
    result=dispatch.dispatch_protected_queue(tmp_path,request,qa_enabled=True)
    resumed=dispatch.dispatch_protected_queue(tmp_path,{"operation":"resume",
        "profile_id":result["profile_id"],"queue_id":result["queue_id"]},qa_enabled=True)
    assert result==resumed and calls[0]==calls[1]
    assert "PRIVATE-DISPATCH" not in json.dumps(result)
    assert source.read_bytes()==b"synthetic recording"
    assert EncryptedProfile.open_internal(tmp_path,result["profile_id"]).snapshot()


def test_native_worker_protected_result_never_reaches_legacy(monkeypatch):
    from desktop import main
    from engine import protected_dispatch
    from engine.control import Cancellation
    result={"profile_id":"a"*32,"queue_id":"b"*32,"status":"complete","total":1,"complete":1}
    def forbidden(*args,**kwargs):
        pytest.fail("legacy worker called")
    monkeypatch.setattr(main,"run_job",forbidden)
    monkeypatch.setattr(protected_dispatch,"dispatch_protected_queue",lambda *a,**kw:result)
    worker=main.JobWorker({"protected_processing":{},"base":"unused"},Cancellation(),protected_qa=True)
    completed=[];legacy=[];errors=[]
    worker.protectedComplete.connect(completed.append)
    worker.complete.connect(legacy.append)
    worker.error.connect(errors.append)
    worker.run()
    assert [json.loads(item) for item in completed]==[result]
    assert not legacy and not errors
    def failure(*args,**kwargs):
        raise RuntimeError("PRIVATE PATH and transcript")
    monkeypatch.setattr(protected_dispatch,"dispatch_protected_queue",failure)
    worker.run()
    assert errors==["Protected processing failed; review encrypted queue"]


def test_hidden_bridge_respects_qa_gate(monkeypatch,tmp_path):
    from desktop import main
    bridge=main.DesktopBridge()
    bridge._source=str(tmp_path/"recording.wav")
    bridge._output=str(tmp_path)
    monkeypatch.setattr(main,"validate_local_folder",lambda p:p)
    monkeypatch.setattr(bridge,"getEncryptedStorageQAEnabled",lambda:False)
    jobs=[];errors=[]
    monkeypatch.setattr(bridge,"_start_worker",jobs.append)
    bridge.failed.connect(errors.append)
    settings={"model":"tiny","language":"en","preserve_quality":False,"cpu_only":True}
    bridge.startEncryptedJobQA(json.dumps(settings))
    assert not jobs and len(errors)==1
    monkeypatch.setattr(bridge,"getEncryptedStorageQAEnabled",lambda:True)
    bridge.startEncryptedJobQA(json.dumps(dict(settings,local_summary=True)))
    assert not jobs and len(errors)==2
    bridge.startEncryptedJobQA(json.dumps(settings))
    assert jobs[0]["protected_processing"]["recordings"]==[bridge._source]
    bridge.resumeEncryptedQueueQA("a"*32,"b"*32)
    assert jobs[1]["protected_processing"]=={"operation":"resume","profile_id":"a"*32,"queue_id":"b"*32}
