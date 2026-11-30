"""QA-only authenticated transcription checkpoint/resume coordinator.

One trusted coordinator per vault; the Vault lock protects individual
publications, not a whole inference session. Never use owner data.
"""
from __future__ import annotations
from dataclasses import asdict
import hashlib
import json
import math
import re

from qa.encrypted_window_contract import prepare, unpack, validate
from qa.encrypted_window_timing import RATE

OBJECT = "checkpoint.json"
HEX = re.compile(r"[0-9a-f]{64}")
ID = re.compile(r"[0-9a-f]{32}")
MAX_WINDOWS = 256
MAX_ROWS = 10000
MAX_BYTES = 2 * 1024 * 1024


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(",",":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def _check_result(result, window, pcm_hash):
    if not isinstance(result,dict) or set(result)!={"rows","sha256"} or result["sha256"]!=pcm_hash:
        raise ValueError("Worker PCM receipt mismatch")
    rows=result["rows"]
    if not isinstance(rows,list) or len(rows)>MAX_ROWS:
        raise ValueError("Invalid worker rows")
    for row in rows:
        if not isinstance(row,dict) or set(row)!={"start","end","text","part"}:
            raise ValueError("Invalid row fields")
        if type(row["part"]) is not int or row["part"]!=window.number or not isinstance(row["text"],str) or not row["text"].strip():
            raise ValueError("Invalid row identity")
        a,b=row["start"],row["end"]
        if type(a) not in (int,float) or type(b) not in (int,float) or not math.isfinite(a) or not math.isfinite(b) or not window.export_start/RATE-1e-6<=a<b<=window.export_end/RATE+1e-6:
            raise ValueError("Invalid row times")
    return rows


def run_windows(vault, reader, windows, infer, *, batch_id, model_sha256,
                language="auto", preserve_quality=False, device="cpu", cancelled=None,
                fault=lambda step: None):
    """Return results only after all windows are durably published in QA vault.

    infer receives one bounded request and returns its rows and PCM SHA-256.
    Caller supplies the verified batch ID and actual model identity. Resume
    rechecks each completed request against freshly authenticated audio.
    """
    if not isinstance(batch_id,str) or not ID.fullmatch(batch_id) or not isinstance(model_sha256,str) or not HEX.fullmatch(model_sha256) or device not in ("cpu","cuda"):
        raise ValueError("Invalid checkpoint identity")
    windows=list(windows)
    if not 1<=len(windows)<=MAX_WINDOWS:
        raise ValueError("Window count outside QA bound")
    cursor=0
    for index,w in enumerate(windows,1):
        validate(w,language,preserve_quality)
        if w.number!=index or w.core_start!=cursor or w.export_end>reader.samples:
            raise ValueError("Invalid plan coverage")
        cursor=w.core_end
    if cursor!=reader.samples:
        raise ValueError("Incomplete plan coverage")
    identity={"schema":1,"batch_id":batch_id,"model_sha256":model_sha256,"device":device,
              "language":language,"preserve_quality":preserve_quality,"windows":[asdict(w) for w in windows]}
    def check_cancel():
        if cancelled is not None and cancelled():
            raise RuntimeError("Checkpoint operation cancelled")
    check_cancel()
    objects=vault.recover()
    if objects:
        if set(objects)!={OBJECT}:
            raise ValueError("Unexpected checkpoint objects")
        state=json.loads(objects[OBJECT])
        if not isinstance(state,dict) or set(state)!={"identity","completed"} or state["identity"]!=identity:
            raise ValueError("Checkpoint identity mismatch")
        saved=state["completed"]
        if not isinstance(saved,list) or len(saved)>len(windows):
            raise ValueError("Invalid completed prefix")
    else:
        saved=[]
    completed=[]
    for index,w in enumerate(windows):
        check_cancel()
        request=prepare(reader,w,language=language,preserve_quality=preserve_quality)
        _,pcm,_,_=unpack(request)
        request_hash=hashlib.sha256(request).hexdigest()
        pcm_hash=hashlib.sha256(pcm).hexdigest()
        if index<len(saved):
            entry=saved[index]
            if not isinstance(entry,dict) or set(entry)!={"request_sha256","result"} or entry["request_sha256"]!=request_hash:
                raise ValueError("Checkpoint request changed")
            _check_result(entry["result"],w,pcm_hash)
            completed.append(entry)
            continue
        result=infer(request)
        _check_result(result,w,pcm_hash)
        check_cancel()
        entry={"request_sha256":request_hash,"result":result}
        candidate=completed+[entry]
        raw=_json({"identity":identity,"completed":candidate})
        if len(raw)>MAX_BYTES:
            raise ValueError("Checkpoint exceeds QA bound")
        vault.publish({OBJECT:raw},fault=fault)
        completed=candidate
    check_cancel()
    return [row for entry in completed for row in entry["result"]["rows"]]
