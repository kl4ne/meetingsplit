"""Internal encrypted meeting metadata, checkpoint ledger and immutable revisions."""
from __future__ import annotations
import hashlib
import json
import math
import re
import uuid
from datetime import datetime,timezone

from .encrypted_objects import EncryptedObjects

MANIFEST="manifest.json"
CHECKPOINTS="checkpoints.json"
REVISIONS="revisions.json"
SPEAKER_SIDECARS="speaker_sidecars.json"
DIGEST=re.compile(r"[0-9a-f]{64}")
IDENTITY=re.compile(r"[0-9a-f]{32}")
MAX_PARTS=256
MAX_ROWS=10000
MAX_REVISIONS=20
MAX_SIDECARS=10
MAX_BYTES=2*1024*1024
STATUSES={"started","failed","cancelled","complete"}


def _encode(value):
    data=json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")
    if len(data)>MAX_BYTES:
        raise ValueError("Encrypted metadata exceeds internal bound")
    return data


def _digest(value):
    return isinstance(value,str) and DIGEST.fullmatch(value)is not None


def _number(value):
    return type(value)in(float,int) and math.isfinite(value)


def _metadata(m,identity):
    keys={"schema","project_id","source_name","source_sha256","source_bytes","settings_sha256","created","duration_seconds","part_count","status"}
    if not isinstance(m,dict) or set(m)!=keys or type(m["schema"])is not int or m["schema"]!=1 or m["project_id"]!=identity:
        raise ValueError("Invalid encrypted meeting manifest")
    if not isinstance(m["source_name"],str) or not 0<len(m["source_name"])<=1024 or not m["source_name"].strip():
        raise ValueError("Invalid source label")
    if not _digest(m["source_sha256"]) or not _digest(m["settings_sha256"]) or type(m["source_bytes"])is not int or m["source_bytes"]<=0:
        raise ValueError("Invalid recording identity")
    if not isinstance(m["created"],str) or len(m["created"])>80:
        raise ValueError("Invalid creation time")
    try:
        stamp=datetime.fromisoformat(m["created"])
        if stamp.tzinfo is None: raise ValueError("Creation time must include timezone")
    except ValueError:
        raise ValueError("Invalid creation time") from None
    if not _number(m["duration_seconds"]) or not 0<m["duration_seconds"]<=86400 or type(m["part_count"])is not int or not 1<=m["part_count"]<=MAX_PARTS:
        raise ValueError("Invalid meeting plan")
    if not isinstance(m["status"],str) or m["status"] not in STATUSES:
        raise ValueError("Invalid encrypted meeting status")


def _row(row,duration,part_count):
    if not isinstance(row,dict) or set(row)!={"part","start","end","text"}:
        raise ValueError("Invalid encrypted transcript row")
    if type(row["part"])is not int or not 1<=row["part"]<=part_count or not isinstance(row["text"],str) or not row["text"].strip() or len(row["text"])>20000:
        raise ValueError("Invalid encrypted transcript row identity")
    if not _number(row["start"]) or not _number(row["end"]) or not 0<=row["start"]<row["end"]<=duration+1e-6:
        raise ValueError("Invalid encrypted transcript timestamps")


def _checkpoint(entry,index,duration):
    if not isinstance(entry,dict) or set(entry)!={"part","request_sha256","pcm_sha256","rows"}:
        raise ValueError("Invalid checkpoint")
    if type(entry["part"])is not int or entry["part"]!=index or not _digest(entry["request_sha256"]) or not _digest(entry["pcm_sha256"]):
        raise ValueError("Invalid checkpoint identity")
    rows=entry["rows"]
    if not isinstance(rows,list) or len(rows)>MAX_ROWS:
        raise ValueError("Invalid transcription rows")
    for row in rows:
        if not isinstance(row,dict) or set(row)!={"part","start","end","text"} or type(row["part"])is not int or row["part"]!=index:
            raise ValueError("Invalid transcription row identity")
        _row(row,duration,index)


def _base_rows(completed):
    rows=[row for entry in completed for row in entry["rows"]]
    rows.sort(key=lambda row:(row["start"],row["part"]))
    return rows


def _rows_hash(rows):
    return hashlib.sha256(_encode(rows)).hexdigest()


