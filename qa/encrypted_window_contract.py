"""QA-only adapter to the production transcription contract without audio paths."""
from __future__ import annotations
import hashlib
import json
import struct

from engine.transcription import transcribe_clip
from qa.encrypted_window_timing import Window, MAX_WINDOW, read_window
from qa.faster_whisper_memory_audio import pcm_s16le_to_float32

HEADER = struct.Struct(">I")
MAX_META = 2048
FIELDS = ("number", "core_start", "core_end", "export_start", "export_end")
SENTINEL = "qa-memory-only"


def validate(window, language, preserve_quality):
    if not isinstance(window, Window) or not all(type(getattr(window,k)) is int for k in FIELDS):
        raise ValueError("Invalid window")
    if not 1 <= window.number <= 100000 or not 0 <= window.export_start <= window.core_start < window.core_end <= window.export_end <= 2**53:
        raise ValueError("Invalid sample interval")
    if window.export_end-window.export_start > MAX_WINDOW:
        raise ValueError("Window exceeds QA cap")
    if language not in ("en","es","auto") or type(preserve_quality) is not bool:
        raise ValueError("Invalid transcription settings")


def pack(window, pcm, *, language="auto", preserve_quality=False):
    validate(window,language,preserve_quality)
    if not isinstance(pcm,bytes) or len(pcm) != 2*(window.export_end-window.export_start):
        raise ValueError("PCM size mismatch")
    meta = json.dumps({"window":{k:getattr(window,k) for k in FIELDS},
        "language":language,"preserve_quality":preserve_quality},separators=(",",":")).encode("utf-8")
    return HEADER.pack(len(meta))+meta+pcm


def unpack(payload):
    if not isinstance(payload,bytes) or len(payload)<HEADER.size:
        raise ValueError("Invalid request")
    size, = HEADER.unpack_from(payload)
    if not 0<size<=MAX_META or len(payload)<HEADER.size+size:
        raise ValueError("Invalid metadata length")
    meta=json.loads(payload[HEADER.size:HEADER.size+size])
    if not isinstance(meta,dict) or set(meta)!={"window","language","preserve_quality"}:
        raise ValueError("Invalid request fields")
    if not isinstance(meta["window"],dict) or set(meta["window"])!=set(FIELDS):
        raise ValueError("Invalid window fields")
    window=Window(**meta["window"])
    language,preserve=meta["language"],meta["preserve_quality"]
    validate(window,language,preserve)
    pcm=payload[HEADER.size+size:]
    if len(pcm)!=2*(window.export_end-window.export_start):
        raise ValueError("PCM size mismatch")
    return window,pcm,language,preserve


class ArrayInputModel:
    """Preserve engine options and word ownership; replace only path input."""
    def __init__(self, model, waveform):
        self.backend=model
        self.model=getattr(model,"model",None)
        self.waveform=waveform

    def transcribe(self, path, **options):
        if path!=SENTINEL:
            raise ValueError("Unexpected audio path")
        return self.backend.transcribe(self.waveform,**options)


def execute(model,payload):
    window,pcm,language,preserve=unpack(payload)
    waveform=pcm_s16le_to_float32(pcm)
    rows=transcribe_clip(ArrayInputModel(model,waveform),window.as_clip(),SENTINEL,
                         language=language,preserve_quality=preserve)
    return {"rows":rows,"sha256":hashlib.sha256(pcm).hexdigest()}


def prepare(reader,window,*,language="auto",preserve_quality=False):
    return pack(window,read_window(reader,window),language=language,preserve_quality=preserve_quality)
