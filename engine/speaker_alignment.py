"""Pure alignment of existing transcript rows to supplied global speaker intervals.

This module does not detect speakers, load audio, or identify real people.
Inputs use original-recording seconds; labels are opaque recording-local IDs.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from copy import deepcopy
import math

_EPS = 1e-9


def _time(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError('Timestamp must be a finite number')
    try:
        result = float(value)
    except OverflowError as exc:
        raise ValueError('Timestamp out of range') from exc
    if not math.isfinite(result) or result < 0:
        raise ValueError('Timestamp must be finite and nonnegative')
    return result


def _bounds(record):
    start, end = _time(record['start']), _time(record['end'])
    if end <= start:
        raise ValueError('Interval end must exceed start')
    return start, end


def _coverage(start, end, intervals):
    # Sweep clipped interval endpoints. Duplicate fragments for one speaker
    # count once, and simultaneous distinct speakers are tracked separately.
    events = defaultdict(Counter)
    for a, b, label in intervals:
        a, b = max(start, a), min(end, b)
        if b - a <= _EPS:
            continue
        events[a][label] += 1
        events[b][label] -= 1
    active = Counter()
    durations = defaultdict(float)
    covered = overlap = 0.0
    previous = start
    for stamp in sorted(events):
        length = stamp - previous
        if active:
            covered += length
            if len(active) > 1:
                overlap += length
            for label in active:
                durations[label] += length
        for label, delta in events[stamp].items():
            active[label] += delta
            if not active[label]:
                del active[label]
        previous = stamp
    return covered, overlap, durations


def align_speakers(rows, intervals, *, min_coverage=0.8):
    """Return a separate aligned view, without mutating or splitting source rows.

    A single label requires sufficient temporal coverage and no second speaker.
    Mixed sequential speech, simultaneous speech and uncovered rows remain
    explicitly unassigned. Coverage is temporal evidence, not a probability.
    """
    if isinstance(min_coverage, bool) or not isinstance(min_coverage, (int, float)) or not 0 < min_coverage <= 1:
        raise ValueError('Minimum coverage must be in (0, 1]')
    source = list(rows)
    turns = []
    for interval in intervals:
        start, end = _bounds(interval)
        label = interval['speaker']
        if not isinstance(label, str) or not label.strip():
            raise ValueError('Speaker interval needs a nonempty string label')
        turns.append((start, end, label))
    turns.sort()
    # Stable numbering across all clips; the provider must supply globally
    # consistent labels. This does not link independently clustered windows.
    labels = {}
    for _, _, label in turns:
        if label not in labels:
            labels[label] = f'SPEAKER_{len(labels)+1:02d}'
    ordered = []
    for index, row in enumerate(source):
        start, end = _bounds(row)
        if not isinstance(row['text'], str):
            raise ValueError('Transcript text must be a string')
        ordered.append((start, end, index))
    ordered.sort()
    result = [None] * len(source)
    cursor = 0
    active = []
    for start, end, index in ordered:
        while cursor < len(turns) and turns[cursor][0] < end:
            active.append(turns[cursor])
            cursor += 1
        active = [turn for turn in active if turn[1] > start]
        covered, overlap, durations = _coverage(start, end, active)
        length = end - start
        fraction = min(1.0, covered / length)
        candidates = sorted(durations, key=lambda label: (-durations[label], labels[label]))
        assigned = None
        if not candidates:
            status = 'unknown'
        elif overlap > _EPS:
            status = 'overlap'
        elif len(candidates) > 1:
            status = 'mixed'
        elif fraction + _EPS < min_coverage:
            status = 'partial'
        else:
            status = 'assigned'
            assigned = labels[candidates[0]]
        result[index] = {
            'source_index': index,
            'row': deepcopy(source[index]),
            'speaker': assigned,
            'status': status,
            'coverage': fraction,
            'overlap': min(1.0, overlap / length),
            'candidates': [
                {'speaker': labels[label], 'coverage': min(1.0, durations[label] / length)}
                for label in candidates
            ],
        }
    return {'schema': 1, 'method': 'supplied-global-interval-alignment',
            'min_coverage': min_coverage, 'speaker_count': len(labels), 'rows': result}
