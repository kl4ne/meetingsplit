"""Internal media admission and binding, disabled for user jobs.

The original recording is read only. No plain media output, no user path passed
to FFmpeg, and no publication until source identity and decoded batch verify.
Trusted local storage and a single coordinating writer are prerequisites.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
from pathlib import Path
import tempfile

from .encrypted_objects import NAMESPACE, IDENTITY, _root, _project_id
from .encrypted_meeting import EncryptedMeeting
from .encrypted_stream import encrypt_stream, decrypt_stream
from .encrypted_media_decode import decode_fragments, _regular, _directory, SAMPLE_RATE
from .encrypted_media_reader import VerifiedBatch

SOURCE = "source.vault"
INDEX = "index.vault"
MAX_SOURCE = 240 * 1024 * 1024
MAX_INDEX = 16384


def _project(base, identity):
    root = _root(base)
    identity = _project_id(identity)
    folder = root / (NAMESPACE+identity)
    _directory(folder)
    meeting = EncryptedMeeting.open_internal(root,identity)
    _, manifest, _ = meeting.read()
    return folder, manifest


def _identity(info):
    return (info.st_size,info.st_mtime_ns,info.st_ctime_ns,info.st_ino,info.st_dev)


class BoundedSource:
    def __init__(self, stream, expected, cancelled):
        self.stream=stream
        self.expected=expected
        self.count=0
        self.cancelled=cancelled

    def read(self,size):
        if self.cancelled is not None and self.cancelled():
            raise RuntimeError("Media admission cancelled")
        data=self.stream.read(size)
        self.count+=len(data)
        if self.count>self.expected:
            raise ValueError("Source grew during admission")
        return data


def _write_index(path,project,receipt):
    data=json.dumps(receipt,sort_keys=True,separators=(",",":")).encode("ascii")
    with path.open("xb") as out:
        encrypt_stream(io.BytesIO(data),out,project,INDEX)
        out.flush()
        os.fsync(out.fileno())


def _read_index(directory,project):
    path=directory/INDEX
    if _regular(path).st_size>MAX_INDEX+65536:
        raise ValueError("Media index exceeds bound")
    result=io.BytesIO()
    with path.open("rb") as inp:
        decrypt_stream(inp,result,project,INDEX,max_total_bytes=MAX_INDEX)
    return json.loads(result.getvalue())


class _DigestSink:
    def __init__(self):
        self.digest=hashlib.sha256()
        self.count=0
    def write(self,data):
        self.digest.update(data)
        self.count+=len(data)
        return len(data)
    def flush(self):
        pass


def _open(directory,project,manifest,*,cancelled=None):
    _directory(directory)
    source_path=directory/SOURCE
    if _regular(source_path).st_size>MAX_SOURCE+128*1024:
        raise ValueError("Encrypted original exceeds bound")
    sink=_DigestSink()
    with source_path.open("rb") as source:
        source_receipt=decrypt_stream(source,sink,project,SOURCE,max_total_bytes=MAX_SOURCE)
    if sink.count!=manifest["source_bytes"] or sink.digest.hexdigest()!=manifest["source_sha256"] or source_receipt["sha256"]!=manifest["source_sha256"]:
        raise ValueError("Encrypted original source integrity mismatch")
    receipt=_read_index(directory,project)
    if (not isinstance(receipt,dict) or set(receipt)!={"schema","batch_id","source_sha256","source_bytes","samples","pcm_sha256"}
            or type(receipt["schema"]) is not int or receipt["schema"]!=1
            or not isinstance(receipt["batch_id"],str) or not IDENTITY.fullmatch(receipt["batch_id"])
            or receipt["source_sha256"]!=manifest["source_sha256"]
            or type(receipt["source_bytes"]) is not int or receipt["source_bytes"]!=manifest["source_bytes"]):
        raise ValueError("Media binding mismatch")
    if {p.name for p in directory.iterdir()}!={SOURCE,INDEX,receipt["batch_id"]}:
        raise ValueError("Unexpected media object")
    _regular(directory/SOURCE)
    reader=VerifiedBatch(directory/receipt["batch_id"],project,cancelled=cancelled)
    if type(receipt["samples"]) is not int or receipt["samples"]!=reader.samples or receipt["pcm_sha256"]!=reader._manifest["sha256"]:
        raise ValueError("Media PCM binding mismatch")
    return reader


def import_internal(base,identity,source,ffmpeg,*,fragment_frames=60*SAMPLE_RATE,cancelled=None):
    folder,manifest=_project(base,identity)
    if manifest["status"]!="started":
        raise ValueError("Meeting not ready for media admission")
    destination=folder/"media"
    if destination.exists() or destination.is_symlink():
        raise FileExistsError("Media already exists")
    source=Path(source)
    before=_regular(source)
    if not 0<before.st_size<=MAX_SOURCE or before.st_size!=manifest["source_bytes"]:
        raise ValueError("Source size mismatch or exceeds internal bound")
    with tempfile.TemporaryDirectory(prefix=".media-cipher-",dir=folder) as temp:
        stage=Path(temp)
        with source.open("rb") as inp,(stage/SOURCE).open("xb") as out:
            bounded=BoundedSource(inp,before.st_size,cancelled)
            receipt=encrypt_stream(bounded,out,identity,SOURCE)
            out.flush()
            os.fsync(out.fileno())
        if (_identity(before)!=_identity(_regular(source))
                or receipt["plaintext_bytes"]!=before.st_size
                or receipt["sha256"]!=manifest["source_sha256"]):
            raise ValueError("Source changed or identity mismatch")
        batch=decode_fragments(stage/SOURCE,stage,ffmpeg,identity,SOURCE,
            fragment_frames=fragment_frames,cancelled=cancelled)
        reader=VerifiedBatch(batch,identity,cancelled=cancelled)
        if abs(reader.samples/SAMPLE_RATE-manifest["duration_seconds"])>0.25:
            raise ValueError("Decoded duration does not match meeting")
        _write_index(stage/INDEX,identity,{"schema":1,"batch_id":batch.name,
            "source_sha256":receipt["sha256"],"source_bytes":before.st_size,
            "samples":reader.samples,"pcm_sha256":reader._manifest["sha256"]})
        _open(stage,identity,manifest,cancelled=cancelled)
        if cancelled is not None and cancelled():
            raise RuntimeError("Media admission cancelled")
        if destination.exists() or destination.is_symlink():
            raise FileExistsError("Media already exists")
        stage.rename(destination)
    return open_internal(base,identity,cancelled=cancelled)


def open_internal(base,identity,*,cancelled=None):
    folder,manifest=_project(base,identity)
    return _open(folder/"media",identity,manifest,cancelled=cancelled)
