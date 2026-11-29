"""Provider dispatch and legacy compatibility; no real model or network."""
from pathlib import Path
from types import SimpleNamespace
import pytest
from engine import ai_providers as ap,job
from engine.control import Cancellation,JobCancelled
import desktop.storage as storage


def args(**overrides):
    return dict(provider_id='ollama',explicit_opt_in=True,transcript='[00:00:01] Example',
                mode='both',language='es',progress=lambda _:None,cancel=Cancellation(),
                evidence_sink=lambda _:None,read_block=lambda _:None,write_block=lambda *_:None,
                **overrides)


def invoke(factory,**overrides):
    values=args()
    values.update(overrides)
    return ap.execute_report(backend_factory=factory,**values)


@pytest.mark.parametrize('profile',['chatgpt','gemini','generic'])
def test_manual_profile_cannot_execute(profile):
    assert ap.export_profile(profile).kind=='manual_export'
    with pytest.raises(ValueError,match='cannot execute'):
        invoke(lambda:pytest.fail('Backend must not be instantiated'),provider_id=profile)


@pytest.mark.parametrize('consent',[False,None,'true',1])
def test_local_engine_requires_real_boolean_consent(consent):
    with pytest.raises(ValueError,match='explicit opt-in'):
        invoke(lambda:pytest.fail('Backend must not be instantiated'),explicit_opt_in=consent)


def test_no_backend_fallback():
    calls=[]
    class Failed:
        def generate(self,*a,**k):
            calls.append('local')
            raise RuntimeError('Unavailable')
    with pytest.raises(RuntimeError,match='Unavailable'):
        invoke(Failed)
    assert calls==['local']


def test_backend_contract_and_cancellation():
    calls=[]
    class Backend:
        def generate(self,transcript,mode,language,**kwargs):
            calls.append((transcript,mode,language,kwargs))
            return '# Report'
    assert invoke(Backend)=='# Report'
    assert len(calls)==1 and calls[0][:3]==('[00:00:01] Example','both','es')
    task=Cancellation();task.cancel()
    with pytest.raises(JobCancelled):
        invoke(lambda:pytest.fail('Cancelled before factory'),cancel=task)


def test_empty_response_rejected():
    with pytest.raises(RuntimeError,match='empty report'):
        invoke(lambda:SimpleNamespace(generate=lambda *a,**k:' '))


def test_legacy_local_adapter_preserves_parameters(monkeypatch,tmp_path):
    from engine import ollama
    calls=[]
    class Service:
        endpoint='http://127.0.0.1:11434'
        def __init__(self,base,task,progress):
            calls.append(('service',base,task))
        def __enter__(self):return self
        def __exit__(self,*a):calls.append(('closed',))
        def ensure_model(self):calls.append(('ensure',))
    monkeypatch.setattr(ollama,'LocalService',Service)
    def summarize(transcript,mode,language,model,**kw):
        assert model==ollama.MODEL
        assert kw['endpoint']==Service.endpoint
        assert kw['narrative_strategy']=='localized_editorial'
        calls.append(('summarize',transcript,mode,language))
        return '# Local report'
    assert invoke(lambda:ap.OllamaBackend(tmp_path,summarizer=summarize))=='# Local report'
    assert [c[0] for c in calls]==['service','ensure','summarize','closed']


def test_generic_and_legacy_profile_signatures(tmp_path,monkeypatch):
    source=tmp_path/'audio.wav';source.write_bytes(b'fixture')
    monkeypatch.setattr(job,'validate_local_folder',lambda p:Path(p).resolve(strict=True))
    conf={'file':str(source),'output':str(tmp_path),'action':'split'}
    implicit=job._resume_signature(source,job._validate(conf),conf,Cancellation())
    explicit=dict(conf,provider='chatgpt',local_summary=False)
    assert job._resume_signature(source,job._validate(explicit),explicit,Cancellation())==implicit
    generic=dict(conf,provider='generic')
    assert job._resume_signature(source,job._validate(generic),generic,Cancellation())['settings']['provider']=='generic'
    for bad in [{'provider':'ollama'},{'provider':'unknown'},{'local_summary':'false'}]:
        with pytest.raises(ValueError):
            job._validate(dict(conf,**bad))
