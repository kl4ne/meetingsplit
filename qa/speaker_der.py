"""QA-only overlap-aware DER, zero collar, global optimal speaker mapping.

No audio/model imports. Inputs are independently annotated reference and
hypothesis intervals in recording seconds, not transcript rows.
"""
from collections import Counter, defaultdict
from functools import lru_cache
import math


def score_der(reference, hypothesis, duration):
    if isinstance(duration, bool) or not isinstance(duration, (int, float)) or not math.isfinite(duration) or duration <= 0:
        raise ValueError('Invalid recording duration')
    events = defaultdict(list)
    labels = [set(), set()]
    for side, turns in enumerate((reference, hypothesis)):
        for turn in turns:
            a, b, label = turn['start'], turn['end'], turn['speaker']
            if (any(isinstance(t, bool) or not isinstance(t, (int, float)) or not math.isfinite(t) for t in (a,b))
                    or not 0 <= a < b <= duration
                    or not isinstance(label, str) or not label.strip()):
                raise ValueError('Invalid speaker interval')
            labels[side].add(label)
            events[a].append((side, label, 1))
            events[b].append((side, label, -1))
    if max(map(len, labels)) > 12:
        raise ValueError('QA scorer supports at most 12 distinct labels per side')
    active = [Counter(), Counter()]
    matrix = Counter()
    previous = 0.0
    ref_time = missed = false_alarm = matched_capacity = 0.0
    for stamp in sorted(set(events) | {duration}):
        delta = stamp - previous
        nr, nh = map(len, active)
        ref_time += nr * delta
        missed += max(0, nr-nh) * delta
        false_alarm += max(0, nh-nr) * delta
        matched_capacity += min(nr,nh) * delta
        for ref in active[0]:
            for hyp in active[1]:
                matrix[ref,hyp] += delta
        for side, label, increment in events[stamp]:
            active[side][label] += increment
            if not active[side][label]:
                del active[side][label]
        previous = stamp
    if ref_time <= 0:
        raise ValueError('DER undefined without reference speaker time')
    refs, hyps = map(sorted, labels)

    @lru_cache(None)
    def best(i, used):
        if i == len(refs):
            return 0.0, ()
        score, pairs = best(i+1, used)
        for j,hyp in enumerate(hyps):
            if used & (1<<j) or not matrix[refs[i], hyp]:
                continue
            rest, tail = best(i+1, used | (1<<j))
            candidate = matrix[refs[i],hyp] + rest
            if candidate > score:
                score, pairs = candidate, ((refs[i], hyp),) + tail
        return score, pairs

    correct, pairs = best(0,0)
    confusion = max(0.0, matched_capacity-correct)
    return {'reference_speaker_seconds': ref_time,
            'missed_seconds': missed, 'false_alarm_seconds': false_alarm,
            'confusion_seconds': confusion,
            'der': (missed+false_alarm+confusion)/ref_time,
            'reference_speakers': len(refs), 'hypothesis_speakers': len(hyps),
            'mapping': dict(pairs)}
