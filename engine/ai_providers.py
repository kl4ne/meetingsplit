"""Explicit provider capability registry; no network transport or hidden fallback.

Export profiles are not AI connections. The only executable backend currently
registered is the existing opt-in local Ollama adapter.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Callable, Protocol


@dataclass(frozen=True)
class Provider:
    id: str
    label: str
    kind: str
    executable: bool
    requires_explicit_opt_in: bool


PROVIDERS=(
    Provider('chatgpt','ChatGPT','manual_export',False,False),
    Provider('gemini','Gemini','manual_export',False,False),
    Provider('generic','Other AI / Otra IA','manual_export',False,False),
    Provider('ollama','Ollama','local',True,True),
)
_BY_ID={p.id:p for p in PROVIDERS}


def provider_catalog():
    return [{'id':p.id,'label':p.label,'kind':p.kind,'executable':p.executable,
             'requires_explicit_opt_in':p.requires_explicit_opt_in} for p in PROVIDERS]


def resolve_provider(provider_id):
    if not isinstance(provider_id,str) or provider_id not in _BY_ID:
        raise ValueError('Unknown AI provider')
    return _BY_ID[provider_id]


def export_profile(provider_id):
    provider=resolve_provider(provider_id)
    if provider.kind!='manual_export':
        raise ValueError('Select a manual export profile')
    return provider


def execution_provider(provider_id,*,explicit_opt_in):
    provider=resolve_provider(provider_id)
    if not provider.executable or provider.kind!='local':
        raise ValueError('Manual export profile cannot execute AI requests')
    if explicit_opt_in is not True:
        raise ValueError('Local AI requires explicit opt-in')
    return provider


class ReportBackend(Protocol):
    def generate(self,transcript,mode,language,*,progress,cancel,
                 evidence_sink,read_block,write_block)->str: ...


def execute_report(provider_id,*,explicit_opt_in,backend_factory:Callable[[],ReportBackend],
                   transcript,mode,language,progress,cancel,evidence_sink,read_block,write_block):
    """Dispatch only after capability and consent checks. No fallback providers."""
    execution_provider(provider_id,explicit_opt_in=explicit_opt_in)
    if mode not in ('summary','minutes','both') or language not in ('es','en','both'):
        raise ValueError('Invalid report settings')
    cancel.check()
    backend=backend_factory()
    result=backend.generate(transcript,mode,language,progress=progress,cancel=cancel,
                            evidence_sink=evidence_sink,read_block=read_block,write_block=write_block)
    cancel.check()
    if not isinstance(result,str) or not result.strip():
        raise RuntimeError('AI backend returned an empty report')
    return result


class OllamaBackend:
    """Adapter to existing local service, preserving model and editorial strategy."""
    def __init__(self,base,*,summarizer=None):
        self.base=base
        self.summarizer=summarizer

    def generate(self,transcript,mode,language,*,progress,cancel,evidence_sink,read_block,write_block):
        from .ollama import LocalService,MODEL
        from .summarize import summarize_local
        with LocalService(self.base,cancel,progress) as service:
            service.ensure_model()
            return (self.summarizer or summarize_local)(transcript,mode,language,MODEL,progress=progress,
                endpoint=service.endpoint,cancel=cancel,evidence_sink=evidence_sink,
                read_block=read_block,write_block=write_block,narrative_strategy='localized_editorial')
