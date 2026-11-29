"""Prepare one preselected public AMI excerpt, no model calls.

Reference: official manual NXT segment annotations v1.6.2. AMI Consortium,
CC BY 4.0; Carletta et al., The AMI Meeting Corpus: A Pre-announcement (2005).
The public dataset mirror is revision-pinned; actual input and output hashes
are recorded before any inference. AMI is a known model benchmark.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import wave
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from .speaker_der import score_der

MEETING = 'ES2004a'
START = 120
END = 240
RATE = 16000
REVISION = '722d8891643e1e4dc62cfd0d198fa05a1646c3cc'
MIRROR = 'https://huggingface.co/datasets/FluidInference/ami-corpus-mirror'


def hash_file(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def parse_segments(raw, speaker, start, end):
    if len(raw)>4*1024*1024 or b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper():
        raise ValueError('Unexpected XML content')
    rows=[]
    for el in ET.fromstring(raw).iter():
        if el.tag.rsplit('}',1)[-1]!='segment':
            continue
        a=float(el.attrib['transcriber_start'])
        b=float(el.attrib['transcriber_end'])
        if not math.isfinite(a) or not math.isfinite(b) or not 0<=a<b:
            raise ValueError('Invalid annotation segment')
        a,b=max(a,start),min(b,end)
        if a<b:
            rows.append({'start':round(a-start,8),'end':round(b-start,8),'speaker':speaker})
    return rows


def make_reference(archive, start, end):
    rows=[]
    with ZipFile(archive) as z:
        names={}
        for info in z.infolist():
            match=re.fullmatch(r'(?:[^/]+/)*segments/'+MEETING+r'\.([A-D])\.segments\.xml',info.filename)
            if match:
                label=match.group(1)
                if label in names or info.file_size>4*1024*1024:
                    raise ValueError('Duplicate or oversized AMI segment file')
                names[label]=info
        if set(names)!=set('ABCD'):
            raise ValueError('Expected four AMI participant annotations')
        for label,info in sorted(names.items()):
            rows.extend(parse_segments(z.read(info),label,start,end))
    rows.sort(key=lambda r:(r['start'],r['end'],r['speaker']))
    return rows


def prepare(audio, archive, output):
    output=Path(output)
    output.mkdir(exist_ok=False)
    reference=make_reference(archive,START,END)
    duration=END-START
    score=score_der(reference,reference,duration)
    if score['reference_speakers']<3:
        raise ValueError('Fixed excerpt has fewer than three reference speakers; no automatic reselection')
    with wave.open(str(audio),'rb') as src:
        if (src.getnchannels(),src.getsampwidth(),src.getframerate(),src.getcomptype())!=(1,2,RATE,'NONE'):
            raise ValueError('Expected original mono PCM16 16kHz audio; no implicit resampling')
        if src.getnframes()<END*RATE:
            raise ValueError('Audio too short')
        src.setpos(START*RATE)
        data=src.readframes(duration*RATE)
    if len(data)!=duration*RATE*2:
        raise ValueError('Truncated excerpt')
    wav=output/'fixture.wav'
    with wave.open(str(wav),'wb') as dst:
        dst.setnchannels(1)
        dst.setsampwidth(2)
        dst.setframerate(RATE)
        dst.writeframes(data)
    ref=output/'reference.json'
    ref.write_text(json.dumps({'duration':duration,'intervals':reference},indent=2)+'\n',encoding='utf-8')
    report={'source':MIRROR,'revision':REVISION,'meeting':MEETING,
            'start':START,'end':END,'license':'CC BY 4.0; AMI Consortium / University of Edinburgh',
            'citation':'Carletta et al., The AMI Meeting Corpus: A Pre-announcement, MLMI 2005',
            'reference_scope':'NXT manually annotated segment envelopes, zero collar; English only',
            'source_audio_sha256':hash_file(audio),'annotation_archive_sha256':hash_file(archive),
            'fixture_sha256':hash_file(wav),'reference_sha256':hash_file(ref),
            'reference_speakers':score['reference_speakers'],
            'reference_speaker_seconds':score['reference_speaker_seconds'],
            'reference_turns':len(reference),'model_executed':False,'release_allowed':False}
    (output/'receipt.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('audio')
    p.add_argument('annotations')
    p.add_argument('output')
    a=p.parse_args()
    prepare(a.audio,a.annotations,a.output)