def _revision(entry,index,previous_id,base_rows,base_hash,duration,part_count):
    keys={"id","created","parent_id","source_transcript_sha256","revision_sha256","rows"}
    if not isinstance(entry,dict) or set(entry)!=keys or not isinstance(entry["id"],str) or not IDENTITY.fullmatch(entry["id"]):
        raise ValueError("Invalid encrypted revision identity")
    if entry["parent_id"]!=previous_id or entry["source_transcript_sha256"]!=base_hash or not _digest(entry["revision_sha256"]):
        raise ValueError("Encrypted revision chain or source changed")
    if not isinstance(entry["created"],str) or len(entry["created"])>80:
        raise ValueError("Invalid revision timestamp")
    try:
        stamp=datetime.fromisoformat(entry["created"])
        if stamp.tzinfo is None: raise ValueError()
    except ValueError:
        raise ValueError("Invalid revision timestamp") from None
    rows=entry["rows"]
    if not isinstance(rows,list) or len(rows)!=len(base_rows):
        raise ValueError("Revision changed transcript row count")
    for current,original in zip(rows,base_rows):
        _row(current,duration,part_count)
        if current["part"]!=original["part"] or current["start"]!=original["start"] or current["end"]!=original["end"]:
            raise ValueError("Manual revision cannot alter timestamps or part ownership")
    if _rows_hash(rows)!=entry["revision_sha256"]:
        raise ValueError("Encrypted revision digest mismatch")


def _sidecar(entry,index,previous_id,base_rows,base_hash,duration,part_count):
    keys={"id","created","parent_id","source_transcript_sha256","sidecar_sha256","sidecar"}
    if not isinstance(entry,dict) or set(entry)!=keys or not isinstance(entry["id"],str) or not re.fullmatch(r"[0-9a-f]{24}",entry["id"]):
        raise ValueError("Invalid encrypted speaker sidecar identity")
    if entry["parent_id"]!=previous_id or entry["source_transcript_sha256"]!=base_hash or not _digest(entry["sidecar_sha256"]):
        raise ValueError("Encrypted speaker sidecar chain or source changed")
    if not isinstance(entry["created"],str) or len(entry["created"])>80:
        raise ValueError("Invalid encrypted speaker sidecar timestamp")
    try:
        stamp=datetime.fromisoformat(entry["created"])
        if stamp.tzinfo is None: raise ValueError()
    except ValueError:
        raise ValueError("Invalid encrypted speaker sidecar timestamp") from None
    raw=_encode(entry["sidecar"])
    digest=hashlib.sha256(raw).hexdigest()
    if digest!=entry["sidecar_sha256"] or digest[:24]!=entry["id"]:
        raise ValueError("Encrypted speaker sidecar digest mismatch")
    from .speaker_sidecar import _validate_sidecar
    snapshot={"source_transcript_sha256":base_hash,"segments":base_rows}
    _validate_sidecar(entry["sidecar"],snapshot)
    if abs(float(entry["sidecar"]["duration"])-float(duration))>0.25:
        raise ValueError("Speaker sidecar duration differs from encrypted source duration")


def _decode(objects,identity):
    allowed={MANIFEST,CHECKPOINTS,REVISIONS,SPEAKER_SIDECARS}
    if not {MANIFEST,CHECKPOINTS}.issubset(objects) or set(objects)-allowed:
        raise ValueError("Missing or unexpected meeting objects")
    manifest=json.loads(objects[MANIFEST])
    completed=json.loads(objects[CHECKPOINTS])
    revisions=json.loads(objects[REVISIONS]) if REVISIONS in objects else []
    sidecars=json.loads(objects[SPEAKER_SIDECARS]) if SPEAKER_SIDECARS in objects else []
    _metadata(manifest,identity)
    if not isinstance(completed,list) or len(completed)>manifest["part_count"]:
        raise ValueError("Invalid checkpoint prefix")
    for index,entry in enumerate(completed,1):
        _checkpoint(entry,index,manifest["duration_seconds"])
    if manifest["status"]=="complete" and len(completed)!=manifest["part_count"]:
        raise ValueError("Incomplete meeting marked complete")
    if not isinstance(revisions,list) or len(revisions)>MAX_REVISIONS:
        raise ValueError("Invalid encrypted revision history")
    rows=_base_rows(completed)
    base_hash=_rows_hash(rows)
    previous=None
    seen_revision_ids=set()
    for index,entry in enumerate(revisions,1):
        _revision(entry,index,previous,rows,base_hash,manifest["duration_seconds"],manifest["part_count"])
        if entry["id"] in seen_revision_ids:
            raise ValueError("Duplicate encrypted revision identifier")
        seen_revision_ids.add(entry["id"])
        previous=entry["id"]
    if not isinstance(sidecars,list) or len(sidecars)>MAX_SIDECARS:
        raise ValueError("Invalid encrypted speaker sidecar history")
    if sidecars and (manifest["status"]!="complete" or len(completed)!=manifest["part_count"]):
        raise ValueError("Speaker sidecars require a completed encrypted transcript")
    previous=None
    seen_sidecar_ids=set()
    for index,entry in enumerate(sidecars,1):
        _sidecar(entry,index,previous,rows,base_hash,manifest["duration_seconds"],manifest["part_count"])
        if entry["id"] in seen_sidecar_ids:
            raise ValueError("Duplicate encrypted speaker sidecar identifier")
        seen_sidecar_ids.add(entry["id"])
        previous=entry["id"]
    return manifest,completed,revisions,sidecars


