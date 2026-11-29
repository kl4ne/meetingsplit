"""Verified playback source and timestamp mapping for the initial WAV player.

Only original, local, mono/stereo integer PCM WAV files are accepted. Do not
pretend compressed/container timestamps share the same playback origin.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from pathlib import Path
import wave

from .control import Cancellation


@dataclass(frozen=True)
class PlaybackSource:
    path: Path
    identity: tuple
    duration_ms: int
    source_sha256: str


def verify_playback_source(folder, source, cancel=None):
    from .job import _read_manifest, _source_identity, _sha256, _check_source
    from desktop.storage import validate_local_folder
    task=cancel or Cancellation()
    task.check()
    manifest=_read_manifest(Path(folder))
    if manifest.get('status')!='complete' or manifest.get('transcript_ready') is not True:
        raise ValueError('Playback requires a completed transcript')
    signature=manifest['resume_signature']
    digest=signature['source_sha256']
    if not isinstance(digest,str) or len(digest)!=64 or any(c not in '0123456789abcdef' for c in digest):
        raise ValueError('Original recording digest is missing')
    candidate=Path(source).expanduser()
    if candidate.is_symlink():
        raise ValueError('Choose the original local WAV, not a symbolic link')
    source=candidate.resolve(strict=True)
    validate_local_folder(source.parent)
    if not source.is_file() or source.suffix.lower()!='.wav':
        raise ValueError('Synchronized playback currently requires the original PCM WAV')
    identity=_source_identity(source)
    if signature.get('source_bytes')!=identity[0] or _sha256(source,task)!=digest:
        raise ValueError('Selected audio differs from the original recording')
    with wave.open(str(source),'rb') as reader:
        rate=reader.getframerate()
        frames=reader.getnframes()
        if (reader.getcomptype()!='NONE' or reader.getnchannels() not in (1,2)
                or reader.getsampwidth() not in (1,2,3,4) or rate<=0 or frames<=0):
            raise ValueError('Unsupported PCM WAV format')
        duration=frames/rate
    expected=manifest.get('duration_seconds')
    if (type(expected) not in (float,int) or not math.isfinite(expected)
            or not 0<duration<=14400 or abs(duration-expected)>.05):
        raise ValueError('Original WAV duration differs from the transcript timeline')
    _check_source(source,identity)
    task.check()
    return PlaybackSource(source,identity,round(duration*1000),digest)


def verify_unchanged(source):
    from .job import _check_source
    _check_source(source.path,source.identity)


def segment_position_ms(segment, duration_ms):
    """Translate original PCM WAV seconds to a bounded native player position."""
    if type(duration_ms) is not int or duration_ms<=0:
        raise ValueError('Invalid playback duration')
    start,end=segment.get('start'),segment.get('end')
    if (type(start) not in (int,float) or type(end) not in (int,float)
            or not math.isfinite(start) or not math.isfinite(end)
            or not 0<=start<end or end*1000>duration_ms+50):
        raise ValueError('Segment lies outside original recording')
    position=round(start*1000)
    if position>=duration_ms:
        raise ValueError('Segment starts beyond recording')
    return position
