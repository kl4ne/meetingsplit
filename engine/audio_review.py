"""Create a separate listening copy only from explicitly reviewed silence ranges."""
from __future__ import annotations

import json
import math
from pathlib import Path
import tempfile
import uuid

from .audio_options import SILENCE_PLAN, recorded_copies
from .audio_listening import make_listening_copy
from .audio_timeline import normalize_silences
from .control import Cancellation


def review_plan(folder, task=None):
    """Verify the recorded plan; return normalized eligible ranges and source hash."""
    from .job import _read_manifest, _verify_checkpoint
    task=task or Cancellation()
    folder=Path(folder)
    manifest=_read_manifest(folder)
    if manifest.get('status')!='complete':
        raise ValueError('Only completed jobs support listening copies')
    copies=recorded_copies(manifest)
    if SILENCE_PLAN not in copies:
        raise ValueError('No recorded silence review plan')
    path=folder/SILENCE_PLAN
    if path.is_symlink() or not path.is_file() or path.stat().st_size>8*1024**2:
        raise ValueError('Invalid silence review plan file')
    _verify_checkpoint(path,copies[SILENCE_PLAN],task)
    data=json.loads(path.read_text(encoding='utf-8'))
    if (data.get('schema')!=1 or data.get('source_sha256')!=manifest['resume_signature']['source_sha256']
            or data.get('review_required') is not True or data.get('audio_removed') is not False
            or data.get('minimum_silence_seconds')!=2. or data.get('edge_padding_seconds')!=.25):
        raise ValueError('Invalid silence plan receipt')
    duration=data['duration_seconds']
    intervals=normalize_silences(duration,data['detected_silence_ranges'])
    eligible=[(a,b) for a,b in intervals if b-a>=2.]
    return {'source_sha256':data['source_sha256'],'plan_sha256':copies[SILENCE_PLAN],
            'duration_seconds':duration,'intervals':eligible}


def selected_ranges(plan, indices):
    if not isinstance(indices,list) or not indices:
        raise ValueError('Select at least one reviewed silence interval')
    if any(type(i) is not int or not 0<=i<len(plan['intervals']) for i in indices) or len(set(indices))!=len(indices):
        raise ValueError('Invalid selected silence interval')
    return [plan['intervals'][i] for i in sorted(indices)]


def create_reviewed_copy(folder, base, source, indices, expected_plan_hash, progress, cancel=None):
    """Keep original job and ZIP immutable; publish an independent WAV + receipt folder."""
    from .job import _job_lock, _project_folder, _verify_checkpoint, _write_json
    from desktop.storage import validate_local_folder
    task=cancel or Cancellation()
    base=validate_local_folder(Path(base))
    folder=_project_folder(folder,base)
    source=Path(source).expanduser().resolve(strict=True)
    if source.suffix.lower()!='.wav' or not source.is_file():
        raise ValueError('Reviewed listening copy requires the original PCM WAV')
    with _job_lock(folder):
        progress('Verificando plan de silencios',5)
        plan=review_plan(folder,task)
        if plan['plan_sha256']!=expected_plan_hash:
            raise ValueError('Silence review plan changed; review it again')
        ranges=selected_ranges(plan,indices)
        _verify_checkpoint(source,plan['source_sha256'],task)
        # Stage a whole pair; only publish a unique directory once both files exist.
        with tempfile.TemporaryDirectory(prefix='.review-',dir=folder) as temporary:
            staged=Path(temporary)/'ready'
            staged.mkdir()
            progress('Creando copia de escucha revisada',30)
            receipt=make_listening_copy(source,staged/'AUDIO_ESCUCHA.wav',ranges,cancel=task)
            if receipt['source_sha256']!=plan['source_sha256'] or not math.isclose(
                    receipt['original_frames']/receipt['sample_rate'],plan['duration_seconds'],abs_tol=.05,rel_tol=0):
                raise ValueError('Original audio does not match reviewed plan')
            receipt.update(schema=1,plan_sha256=expected_plan_hash,selected_indices=sorted(indices),
                           selected_silence_ranges=ranges,review_required=True,
                           source_job_unchanged=True)
            _write_json(staged/'MAPA_TIEMPO_ESCUCHA.json',receipt)
            task.check()
            result=folder/('ESCUCHA_REVISADA-'+uuid.uuid4().hex)
            if result.exists() or result.is_symlink():
                raise FileExistsError(str(result))
            staged.rename(result)
        progress('Copia de escucha lista',100)
        return result
