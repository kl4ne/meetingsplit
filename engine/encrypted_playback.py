"""Authenticated encrypted playback stream and explicit plaintext export boundary."""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import tempfile
import wave
from .encrypted_media import open_internal,_project
from .encrypted_meeting import EncryptedMeeting
from .encrypted_objects import NAMESPACE
from .transcription import format_transcript
from .output import format_srt
from desktop.storage import validate_local_folder

RATE=16000
CHANNELS=1
SAMPLE_WIDTH=2
MAX_READ=1024*1024


def _wav_header(samples):
    data_bytes=samples*SAMPLE_WIDTH
    if not 0<=data_bytes<=0xffffffff-36:
        raise ValueError("Encrypted playback WAV exceeds RIFF bounds")
    import struct
    return struct.pack("<4sI4s4sIHHIIHH4sI",b"RIFF",36+data_bytes,b"WAVE",
        b"fmt ",16,1,CHANNELS,RATE,RATE*CHANNELS*SAMPLE_WIDTH,
        CHANNELS*SAMPLE_WIDTH,SAMPLE_WIDTH*8,b"data",data_bytes)


class EncryptedWavStream:
    """Seekable WAV stream with a one-fragment authenticated cache."""
    def __init__(self,reader):
        self.reader=reader
        self.header=_wav_header(reader.samples)
        self._size=len(self.header)+reader.samples*SAMPLE_WIDTH
        self._position=0
        self._cache_name=None
        self._cache_data=None
        self._closed=False
        self._fragments=reader._manifest["fragments"]

    def readable(self): return not self._closed
    def seekable(self): return not self._closed
    def writable(self): return False
    def tell(self): return self._position
    def size(self): return self._size

    def seek(self,offset,whence=0):
        if self._closed: raise ValueError("Encrypted playback stream is closed")
        if type(offset)is not int or whence not in (0,1,2):
            raise ValueError("Invalid encrypted playback seek")
        target=offset if whence==0 else self._position+offset if whence==1 else self._size+offset
        if not 0<=target<=self._size:
            raise ValueError("Encrypted playback seek outside stream")
        self._position=target
        return target

    def _fragment(self,sample):
        for entry in self._fragments:
            left=entry["start_sample"]
            right=left+entry["samples"]
            if left<=sample<right:
                if self._cache_name!=entry["name"]:
                    self._cache_data=self.reader._fragment(entry)
                    self._cache_name=entry["name"]
                return left,right,self._cache_data
        raise ValueError("Encrypted playback sample is not covered")

    def _pcm(self,byte_position,count):
        output=bytearray()
        while count:
            sample=byte_position//2
            offset=byte_position%2
            left,right,data=self._fragment(sample)
            fragment_byte=(sample-left)*2+offset
            take=min(count,len(data)-fragment_byte)
            if take<=0: raise ValueError("Invalid authenticated PCM fragment boundary")
            output.extend(data[fragment_byte:fragment_byte+take])
            byte_position+=take
            count-=take
        return bytes(output)

    def read(self,size=-1):
        if self._closed: raise ValueError("Encrypted playback stream is closed")
        if type(size)is not int: raise TypeError("Read size must be an integer")
        if size==0 or self._position>=self._size: return b""
        if size<0: size=self._size-self._position
        size=min(size,self._size-self._position,MAX_READ)
        result=bytearray()
        if self._position<len(self.header):
            take=min(size,len(self.header)-self._position)
            result.extend(self.header[self._position:self._position+take])
            self._position+=take
            size-=take
        if size:
            pcm_position=self._position-len(self.header)
            data=self._pcm(pcm_position,size)
            result.extend(data)
            self._position+=len(data)
        return bytes(result)

    def readinto(self,buffer):
        data=self.read(len(buffer))
        buffer[:len(data)]=data
        return len(data)

    def close(self):
        self._closed=True
        self._cache_data=None
        self._cache_name=None


