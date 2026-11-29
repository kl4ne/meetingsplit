"""Optional derived listening WAV with sample-exact original-time mapping.

Only PCM WAV input is supported by this prototype; the production source and
transcription paths remain unchanged. No automatic detection or deletion.
"""
from __future__ import annotations

import math
import os
from pathlib import Path
import shutil
import tempfile
import wave

from .audio_quality import _digest
from .audio_timeline import silence_edit_map
from .control import Cancellation


def make_listening_copy(source: Path, destination: Path, silence_ranges, *,
                        minimum_silence=2., edge_padding=.25, cancel=None):
    """Copy retained PCM sample frames, never overwrite an existing file."""
    task = cancel or Cancellation()
    source, destination = Path(source), Path(destination)
    if destination.suffix.lower() != '.wav':
        raise ValueError('Listening copy must be WAV')
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(str(destination))
    if source.resolve() == destination.resolve():
        raise ValueError('Source and destination must differ')
    if not destination.parent.is_dir():
        raise ValueError('Destination folder must exist')
    task.check()
    source_hash = _digest(source, task)
    with tempfile.TemporaryDirectory(prefix='.listening-', dir=destination.parent) as tmp:
        final = Path(tmp)/'listening.wav'
        with wave.open(str(source),'rb') as reader:
            rate, frames = reader.getframerate(), reader.getnframes()
            channels, width = reader.getnchannels(), reader.getsampwidth()
            if not rate or not frames or channels not in (1,2) or reader.getcomptype()!='NONE':
                raise ValueError('Nonempty mono or stereo PCM WAV required')
            plan = silence_edit_map(frames/rate, silence_ranges,
                                    minimum_silence=minimum_silence, edge_padding=edge_padding)
            # Round retained intervals outward, so quantization never cuts extra audio.
            spans = []
            for item in plan:
                a = max(0, math.floor(item.original_start*rate + 1e-8))
                b = min(frames, math.ceil(item.original_end*rate - 1e-8))
                if b<=a:
                    continue
                if spans and a<=spans[-1][1]:
                    spans[-1]=(spans[-1][0],max(b,spans[-1][1]))
                else:
                    spans.append((a,b))
            retained = sum(b-a for a,b in spans)
            if not 0<retained<=frames:
                raise ValueError('Invalid retained frames')
            if retained*channels*width > 0xffffffff - 65536:
                raise ValueError('Listening copy exceeds standard WAV size limit')
            if shutil.disk_usage(destination.parent).free < retained*channels*width+16*1024**2:
                raise OSError('Insufficient free disk space for listening copy')
            mapping=[]
            cursor=0
            with wave.open(str(final),'wb') as writer:
                writer.setnchannels(channels)
                writer.setsampwidth(width)
                writer.setframerate(rate)
                for a,b in spans:
                    reader.setpos(a)
                    left=b-a
                    while left:
                        task.check()
                        count=min(left,65536)
                        data=reader.readframes(count)
                        if len(data)!=count*channels*width:
                            raise ValueError('Truncated source WAV')
                        writer.writeframesraw(data)
                        left-=count
                    mapping.append({'original_start_frame':a,'original_end_frame':b,
                                    'copy_start_frame':cursor,'copy_end_frame':cursor+b-a})
                    cursor+=b-a
        with wave.open(str(final),'rb') as result:
            if (result.getnframes(),result.getframerate(),result.getnchannels(),result.getsampwidth()) != (retained,rate,channels,width):
                raise ValueError('Listening copy format mismatch')
        output_hash=_digest(final,task)
        if _digest(source,task)!=source_hash:
            raise ValueError('Source changed during listening copy')
        task.check()
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(str(destination))
        if os.name=='nt':
            final.rename(destination)
        else:
            os.link(final,destination)
        return {'source_sha256':source_hash,'output_sha256':output_hash,
                'sample_rate':rate,'channels':channels,'sample_width':width,
                'original_frames':frames,'retained_frames':retained,
                'removed_frames':frames-retained,'intervals':mapping,
                'timeline':'derived-listening-copy-only; not valid for original transcript offsets'}
