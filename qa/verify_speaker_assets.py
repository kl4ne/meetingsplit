"""QA-only read-only verification of downloaded candidate files. No model load."""
import hashlib
import json
from pathlib import Path
import sys
import tarfile
from zipfile import ZipFile

PIN = json.loads((Path(__file__).parent/'speaker_model_assets.json').read_text(encoding='utf-8'))


def verify(path, expected_hash, size=None):
    if not path.is_file():
        raise ValueError('Missing asset: '+path.name)
    data = path.read_bytes()
    actual = hashlib.sha256(data).hexdigest()
    if (size is not None and len(data) != size) or actual != expected_hash:
        raise ValueError('Asset size/digest mismatch: '+path.name+' '+actual)
    return data


def main(root):
    root = Path(root)
    seg, emb, runtime = PIN['segmentation'], PIN['embedding'], PIN['runtime']
    verify(root/seg['name'],seg['sha256'],seg['bytes'])
    verify(root/emb['name'],emb['sha256'],emb['bytes'])
    verify(root/runtime['filename'],runtime['sha256'])
    with tarfile.open(root/seg['name'],'r:bz2') as archive:
        member = archive.getmember(seg['model_member'])
        if not member.isfile() or member.size != seg['model_bytes']:
            raise ValueError('Unexpected segmentation model member')
        if hashlib.sha256(archive.extractfile(member).read()).hexdigest() != seg['model_sha256']:
            raise ValueError('Segmentation model digest mismatch')
        notices = []
        for item in archive.getmembers():
            if item.isfile() and 'license' in Path(item.name).name.lower():
                if item.size > 100000:
                    raise ValueError('Unexpected license size')
                notice = archive.extractfile(item).read()
                notices.append({'path':item.name,'sha256':hashlib.sha256(notice).hexdigest(),
                                'preview':notice.decode('utf-8',errors='replace').splitlines()[:4]})
        if not any('MIT License' in ' '.join(n['preview']) for n in notices):
            raise ValueError('MIT notice not found in archive')
    with ZipFile(root/runtime['filename']) as wheel:
        metadata = [n for n in wheel.namelist() if n.endswith('.dist-info/METADATA')]
        if len(metadata) != 1:
            raise ValueError('Unexpected wheel metadata')
        fields = wheel.read(metadata[0]).decode('utf-8').splitlines()
        selected = [x for x in fields if x.startswith(('Name:', 'Version:', 'License:', 'License-Expression:', 'Requires-Python:', 'Requires-Dist:'))]
    print(json.dumps({'verified_assets':3,'segmentation_member_sha256':seg['model_sha256'],
                      'segmentation_notices':notices,'runtime_metadata':selected,
                      'embedding_sha256':emb['sha256'],'inference_run':False,
                      'legal_clearance':False},indent=2))


if __name__ == '__main__':
    main(sys.argv[1])
