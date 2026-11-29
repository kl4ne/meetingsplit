"""Explicit optional audio outputs and their manifest contract.

Processed audio is an additional listening/inspection copy, not the input to
Whisper. A silence map is a review proposal, never automatic deletion.
"""
from dataclasses import asdict
import math

from .audio_quality import make_quality_copy
from .audio_timeline import silence_edit_map

QUALITY = 'AUDIO_MEJORADO.wav'
SILENCE_PLAN = 'PLAN_REVISION_SILENCIOS.json'
NAMES = frozenset((QUALITY,SILENCE_PLAN))


def optional_settings(config):
    mode=config.get('split_mode','silence')
    if mode not in ('silence','fixed'):
        raise ValueError('Invalid split mode')
    result={}
    if mode=='fixed':
        result['split_mode']=mode
    for key in ('normalize_audio','silence_review'):
        value=config.get(key,False)
        if type(value) is not bool:
            raise ValueError('Invalid '+key)
        if value:
            result[key]=True
    reduction=config.get('noise_reduction_db',0)
    # Browser select sends a decimal string; do not accept arbitrary expressions.
    if isinstance(reduction,str) and reduction in ('0','6','12'):
        reduction=int(reduction)
    if isinstance(reduction,bool) or not isinstance(reduction,(int,float)) or not math.isfinite(reduction) or reduction not in (0,6,12):
        raise ValueError('Invalid noise reduction option')
    if reduction:
        result['noise_reduction_db']=int(reduction)
    return result


def expected_names(settings):
    names=set()
    if settings.get('normalize_audio') or settings.get('noise_reduction_db'):
        names.add(QUALITY)
    if settings.get('silence_review'):
        names.add(SILENCE_PLAN)
    return names


def recorded_copies(manifest):
    settings=manifest['resume_signature']['settings']
    expected=expected_names(settings)
    copies=manifest.get('audio_copies',{})
    if not isinstance(copies,dict) or not set(copies)<=expected:
        raise ValueError('Invalid recorded audio copies')
    result={}
    for name,receipt in copies.items():
        if not isinstance(receipt,dict) or receipt.get('source_sha256')!=manifest['resume_signature']['source_sha256']:
            raise ValueError('Invalid audio copy source receipt')
        digest=receipt.get('output_sha256')
        if not isinstance(digest,str) or len(digest)!=64 or any(c not in '0123456789abcdef' for c in digest):
            raise ValueError('Invalid audio copy digest')
        result[name]=digest
    return result


def prepare_optional_outputs(source, folder, manifest, duration, silences, task,
                             progress, *, persist, verify, digest, quarantine, resume):
    settings=manifest['resume_signature']['settings']
    names=expected_names(settings)
    saved=recorded_copies(manifest)
    if not names:
        return
    copies=manifest.setdefault('audio_copies',{})
    for name in sorted(names):
        task.check()
        path=folder/name
        if name in saved:
            verify(path,saved[name],task)
            continue
        if path.exists() or path.is_symlink():
            if not resume:
                raise FileExistsError(str(path))
            # Preserve an unrecorded output left by interruption, never adopt it.
            quarantine(path)
        if name==QUALITY:
            progress('Creando copia de audio mejorado',12)
            receipt=make_quality_copy(source,path,normalize=settings.get('normalize_audio',False),
                       noise_reduction_db=settings.get('noise_reduction_db',0),cancel=task)
        else:
            progress('Preparando revisión de silencios',12)
            plan=silence_edit_map(duration,silences,minimum_silence=2.,edge_padding=.25)
            data={'schema':1,'source_sha256':manifest['resume_signature']['source_sha256'],
                  'duration_seconds':duration,'minimum_silence_seconds':2.,
                  'edge_padding_seconds':.25,
                  'retained_intervals':[asdict(item) for item in plan],
                  'proposed_duration_seconds':plan[-1].copy_end,
                  'detector_threshold_db':-35,'detected_silence_ranges':silences,
                  'proposed_removed_seconds':max(0.,duration-plan[-1].copy_end),
                  'review_required':True,'audio_removed':False,
                  'warning':'Quiet speech may be included in detected silence. Review every interval before creating a shorter listening copy.'}
            persist(path,data)
            receipt={'source_sha256':data['source_sha256'],'output_sha256':digest(path,task),
                     'review_required':True}
        if receipt.get('source_sha256')!=manifest['resume_signature']['source_sha256']:
            raise ValueError('Audio copy source changed')
        copies[name]=receipt
        persist(folder/'manifest.json',manifest)