def _export_target(base,identity,destination,extension):
    folder,manifest=_project(base,identity)
    if manifest["status"]!="complete":
        raise ValueError("Only a completed encrypted meeting can be exported")
    target=Path(destination).expanduser().absolute()
    if target.suffix.lower()!=extension:
        raise ValueError("Destination extension does not match export format")
    parent=validate_local_folder(target.parent)
    if target.exists() or target.is_symlink():
        raise FileExistsError(str(target))
    if target.parent!=parent or target.is_relative_to(folder):
        raise ValueError("Plaintext export must be outside the encrypted project")
    if any(part.casefold().startswith(NAMESPACE.casefold()) for part in target.parts):
        raise ValueError("Plaintext export cannot be inside an encrypted vault")
    return folder,manifest,target,parent


def export_plaintext_audio(base,identity,destination,*,confirm_plaintext=False,cancel=None):
    if confirm_plaintext is not True:
        raise PermissionError("Explicit plaintext audio export confirmation required")
    folder,manifest,target,parent=_export_target(base,identity,destination,".wav")
    reader=open_internal(base,identity,cancelled=cancel.check if cancel else None)
    fd,name=tempfile.mkstemp(prefix=".MeetingSplit-plaintext-export-",suffix=".partial",dir=parent)
    temporary=Path(name)
    try:
        with os.fdopen(fd,"w+b") as raw:
            with wave.open(raw,"wb") as wav:
                wav.setnchannels(CHANNELS)
                wav.setsampwidth(SAMPLE_WIDTH)
                wav.setframerate(RATE)
                for _,pcm in reader.fragments():
                    if cancel: cancel.check()
                    wav.writeframesraw(pcm)
            raw.flush()
            os.fsync(raw.fileno())
        if target.exists() or target.is_symlink():
            raise FileExistsError(str(target))
        os.rename(temporary,target)
        digest=hashlib.sha256()
        with target.open("rb") as source:
            for chunk in iter(lambda:source.read(1024*1024),b""):
                digest.update(chunk)
        return {"path":target,"sha256":digest.hexdigest(),
                "duration_seconds":reader.samples/RATE,"plaintext_export":True}
    finally:
        temporary.unlink(missing_ok=True)


def export_plaintext_transcript(base,identity,destination,*,format="txt",revision_id=None,
                                confirm_plaintext=False,cancel=None):
    if confirm_plaintext is not True:
        raise PermissionError("Explicit plaintext transcript export confirmation required")
    folder,manifest,target,parent=_export_target(base,identity,destination,
        {"txt":".txt","srt":".srt","json":".json"}.get(format,""))
    open_internal(base,identity)  # Reauthenticate the retained source and every PCM fragment before export.
    meeting=EncryptedMeeting.open_internal(base,identity)
    _,manifest,completed=meeting.read()
    if revision_id is None:
        rows=[row for entry in completed for row in entry["rows"]]
        rows.sort(key=lambda row:(row["start"],row["part"]))
    else:
        rows=meeting.load_revision(revision_id)
    if format=="txt":
        content=format_transcript(rows)
    elif format=="srt":
        content=format_srt(rows)
    elif format=="json":
        content=json.dumps({"schema":1,"segments":rows},ensure_ascii=False,indent=2)+"\n"
    else:
        raise ValueError("Unsupported plaintext transcript format")
    fd,name=tempfile.mkstemp(prefix=".MeetingSplit-plaintext-export-",suffix=".partial",dir=parent)
    temporary=Path(name)
    try:
        data=content.encode("utf-8")
        with os.fdopen(fd,"wb") as output:
            output.write(data)
            output.flush()
            os.fsync(output.fileno())
        if target.exists() or target.is_symlink():
            raise FileExistsError(str(target))
        os.rename(temporary,target)
        return {"path":target,"sha256":hashlib.sha256(data).hexdigest(),
                "segments":len(rows),"plaintext_export":True}
    finally:
        temporary.unlink(missing_ok=True)
