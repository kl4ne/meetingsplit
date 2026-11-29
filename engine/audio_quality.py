"""Optional audio-quality experiments, separate from the production job.

All outputs are new PCM WAV copies. Never replace a source or change the
existing split/transcribe defaults. Duration and channel count are checked.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import tempfile

from .audio import _run, bundled_exe
from .control import Cancellation


@dataclass(frozen=True)
class AudioInfo:
    duration: float
    sample_rate: int
    channels: int
    channel_layout: str | None


def inspect_audio(path: Path, cancel=None) -> AudioInfo:
    data = json.loads(_run([bundled_exe('ffprobe'), '-v', 'error',
        '-select_streams', 'a:0', '-show_entries',
        'stream=duration,sample_rate,channels,channel_layout:format=duration',
        '-of', 'json', str(path)], timeout=75, cancel=cancel).stdout)
    streams = data.get('streams', [])
    if not streams:
        raise ValueError('No audio stream')
    stream = streams[0]
    raw = stream.get('duration')
    if raw in (None, 'N/A'):
        raw = data.get('format', {}).get('duration')
    duration = float(raw)
    rate, channels = int(stream['sample_rate']), int(stream['channels'])
    if not math.isfinite(duration) or not 0 < duration <= 86400 or rate <= 0 or channels <= 0:
        raise ValueError('Invalid audio metadata')
    return AudioInfo(duration, rate, channels, stream.get('channel_layout'))


def _digest(path, task):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        while chunk := stream.read(1024*1024):
            task.check()
            h.update(chunk)
    return h.hexdigest()


def _bounded(value, low, high, name):
    if isinstance(value, bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError('Invalid '+name)
    return float(value)


def peak_db(path: Path, cancel=None) -> float:
    """FFmpeg volumedetect sample peak in dBFS (16-bit analysis, not true peak/LUFS)."""
    result = _run([bundled_exe('ffmpeg'),'-hide_banner','-nostdin','-i',str(path),
                   '-map','0:a:0','-vn','-af','volumedetect','-f','null',
                   'NUL' if os.name=='nt' else '/dev/null'],cancel=cancel)
    match = re.search(r'max_volume:\s*(-?\d+(?:\.\d+)?)\s*dB',result.stderr)
    if not match:
        raise ValueError('No peak measurement')
    peak = float(match.group(1))
    if not math.isfinite(peak) or peak>0:
        raise ValueError('Invalid peak measurement')
    return peak


def normalization_gain(measured, target=-3.0, max_boost=12.0):
    target = _bounded(target,-18,-1,'peak target')
    max_boost = _bounded(max_boost,0,18,'maximum boost')
    measured = _bounded(measured,-100,0,'measured peak')
    # Near-digital silence is not speech; do not amplify it.
    if measured <= -90:
        return 0.0
    return min(max_boost,target-measured)


def _encode(source, output, filters, task):
    command = [bundled_exe('ffmpeg'),'-hide_banner','-nostdin','-y','-i',str(source),
               '-map','0:a:0','-vn','-sn','-dn']
    if filters:
        command += ['-af',','.join(filters)]
    # Preserve source channel count and sampling rate; never downmix.
    command += ['-map_metadata','-1','-c:a','pcm_s24le','-f','wav',str(output)]
    _run(command,cancel=task)


def make_quality_copy(source: Path, destination: Path, *, normalize=False,
                      noise_reduction_db=0, target_peak_db=-3.0,
                      max_boost_db=12.0, cancel: Cancellation|None=None):
    """Create optional full-length PCM copy; does not remove silence.

    Denoising uses FFmpeg afftdn, then optional global measured peak gain.
    No automatic voice-quality claim. Original and destination are distinct.
    """
    task = cancel or Cancellation()
    source, destination = Path(source), Path(destination)
    if type(normalize) is not bool:
        raise ValueError('normalize must be boolean')
    reduction = _bounded(noise_reduction_db,0,24,'noise reduction')
    target = _bounded(target_peak_db,-18,-1,'peak target')
    boost = _bounded(max_boost_db,0,18,'maximum boost')
    if not normalize and reduction==0:
        raise ValueError('Select at least one optional treatment')
    if destination.suffix.lower()!='.wav':
        raise ValueError('Quality copy must be WAV')
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(str(destination))
    if source.resolve()==destination.resolve():
        raise ValueError('Source and destination must differ')
    if not destination.parent.is_dir():
        raise ValueError('Destination folder must exist')
    task.check()
    original = inspect_audio(source,task)
    # PCM storage estimate includes one intermediate and final when both enabled.
    estimated = math.ceil(original.duration*original.sample_rate*original.channels*3)
    # Standard RIFF WAV uses 32-bit chunk sizes; do not publish a truncated
    # large PCM copy. RF64 support is a separate compatibility decision.
    if estimated > 0xffffffff - 65536:
        raise ValueError('Quality copy exceeds standard WAV size limit')
    passes = 2 if normalize and reduction else 1
    if shutil.disk_usage(destination.parent).free < estimated*passes+16*1024**2:
        raise OSError('Insufficient free disk space for quality copy')
    initial_hash = _digest(source,task)
    with tempfile.TemporaryDirectory(prefix='.quality-',dir=destination.parent) as root:
        root = Path(root)
        working = source
        if reduction:
            working = root/'denoised.wav'
            _encode(source,working,[f'afftdn=nr={reduction:g}:nf=-50'],task)
        gain = None
        measured = None
        if normalize:
            measured = peak_db(working,task)
            gain = normalization_gain(measured,target,boost)
            final = root/'final.wav'
            _encode(working,final,[f'volume={gain:.4f}dB'],task)
        else:
            final = working
        info = inspect_audio(final,task)
        if info.channels != original.channels or info.sample_rate != original.sample_rate:
            raise ValueError('Audio format changed during treatment')
        if original.channel_layout and info.channel_layout and original.channel_layout!=info.channel_layout:
            raise ValueError('Audio channel layout changed during treatment')
        if abs(info.duration-original.duration)>max(.05,1/original.sample_rate):
            raise ValueError('Quality copy duration differs from source')
        output_peak = peak_db(final,task)
        if normalize and measured > -90 and output_peak > target + .2:
            raise ValueError('Quality copy exceeds requested sample peak')
        result_hash = _digest(final,task)
        if _digest(source,task)!=initial_hash:
            raise ValueError('Source changed during treatment')
        task.check()
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(str(destination))
        # No overwrite on Windows. POSIX uses a same-filesystem hard link
        # to publish without a check/rename race.
        if os.name=='nt':
            final.rename(destination)
        else:
            os.link(final,destination)
        return {'source_sha256':initial_hash,'output_sha256':result_hash,
                'duration':info.duration,'sample_rate':info.sample_rate,
                'channels':info.channels,'noise_reduction_db':reduction,
                'measured_peak_db':measured,'gain_db':gain,
                'output_peak_db':output_peak,'timeline':'original-duration; no silence removed'}
