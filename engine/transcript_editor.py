"""Manual transcript corrections, isolated from original meeting evidence."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import tempfile
import uuid

from .control import Cancellation
from .output import format_srt
from .transcription import format_transcript, format_plain_transcript

AGGREGATE = 'TRANSCRIPCION_MARCAS_TIEMPO.json'


def _read_checked(path, expected=None):
    if path.is_symlink() or not path.is_file():
        raise ValueError('Missing or unsafe transcript: '+path.name)
    raw=path.read_bytes()
    digest=hashlib.sha256(raw).hexdigest()
    if expected is not None and digest!=expected:
        raise ValueError('Transcript checkpoint integrity failed: '+path.name)
    return json.loads(raw.decode('utf-8')),digest


def _validate_row(row, part):
    if not isinstance(row,dict) or type(row.get('part')) is not int or row['part']!=part:
        raise ValueError('Invalid transcript segment part')
    start,end=row.get('start'),row.get('end')
    if (type(start) not in (int,float) or type(end) not in (int,float)
            or not math.isfinite(start) or not math.isfinite(end) or not 0<=start<end):
        raise ValueError('Invalid transcript timestamps')
    if not isinstance(row.get('text'),str) or not row['text'].strip():
        raise ValueError('Invalid transcript text')


def load_editor_snapshot(folder, cancel=None):
    """Reconcile aggregate against recorded per-part SHA-256 checkpoints."""
    from .job import _read_manifest
    task=cancel or Cancellation()
    folder=Path(folder)
    task.check()
    manifest=_read_manifest(folder)
    if manifest.get('status')!='complete' or not manifest.get('transcript_ready'):
        raise ValueError('A completed transcription is required')
    settings=manifest['resume_signature']['settings']
    if settings.get('action') not in ('both','transcribe'):
        raise ValueError('No transcription in this meeting')
    checkpoints=manifest.get('checkpoints')
    clips=manifest.get('clips')
    if not isinstance(checkpoints,dict) or not isinstance(clips,list) or not clips:
        raise ValueError('Missing verified transcript checkpoints')
    numbers=[]
    for clip in clips:
        number=clip.get('number')
        if type(number) is not int or number<=0 or number in numbers:
            raise ValueError('Invalid clip numbering')
        numbers.append(number)
    if set(checkpoints)!={str(n) for n in numbers}:
        raise ValueError('Incomplete transcript checkpoints')
    rows=[]
    for number in numbers:
        task.check()
        digest=checkpoints[str(number)]
        if not isinstance(digest,str) or len(digest)!=64:
            raise ValueError('Invalid checkpoint digest')
        data,_=_read_checked(folder/f'transcripcion_parte_{number:02}.json',digest)
        segments=data.get('segments')
        if not isinstance(segments,list):
            raise ValueError('Invalid checkpoint segments')
        for row in segments:
            _validate_row(row,number)
            rows.append(row)
    rows.sort(key=lambda row:row['start'])
    aggregate,digest=_read_checked(folder/AGGREGATE)
    if aggregate.get('segments')!=rows or manifest.get('transcription_segments')!=len(rows):
        raise ValueError('Aggregate transcript differs from verified checkpoints')
    task.check()
    return {'schema':1,'source_transcript_sha256':digest,'segments':rows}


def apply_manual_edits(rows, edits):
    """Only text may change; exact timestamps, part numbers and order remain."""
    if not isinstance(edits,list) or not edits:
        raise ValueError('No corrections selected')
    updated=[dict(row) for row in rows]
    changed=[]
    seen=set()
    for edit in edits:
        if not isinstance(edit,dict) or set(edit)!={'index','text'}:
            raise ValueError('Invalid correction fields')
        index,text=edit['index'],edit['text']
        if type(index) is not int or not 0<=index<len(rows) or index in seen:
            raise ValueError('Invalid or duplicate correction index')
        seen.add(index)
        if (not isinstance(text,str) or not text.strip() or len(text)>20000
                or any(c in text for c in ('\r','\n','\0'))):
            raise ValueError('Correction must be one nonempty line')
        if text!=rows[index]['text']:
            updated[index]['text']=text
            changed.append(index)
    if not changed:
        raise ValueError('No text changed')
    return updated,sorted(changed)


def save_manual_revision(folder, base, edits, expected_transcript_hash, progress, cancel=None):
    """Publish a separate revision directory, never overwrite original files."""
    from .job import _job_lock, _project_folder, _write_text, _write_json, _sha256
    from desktop.storage import validate_local_folder
    task=cancel or Cancellation()
    base=validate_local_folder(Path(base))
    folder=_project_folder(folder,base)
    with _job_lock(folder):
        progress('Verificando transcripción original',10)
        snapshot=load_editor_snapshot(folder,task)
        if snapshot['source_transcript_sha256']!=expected_transcript_hash:
            raise ValueError('Transcript changed; reopen the editor')
        rows,changed=apply_manual_edits(snapshot['segments'],edits)
        with tempfile.TemporaryDirectory(prefix='.revision-',dir=folder) as temp:
            staged=Path(temp)/'ready'
            staged.mkdir()
            progress('Guardando revisión manual',60)
            outputs={
                'TRANSCRIPCION_EDITADA_CON_MARCAS.txt':format_transcript(rows),
                'TRANSCRIPCION_EDITADA_SIN_MARCAS.txt':format_plain_transcript(rows),
                'TRANSCRIPCION_EDITADA.srt':format_srt(rows)}
            for name,text in outputs.items():
                task.check()
                _write_text(staged/name,text)
            json_name='TRANSCRIPCION_EDITADA.json'
            _write_json(staged/json_name,{'segments':rows})
            hashes={name:_sha256(staged/name,task) for name in (*outputs,json_name)}
            _write_json(staged/'REVISION_MANUAL.json',{
                'schema':1,'source_transcript_sha256':expected_transcript_hash,
                'changed_indices':changed,'segment_count':len(rows),
                'output_sha256':hashes,'timestamps_unchanged':True,
                'original_job_unchanged':True,'manual_review_required':True})
            task.check()
            # Detect changed checkpoint/aggregate during editing before publication.
            current=load_editor_snapshot(folder,task)
            if current!=snapshot:
                raise ValueError('Original transcript changed during revision')
            task.check()
            result=folder/('REVISION_TRANSCRIPCION-'+uuid.uuid4().hex)
            if result.exists() or result.is_symlink():
                raise FileExistsError(str(result))
            staged.rename(result)
        progress('Revisión manual guardada',100)
        return result
