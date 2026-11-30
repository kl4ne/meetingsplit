"""Internal encrypted meeting metadata and checkpoint ledger.

No user-facing encrypted mode yet. All logical content stays inside the
authenticated generation store; no ordinary manifest or transcript files.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import datetime, timezone

from .encrypted_objects import EncryptedObjects

MANIFEST = "manifest.json"
CHECKPOINTS = "checkpoints.json"
DIGEST = re.compile(r"[0-9a-f]{64}")
MAX_PARTS = 256
MAX_ROWS = 10000
MAX_BYTES = 2 * 1024 * 1024
STATUSES = {"started", "failed", "cancelled", "complete"}


def _encode(value):
    data=json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")
    if len(data)>MAX_BYTES:
        raise ValueError("Encrypted metadata exceeds internal bound")
    return data


def _digest(value):
    return isinstance(value,str) and DIGEST.fullmatch(value) is not None


def _number(value):
    return type(value) in (float,int) and math.isfinite(value)


def _metadata(m,identity):
    keys={"schema","project_id","source_name","source_sha256","source_bytes","settings_sha256",
          "created","duration_seconds","part_count","status"}
    if not isinstance(m,dict) or set(m)!=keys or type(m["schema"]) is not int or m["schema"]!=1 or m["project_id"]!=identity:
        raise ValueError("Invalid encrypted meeting manifest")
    if not isinstance(m["source_name"],str) or not 0<len(m["source_name"])<=1024 or not m["source_name"].strip():
        raise ValueError("Invalid source label")
    if not _digest(m["source_sha256"]) or not _digest(m["settings_sha256"]) or type(m["source_bytes"]) is not int or m["source_bytes"]<=0:
        raise ValueError("Invalid recording identity")
    if not isinstance(m["created"],str) or len(m["created"])>80:
        raise ValueError("Invalid creation time")
    try:
        stamp=datetime.fromisoformat(m["created"])
        if stamp.tzinfo is None:
            raise ValueError("Creation time must include timezone")
    except ValueError:
        raise ValueError("Invalid creation time") from None
    if not _number(m["duration_seconds"]) or not 0<m["duration_seconds"]<=86400 or type(m["part_count"]) is not int or not 1<=m["part_count"]<=MAX_PARTS:
        raise ValueError("Invalid meeting plan")
    if not isinstance(m["status"],str) or m["status"] not in STATUSES:
        raise ValueError("Invalid encrypted meeting status")


def _checkpoint(entry,index,duration):
    if not isinstance(entry,dict) or set(entry)!={"part","request_sha256","pcm_sha256","rows"}:
        raise ValueError("Invalid checkpoint")
    if type(entry["part"]) is not int or entry["part"]!=index or not _digest(entry["request_sha256"]) or not _digest(entry["pcm_sha256"]):
        raise ValueError("Invalid checkpoint identity")
    rows=entry["rows"]
    if not isinstance(rows,list) or len(rows)>MAX_ROWS:
        raise ValueError("Invalid transcription rows")
    for row in rows:
        if not isinstance(row,dict) or set(row)!={"part","start","end","text"}:
            raise ValueError("Invalid transcription row")
        if type(row["part"]) is not int or row["part"]!=index or not isinstance(row["text"],str) or not row["text"].strip():
            raise ValueError("Invalid transcription row identity")
        if not _number(row["start"]) or not _number(row["end"]) or not 0<=row["start"]<row["end"]<=duration+1e-6:
            raise ValueError("Invalid transcription timestamps")


def _decode(objects,identity):
    if set(objects)!={MANIFEST,CHECKPOINTS}:
        raise ValueError("Missing or unexpected meeting objects")
    manifest=json.loads(objects[MANIFEST])
    completed=json.loads(objects[CHECKPOINTS])
    _metadata(manifest,identity)
    if not isinstance(completed,list) or len(completed)>manifest["part_count"]:
        raise ValueError("Invalid checkpoint prefix")
    for index,entry in enumerate(completed,1):
        _checkpoint(entry,index,manifest["duration_seconds"])
    if manifest["status"]=="complete" and len(completed)!=manifest["part_count"]:
        raise ValueError("Incomplete meeting marked complete")
    return manifest,completed


class EncryptedMeeting:
    """Internal transactional metadata; callers still verify audio/request identity."""

    def __init__(self, store):
        self._store=store
        self.identity=store.identity

    @classmethod
    def create_internal(cls,base,*,source_name,source_sha256,source_bytes,
                        settings_sha256,duration_seconds,part_count):
        # Validate before creating a directory.
        m={"schema":1,"project_id":"0"*32,"source_name":source_name,
           "source_sha256":source_sha256,"source_bytes":source_bytes,
           "settings_sha256":settings_sha256,
           "created":datetime.now(timezone.utc).isoformat(),
           "duration_seconds":duration_seconds,"part_count":part_count,"status":"started"}
        _metadata(m,m["project_id"])
        store=EncryptedObjects.create_internal(base)
        m["project_id"]=store.identity
        generation,empty=store.snapshot_versioned()
        if empty:
            raise ValueError("New store unexpectedly populated")
        store.commit({MANIFEST:_encode(m),CHECKPOINTS:_encode([])},expected_generation=generation)
        return cls(store)

    @classmethod
    def open_internal(cls,base,identity):
        meeting=cls(EncryptedObjects.open_internal(base,identity))
        meeting.read()
        return meeting

    def read(self):
        generation,objects=self._store.snapshot_versioned()
        manifest,completed=_decode(objects,self.identity)
        return generation,manifest,completed

    def _save(self,generation,manifest,completed):
        objects={MANIFEST:_encode(manifest),CHECKPOINTS:_encode(completed)}
        _decode(objects,self.identity)
        return self._store.commit(objects,expected_generation=generation)

    def append(self,entry,*,expected_generation):
        generation,manifest,completed=self.read()
        if generation!=expected_generation:
            raise ValueError("Stale meeting generation")
        if manifest["status"]!="started" or len(completed)>=manifest["part_count"]:
            raise ValueError("Meeting cannot accept another checkpoint")
        _checkpoint(entry,len(completed)+1,manifest["duration_seconds"])
        return self._save(generation,manifest,completed+[entry])

    def set_status(self,status,*,expected_generation):
        generation,manifest,completed=self.read()
        if generation!=expected_generation:
            raise ValueError("Stale meeting generation")
        allowed={"started":{"failed","cancelled","complete"},"failed":{"started"},
                 "cancelled":{"started"},"complete":set()}
        if not isinstance(status,str) or status not in allowed[manifest["status"]]:
            raise ValueError("Invalid meeting state transition")
        manifest["status"]=status
        return self._save(generation,manifest,completed)

    def resume_prefix(self,*,source_sha256,settings_sha256,request_sha256s,pcm_sha256s):
        generation,m,completed=self.read()
        if source_sha256!=m["source_sha256"] or settings_sha256!=m["settings_sha256"]:
            raise ValueError("Recording or settings changed")
        if len(request_sha256s)!=len(completed) or len(pcm_sha256s)!=len(completed):
            raise ValueError("Resume requires every completed receipt")
        for entry,request,pcm in zip(completed,request_sha256s,pcm_sha256s):
            if entry["request_sha256"]!=request or entry["pcm_sha256"]!=pcm:
                raise ValueError("Completed input changed")
        return generation,completed