class EncryptedMeeting:
    """Internal transactional metadata; callers still verify audio/request identity."""
    def __init__(self,store):
        self._store=store
        self.identity=store.identity

    @classmethod
    def create_internal(cls,base,*,source_name,source_sha256,source_bytes,settings_sha256,duration_seconds,part_count,project_id=None):
        identity=project_id or uuid.uuid4().hex
        if not isinstance(identity,str) or not IDENTITY.fullmatch(identity):
            raise ValueError("Invalid reserved encrypted project ID")
        m={"schema":1,"project_id":identity,"source_name":source_name,"source_sha256":source_sha256,
           "source_bytes":source_bytes,"settings_sha256":settings_sha256,
           "created":datetime.now(timezone.utc).isoformat(),"duration_seconds":duration_seconds,
           "part_count":part_count,"status":"started"}
        _metadata(m,identity)
        store=EncryptedObjects.create_internal(base,identity=identity)
        generation,empty=store.snapshot_versioned()
        if empty: raise ValueError("New store unexpectedly populated")
        store.commit({MANIFEST:_encode(m),CHECKPOINTS:_encode([])},expected_generation=generation)
        return cls(store)

    @classmethod
    def create_or_open_internal(cls,base,*,project_id,source_name,source_sha256,source_bytes,
                                settings_sha256,duration_seconds,part_count):
        """Idempotently initialize a preallocated queue project or reopen authenticated state."""
        from .encrypted_objects import NAMESPACE,_root
        if not isinstance(project_id,str) or not IDENTITY.fullmatch(project_id):
            raise ValueError("Invalid reserved encrypted project ID")
        root=_root(base)
        folder=root/(NAMESPACE+project_id)
        if not folder.exists() and not folder.is_symlink():
            return cls.create_internal(root,source_name=source_name,source_sha256=source_sha256,
                source_bytes=source_bytes,settings_sha256=settings_sha256,
                duration_seconds=duration_seconds,part_count=part_count,project_id=project_id)
        store=EncryptedObjects.open_internal(root,project_id)
        generation,objects=store.snapshot_versioned()
        if not objects:
            manifest={"schema":1,"project_id":project_id,"source_name":source_name,
                "source_sha256":source_sha256,"source_bytes":source_bytes,
                "settings_sha256":settings_sha256,"created":datetime.now(timezone.utc).isoformat(),
                "duration_seconds":duration_seconds,"part_count":part_count,"status":"started"}
            _metadata(manifest,project_id)
            store.commit({MANIFEST:_encode(manifest),CHECKPOINTS:_encode([])},expected_generation=generation)
            return cls(store)
        meeting=cls(store)
        _,saved,_=meeting.read()
        expected=(source_name,source_sha256,source_bytes,settings_sha256,part_count)
        actual=(saved["source_name"],saved["source_sha256"],saved["source_bytes"],
                saved["settings_sha256"],saved["part_count"])
        if actual!=expected or abs(float(saved["duration_seconds"])-float(duration_seconds))>0.25:
            raise ValueError("Reserved encrypted project belongs to different source or settings")
        return meeting

    @classmethod
    def open_internal(cls,base,identity):
        meeting=cls(EncryptedObjects.open_internal(base,identity))
        meeting.read()
        return meeting

    def _read_all(self):
        generation,objects=self._store.snapshot_versioned()
        manifest,completed,revisions,sidecars=_decode(objects,self.identity)
        return generation,manifest,completed,revisions,sidecars

    def read(self):
        generation,manifest,completed,_,_=self._read_all()
        return generation,manifest,completed

    def transcript_sha256(self):
        _,_,completed,_,_=self._read_all()
        return _rows_hash(_base_rows(completed))

    def list_revisions(self):
        _,_,_,revisions,_=self._read_all()
        return [{"id":r["id"],"created":r["created"],"parent_id":r["parent_id"],
                 "revision_sha256":r["revision_sha256"],"segment_count":len(r["rows"])}
                for r in revisions]

    def load_revision(self,revision_id):
        if not isinstance(revision_id,str) or not IDENTITY.fullmatch(revision_id):
            raise ValueError("Invalid revision identifier")
        _,_,_,revisions,_=self._read_all()
        for revision in revisions:
            if revision["id"]==revision_id:
                return json.loads(_encode(revision["rows"]))
        raise ValueError("Encrypted transcript revision not found")

    def _save(self,generation,manifest,completed,revisions,sidecars):
        objects={MANIFEST:_encode(manifest),CHECKPOINTS:_encode(completed)}
        if revisions:
            objects[REVISIONS]=_encode(revisions)
        if sidecars:
            objects[SPEAKER_SIDECARS]=_encode(sidecars)
        _decode(objects,self.identity)
        return self._store.commit(objects,expected_generation=generation)

    def append(self,entry,*,expected_generation):
        generation,manifest,completed,revisions,sidecars=self._read_all()
        if generation!=expected_generation: raise ValueError("Stale meeting generation")
        if manifest["status"]!="started" or len(completed)>=manifest["part_count"]:
            raise ValueError("Meeting cannot accept another checkpoint")
        _checkpoint(entry,len(completed)+1,manifest["duration_seconds"])
        return self._save(generation,manifest,completed+[entry],revisions,sidecars)

    def set_status(self,status,*,expected_generation):
        generation,manifest,completed,revisions,sidecars=self._read_all()
        if generation!=expected_generation: raise ValueError("Stale meeting generation")
        allowed={"started":{"failed","cancelled","complete"},"failed":{"started"},
                 "cancelled":{"started"},"complete":set()}
        if not isinstance(status,str) or status not in allowed[manifest["status"]]:
            raise ValueError("Invalid meeting state transition")
        manifest["status"]=status
        return self._save(generation,manifest,completed,revisions,sidecars)

    def resume_prefix(self,*,source_sha256,settings_sha256,request_sha256s,pcm_sha256s):
        generation,manifest,completed,_,_=self._read_all()
        if source_sha256!=manifest["source_sha256"] or settings_sha256!=manifest["settings_sha256"]:
            raise ValueError("Recording or settings changed")
        if len(request_sha256s)!=len(completed) or len(pcm_sha256s)!=len(completed):
            raise ValueError("Resume requires every completed receipt")
        for entry,request,pcm in zip(completed,request_sha256s,pcm_sha256s):
            if entry["request_sha256"]!=request or entry["pcm_sha256"]!=pcm:
                raise ValueError("Completed input changed")
        return generation,completed


    def list_speaker_sidecars(self):
        _,_,_,_,sidecars=self._read_all()
        return [{"id":item["id"],"created":item["created"],"parent_id":item["parent_id"],
                 "sidecar_sha256":item["sidecar_sha256"],"model":item["sidecar"]["model"],
                 "model_revision":item["sidecar"]["model_revision"],
                 "speaker_count":len(item["sidecar"]["speaker_ids"]),
                 "segment_count":len(item["sidecar"]["segments"])}
                for item in sidecars]

    def load_speaker_sidecar(self,sidecar_id):
        if not isinstance(sidecar_id,str) or not re.fullmatch(r"[0-9a-f]{24}",sidecar_id):
            raise ValueError("Invalid encrypted speaker sidecar identifier")
        _,_,_,_,sidecars=self._read_all()
        for item in sidecars:
            if item["id"]==sidecar_id:
                return json.loads(_encode(item["sidecar"]))
        raise ValueError("Encrypted speaker sidecar not found")

    def save_speaker_sidecar(self,sidecar,*,expected_generation,expected_transcript_sha256,expected_parent_sidecar_id):
        generation,manifest,completed,revisions,sidecars=self._read_all()
        if generation!=expected_generation:
            raise ValueError("Stale encrypted meeting generation")
        if manifest["status"]!="complete" or len(completed)!=manifest["part_count"]:
            raise ValueError("Speaker sidecars require a completed encrypted transcript")
        rows=_base_rows(completed)
        base_hash=_rows_hash(rows)
        if expected_transcript_sha256!=base_hash:
            raise ValueError("Original encrypted transcript changed")
        parent=sidecars[-1]["id"] if sidecars else None
        if expected_parent_sidecar_id!=parent:
            raise ValueError("Encrypted speaker sidecar history changed; reload before saving")
        from .speaker_sidecar import _validate_sidecar
        snapshot={"source_transcript_sha256":base_hash,"segments":rows}
        _validate_sidecar(sidecar,snapshot)
        raw=_encode(sidecar)
        digest=hashlib.sha256(raw).hexdigest()
        sidecar_id=digest[:24]
        for item in sidecars:
            if item["id"]==sidecar_id:
                if item["sidecar_sha256"]!=digest or item["sidecar"]!=sidecar:
                    raise ValueError("Encrypted speaker sidecar identifier collision")
                return {"sidecar_id":sidecar_id,"sidecar_sha256":digest,
                        "generation":generation,"existing":True}
        if len(sidecars)>=MAX_SIDECARS:
            raise ValueError("Encrypted speaker sidecar history limit reached")
        entry={"id":sidecar_id,"created":datetime.now(timezone.utc).isoformat(),
               "parent_id":parent,"source_transcript_sha256":base_hash,
               "sidecar_sha256":digest,"sidecar":json.loads(raw)}
        updated=sidecars+[entry]
        _sidecar(entry,len(updated),parent,rows,base_hash,manifest["duration_seconds"],manifest["part_count"])
        new_generation=self._save(generation,manifest,completed,revisions,updated)
        return {"sidecar_id":sidecar_id,"sidecar_sha256":digest,
                "generation":new_generation,"existing":False}

    def save_revision(self,edited_rows,*,expected_generation,expected_transcript_sha256,expected_parent_revision_id):
        generation,manifest,completed,revisions,sidecars=self._read_all()
        if generation!=expected_generation: raise ValueError("Stale encrypted meeting generation")
        if manifest["status"]!="complete" or len(completed)!=manifest["part_count"]:
            raise ValueError("Only a completed encrypted transcript can be revised")
        base_rows=_base_rows(completed)
        base_hash=_rows_hash(base_rows)
        if expected_transcript_sha256!=base_hash:
            raise ValueError("Original encrypted transcript changed")
        parent=revisions[-1]["id"] if revisions else None
        if expected_parent_revision_id!=parent:
            raise ValueError("Encrypted revision history changed; reload before saving")
        if not isinstance(edited_rows,list) or len(edited_rows)!=len(base_rows):
            raise ValueError("Manual revision must preserve all transcript segments")
        normalized=[]
        for original,edited in zip(base_rows,edited_rows):
            if not isinstance(edited,dict) or set(edited)!={"part","start","end","text"}:
                raise ValueError("Invalid edited transcript row")
            if (edited["part"]!=original["part"] or edited["start"]!=original["start"] or edited["end"]!=original["end"]
                    or not isinstance(edited["text"],str) or not edited["text"].strip() or len(edited["text"])>20000):
                raise ValueError("Manual revision may change text only; timestamps and part ownership are immutable")
            normalized.append(dict(edited))
        revision={"id":uuid.uuid4().hex,"created":datetime.now(timezone.utc).isoformat(),
            "parent_id":parent,"source_transcript_sha256":base_hash,
            "revision_sha256":_rows_hash(normalized),"rows":normalized}
        if len(revisions)>=MAX_REVISIONS:
            raise ValueError("Encrypted revision history limit reached")
        updated=revisions+[revision]
        _revision(revision,len(updated),parent,base_rows,base_hash,manifest["duration_seconds"],manifest["part_count"])
        new_generation=self._save(generation,manifest,completed,updated,sidecars)
        return {"revision_id":revision["id"],"revision_sha256":revision["revision_sha256"],
                "generation":new_generation}
