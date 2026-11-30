"""Offline QA-only evaluation of an already-produced speaker annotation.

No model imports, audio processing or network. Metrics use the independent
reference and overlap-aware hypothesis; exclusive output is not scored.
"""
import math
from .speaker_der import score_der

DER_MAX = 0.20
CPU_RTF_MAX = 1.0
PEAK_RAM_MAX = 2 * 1024**3


def evaluate(reference, hypothesis, *, duration, process_seconds, peak_ram_bytes):
    if (isinstance(process_seconds, bool) or not isinstance(process_seconds, (int,float))
            or not math.isfinite(process_seconds) or process_seconds <= 0):
        raise ValueError('Invalid measured processing time')
    if type(peak_ram_bytes) is not int or peak_ram_bytes <= 0:
        raise ValueError('Invalid measured peak RAM')
    score = score_der(reference, hypothesis['overlap_aware'], duration)
    if hypothesis['duration_seconds'] != duration:
        raise ValueError('Reference and hypothesis duration differ')
    if hypothesis['speaker_count'] != score['hypothesis_speakers']:
        raise ValueError('Hypothesis speaker count differs from annotation')
    rtf = process_seconds / duration
    checks = {
        'der': score['der'] <= DER_MAX,
        'speaker_count': score['reference_speakers'] == score['hypothesis_speakers'],
        'cpu_rtf': rtf <= CPU_RTF_MAX,
        'peak_ram': peak_ram_bytes <= PEAK_RAM_MAX,
    }
    return {'score': {k:v for k,v in score.items() if k!='mapping'},
            'rtf':rtf, 'peak_ram_bytes':peak_ram_bytes,
            'checks':checks, 'provisional_gate_pass':all(checks.values()),
            'release_allowed':False, 'legal_clearance':False,
            'scope':'single CPU fixture; independent overlap-aware zero-collar DER'}
