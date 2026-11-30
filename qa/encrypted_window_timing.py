"""QA-only exact sample-clock windows and existing midpoint ownership parity.

Physical encrypted fragments are independent from logical inference windows.
The QA window cap is 60 s, intentionally not the production 10-minute clip plan.
"""
from __future__ import annotations
from dataclasses import dataclass
import math

from engine.planning import Clip, plan_clips

RATE = 16000
MAX_WINDOW = 60 * RATE


@dataclass(frozen=True)
class Window:
    number: int
    core_start: int
    core_end: int
    export_start: int
    export_end: int

    def as_clip(self):
        return Clip(self.number, self.core_start/RATE, self.core_end/RATE,
                    self.export_start/RATE, self.export_end/RATE)


def plan_windows(samples, silences=(), *, target=36, maximum=40, overlap=10):
    if type(samples) is not int or samples <= 0:
        raise ValueError("Positive sample count required")
    if not all(type(x) is int for x in (target, maximum, overlap)):
        raise ValueError("Whole-second QA settings required")
    if not 30 <= target <= maximum or not 0 <= overlap or maximum+2*overlap > 60:
        raise ValueError("Window exceeds QA bound")
    for a,b in silences:
        if not all(math.isfinite(x) for x in (a,b)) or not 0 <= a < b <= samples/RATE:
            raise ValueError("Invalid silence")
    clips = plan_clips(samples/RATE, list(silences), target, maximum, overlap)
    boundaries = [0, *(round(c.core_end*RATE) for c in clips[:-1]), samples]
    windows = []
    for index,(left,right) in enumerate(zip(boundaries,boundaries[1:]),1):
        start, end = max(0,left-overlap*RATE), min(samples,right+overlap*RATE)
        if not left < right or right-left > maximum*RATE or end-start > MAX_WINDOW:
            raise ValueError("Invalid sample-clock window")
        windows.append(Window(index,left,right,start,end))
    return windows


def read_window(reader, window):
    result = reader.read_samples(window.export_start, window.export_end)
    if not isinstance(result, bytes) or len(result) != 2*(window.export_end-window.export_start):
        raise ValueError("Incomplete authenticated window")
    return result


def owned_rows(segments, window):
    """Match engine.transcription.transcribe_clip midpoint and clamping policy.

    Input timestamps are seconds relative to the exact PCM export window.
    No new semantic deduplication heuristic or speech recognition is asserted.
    """
    clip = window.as_clip()
    from engine.planning import assign_text_to_core
    def bounds(start,end):
        start,end = clip.export_start+float(start),clip.export_start+float(end)
        if not math.isfinite(start) or not math.isfinite(end):
            return None
        start,end = max(clip.export_start,start),min(clip.export_end,end)
        return (start,end) if start<end else None
    rows = []
    for seg in segments:
        words = getattr(seg,"words",None) or []
        if words:
            chosen = []
            for word in words:
                times = bounds(word.start,word.end)
                if times and assign_text_to_core(*times,clip.core_start,clip.core_end):
                    chosen.append((times,word.word))
            if not chosen:
                continue
            text = "".join(word for _,word in chosen).strip()
            start = min(t[0] for t,_ in chosen)
            end = max(t[1] for t,_ in chosen)
        else:
            times = bounds(seg.start,seg.end)
            if not times or not assign_text_to_core(*times,clip.core_start,clip.core_end):
                continue
            start,end = times
            text = seg.text.strip()
        if text:
            rows.append({"start":round(start,6),"end":round(end,6),"text":text,"part":clip.number})
    return rows
