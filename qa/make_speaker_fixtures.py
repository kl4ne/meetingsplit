"""QA only: generate two deterministic scheduled synthetic speech fixtures.
Requires local eSpeak and FFmpeg. No download, model or private recordings.
The reference is the scheduled trimmed speech-clip envelope, not phoneme truth.
"""
import argparse
from array import array
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave

RATE = 16000
VOICES = {'A': 'en-us+m3', 'B': 'en-us+f3', 'C': 'es+m4', 'D': 'es+f2'}
# Each entry: speaker, delay from previous clip end in seconds, text.
# Negative delay creates intentional simultaneous speech.
SCHEDULES = {
    'sequential': [('A', .4, 'The meeting starts now. We have three items to review.'),
                   ('B', .5, 'I have the financial report and the updated calendar.'),
                   ('C', .6, 'Tenemos que confirmar la fecha antes del viernes.'),
                   ('A', 1.0, 'Thank you. Please continue with the next item.'),
                   ('D', .3, 'De acuerdo. Revisaremos los documentos mañana.'),
                   ('B', .5, 'Yes, that is all.'),
                   ('C', .8, 'La reunión termina ahora.')],
    'overlap': [('D', .4, 'Vamos a revisar el presupuesto de este mes.'),
                ('A', -.6, 'One moment, I have a question about that amount.'),
                ('B', .7, 'We should confirm the total before making a decision.'),
                ('C', -.5, 'Correcto, todavía falta la información.'),
                ('D', 1.2, 'Gracias por la aclaración.'),
                ('A', .3, 'Okay.'),
                ('B', .5, 'Let us move on to the next item.'),
                ('C', .7, 'Hasta mañana.')],
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def synth(text, voice, root, espeak, ffmpeg):
    raw, pcm = root/'voice.wav', root/'voice.pcm'
    subprocess.run([espeak, '-v', voice, '-s', '150', '-w', str(raw), text], check=True)
    subprocess.run([ffmpeg, '-v', 'error', '-y', '-i', str(raw), '-ac', '1', '-ar', str(RATE), '-f', 's16le', str(pcm)], check=True)
    samples = array('h', pcm.read_bytes())
    if sys.byteorder != 'little':
        samples.byteswap()
    # Trim low-level leading/trailing samples only; internal pauses remain.
    active = [i for i,x in enumerate(samples) if abs(x) >= 160]
    if not active:
        raise ValueError('No audible synthetic speech')
    return samples[active[0]:active[-1]+1]


def generate(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    espeak = shutil.which('espeak-ng') or shutil.which('espeak')
    ffmpeg = shutil.which('ffmpeg')
    if not espeak or not ffmpeg:
        raise RuntimeError('Local eSpeak and FFmpeg are required')
    receipts = []
    with tempfile.TemporaryDirectory() as temp:
        for name, schedule in SCHEDULES.items():
            mix, turns = [], []
            end = 0
            for label, delay, text in schedule:
                speech = synth(text, VOICES[label], Path(temp), espeak, ffmpeg)
                start = end + round(delay*RATE)
                end = start + len(speech)
                if start < 0:
                    raise ValueError('Schedule starts before recording')
                mix.extend([0]*max(0, end-len(mix)))
                for i,value in enumerate(speech, start):
                    mix[i] += value * .4
                turns.append({'start':start/RATE, 'end':end/RATE, 'speaker':label, 'text':text})
            mix.extend([0]*RATE)
            samples = array('h', (max(-32768, min(32767, round(x))) for x in mix))
            if sys.byteorder != 'little':
                samples.byteswap()
            audio, reference = out/(name+'.wav'), out/(name+'.json')
            with wave.open(str(audio), 'wb') as w:
                w.setparams((1,2,RATE,0,'NONE','not compressed'))
                w.writeframes(samples.tobytes())
            reference.write_text(json.dumps({'duration':len(mix)/RATE, 'intervals':turns,
                'reference_scope':'synthetic clip envelopes; internal pauses retained'}, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
            receipts.append({'name':name, 'duration':len(mix)/RATE, 'turns':len(turns),
                             'audio_sha256':digest(audio), 'reference_sha256':digest(reference)})
    (out/'receipt.json').write_text(json.dumps(receipts,indent=2)+'\n',encoding='utf-8')
    return receipts


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(json.dumps(generate(args.output),indent=2))
