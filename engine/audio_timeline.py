"""Independent planning for optional audio copies, with original time coordinates."""
from __future__ import annotations

from dataclasses import dataclass
import math

from .planning import Clip, plan_clips


def _number(value, name):
    if isinstance(value, bool) or not isinstance(value,(int,float)) or not math.isfinite(value):
        raise ValueError('Invalid '+name)
    return float(value)


def normalize_silences(duration, ranges):
    """Sort and merge overlapping silence intervals clipped to the recording."""
    duration = _number(duration,'duration')
    if duration<=0 or duration>86400:
        raise ValueError('Invalid duration')
    valid=[]
    for a,b in ranges:
        a,b=_number(a,'silence start'),_number(b,'silence end')
        if b<a:
            raise ValueError('Reversed silence interval')
        a,b=max(0,a),min(duration,b)
        if b>a:
            valid.append((a,b))
    merged=[]
    for a,b in sorted(valid):
        if merged and a<=merged[-1][1]:
            merged[-1]=(merged[-1][0],max(b,merged[-1][1]))
        else:
            merged.append((a,b))
    return merged


def flexible_clips(duration, *, target_seconds, maximum_seconds, overlap_seconds=12,
                   mode='silence', silence_ranges=()):
    """Plan core clips with an explicit maximum total exported duration.

    Fixed mode ignores silence; silence mode uses the established planner.
    Existing production planner and defaults are untouched.
    """
    duration=_number(duration,'duration')
    maximum=_number(maximum_seconds,'maximum')
    target=_number(target_seconds,'target')
    overlap=_number(overlap_seconds,'overlap')
    if not 0<duration<=86400 or not 0<=overlap<=90:
        raise ValueError('Invalid duration or overlap')
    max_core=maximum-2*overlap
    if not 30<=target<=max_core or maximum>3600:
        raise ValueError('Invalid target or total export limit')
    if mode=='silence':
        clips=plan_clips(duration,normalize_silences(duration,silence_ranges),
                         target_seconds=target,max_seconds=max_core,overlap_seconds=overlap)
    elif mode=='fixed':
        clips=[]
        start=0.0
        while start<duration:
            end=min(duration,start+target)
            clips.append(Clip(len(clips)+1,start,end,max(0,start-overlap),min(duration,end+overlap)))
            start=end
    else:
        raise ValueError('Unknown split mode')
    if any(c.export_end-c.export_start>maximum+1e-7 for c in clips):
        raise ValueError('Export length exceeds limit')
    return clips


@dataclass(frozen=True)
class RetainedInterval:
    original_start: float
    original_end: float
    copy_start: float
    copy_end: float


def silence_edit_map(duration, silence_ranges, *, minimum_silence=2.0, edge_padding=.25):
    """Plan a derived listening copy; no actual audio deletion or production use.

    Keep a little context at both ends of each sufficiently long silence.
    Preserve one original-time mapping row per contiguous retained interval.
    """
    duration=_number(duration,'duration')
    minimum=_number(minimum_silence,'minimum silence')
    padding=_number(edge_padding,'edge padding')
    if not 0<duration<=86400 or minimum<=0 or padding<0 or 2*padding>=minimum:
        raise ValueError('Invalid silence edit settings')
    cuts=[]
    for a,b in normalize_silences(duration,silence_ranges):
        if b-a>=minimum:
            cuts.append((a+padding,b-padding))
    kept=[]
    source_pos=copy_pos=0.0
    for a,b in cuts+[(duration,duration)]:
        if a>source_pos:
            length=a-source_pos
            kept.append(RetainedInterval(source_pos,a,copy_pos,copy_pos+length))
            copy_pos+=length
        source_pos=b
    if not kept:
        raise ValueError('Silence edit would remove all audio')
    return kept


def copy_to_original(intervals, start, end):
    """Return separate original spans; never interpolate across deleted gaps."""
    start,end=_number(start,'copy start'),_number(end,'copy end')
    if not intervals or not 0<=start<end<=intervals[-1].copy_end:
        raise ValueError('Invalid copy interval')
    result=[]
    for item in intervals:
        a,b=max(start,item.copy_start),min(end,item.copy_end)
        if b>a:
            result.append((item.original_start+a-item.copy_start,
                           item.original_start+b-item.copy_start))
    return result
