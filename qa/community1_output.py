"""QA-only adapter for Community-1 outputs; no model import or download.

Use the overlap-aware annotation for scoring; exclusive turns are separate
alignment evidence, never a substitute for overlap-aware DER.
"""
import math


def _turns(annotation, duration, *, exclusive=False):
    if (isinstance(duration, bool) or not isinstance(duration, (int, float))
            or not math.isfinite(duration) or duration <= 0):
        raise ValueError('Invalid recording duration')
    rows = []
    labels = {}
    for segment, _, label in annotation.itertracks(yield_label=True):
        start, end = segment.start, segment.end
        if (any(isinstance(x, bool) or not isinstance(x, (int, float))
                or not math.isfinite(x) for x in (start, end))
                or not 0 <= start < end <= duration):
            raise ValueError('Invalid diarization interval')
        if not isinstance(label, str) or not label.strip():
            raise ValueError('Invalid anonymous speaker label')
        labels.setdefault(label, f'Speaker {len(labels)+1}')
        rows.append({'start':float(start),'end':float(end),'speaker':label})
    rows.sort(key=lambda r:(r['start'],r['end'],r['speaker']))
    if exclusive and any(b['start'] < a['end'] for a,b in zip(rows,rows[1:])):
        raise ValueError('Exclusive diarization contains overlapping turns')
    return rows


def normalize_output(output, duration):
    regular = _turns(output.speaker_diarization, duration)
    exclusive = _turns(output.exclusive_speaker_diarization, duration, exclusive=True)
    labels = {}
    for row in regular:
        label = row['speaker']
        labels.setdefault(label, f'Speaker {len(labels)+1}')
    if any(row['speaker'] not in labels for row in exclusive):
        raise ValueError('Exclusive annotation contains an unknown speaker')
    for row in regular + exclusive:
        row['speaker'] = labels[row['speaker']]
    return {'overlap_aware':regular,'exclusive':exclusive,
            'speaker_count':len(labels),'duration_seconds':float(duration)}
