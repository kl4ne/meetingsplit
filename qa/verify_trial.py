"""Verify this exact standalone trial bundle before running model inference."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import sys

EXPECTED = {
    'model-manifest.json':'970fa6a4a86bcb300ff5a10839ffdd69312898a3118bfc2ca07877f72aff58b4',
    'fixture.wav':'066e031a6c7060808771c2f12d2a7851c1550e81a5e956aa3cdcec1a769e7656',
    'reference.json':'52ec2c24d3ba67c0d82669156244c914f7c740c002060b6792971eca08590a11',
    'speaker-lock.txt':'144934a8ce154b146222928a6a289e3f2d6d8266d96a02ed9ef11ff62af19b87',
}

def sha(path: Path) -> str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):
            h.update(block)
    return h.hexdigest()

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--package-root',required=True)
    p.add_argument('--model-dir',required=True)
    a=p.parse_args()
    root=Path(a.package_root).resolve(strict=True)
    sys.path.insert(0,str(root))
    import qa
    import qa.community1_local_trial as trial
    if Path(qa.__file__).resolve() != root/'qa'/'__init__.py':
        raise RuntimeError('Imported qa package is not from this complete bundle')
    if Path(trial.__file__).resolve() != root/'qa'/'community1_local_trial.py':
        raise RuntimeError('Imported Community-1 module is not from this complete bundle')
    for name,expected in EXPECTED.items():
        if sha(root/name)!=expected:
            raise RuntimeError('Package file SHA256 mismatch: '+name)
    model,revision=trial.verify_model(a.model_dir,root/'model-manifest.json',EXPECTED['model-manifest.json'])
    samples,duration=trial.load_audio(root/'fixture.wav',EXPECTED['fixture.wav'])
    reference=trial.checked_json(root/'reference.json',EXPECTED['reference.json'])
    if duration!=120 or reference.get('duration')!=120 or len(reference.get('intervals',[]))!=9:
        raise RuntimeError('Fixed independent fixture differs from plan')
    from qa.speaker_der import score_der
    score=score_der(reference['intervals'],reference['intervals'],duration)
    if score['der']!=0 or score['reference_speakers']!=3:
        raise RuntimeError('Reference self-check failed')
    print('BUNDLE_OK')
    print('QA_MODULE='+str(Path(trial.__file__).resolve()))
    print('MODEL_REVISION='+revision)
    print('MODEL_FILES='+str(len(json.loads((root/'model-manifest.json').read_text(encoding='utf-8'))['files'])))
    print('FIXTURE_SECONDS='+str(duration))
    print('REFERENCE_SPEAKERS='+str(score['reference_speakers']))

if __name__=='__main__':
    main()
