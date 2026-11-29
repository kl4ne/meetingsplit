"""Collect distribution metadata and original notices into the development package.

This inventory aids review; it does not certify GPL/LGPL redistribution compliance.
"""
import hashlib
import importlib.metadata as metadata
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
NOTICE_LIMIT=16*1024**2


def is_notice(entry):
    """Include original HTML credits, not only plain-text licenses."""
    lower=str(entry).lower()
    return (any(word in lower for word in ('license','copying','copyright','notice','credits','attribution'))
            and entry.suffix.lower() in ('','.txt','.md','.rst','.html','.htm'))


def notice_digest(path):
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):
            digest.update(block)
    return digest.hexdigest()


def main():
    target=ROOT/'build'/'legal';target.mkdir(parents=True,exist_ok=True)
    # The Windows interpreter is itself a redistributed native dependency.
    runtime_notices=target/'Python-runtime'
    runtime_notices.mkdir(exist_ok=True)
    for name in ('LICENSE.txt','LICENSE','NEWS.txt'):
        source=Path(sys.base_prefix)/name
        if source.is_file():
            shutil.copyfile(source,runtime_notices/name)
    inventory=[]
    for dist in sorted(metadata.distributions(),key=lambda d:d.metadata.get('Name','').lower()):
        name=dist.metadata.get('Name','unknown')
        row={'name':name,'version':dist.version,'license':dist.metadata.get('License-Expression') or dist.metadata.get('License'),
             'home':dist.metadata.get('Home-page'),'notices':[],
             'notice_evidence':[],'notice_collection_gaps':[]}
        for entry in dist.files or []:
            if not is_notice(entry): continue
            # Preserve relative paths and record omissions instead of silently
            # treating incomplete notice collection as evidence of compliance.
            if entry.is_absolute() or '..' in entry.parts or ':' in str(entry) or '\\' in str(entry):
                row['notice_collection_gaps'].append({'reason':'unsafe notice path'})
                continue
            source=Path(dist.locate_file(entry))
            if not source.is_file() or source.stat().st_size>NOTICE_LIMIT:
                row['notice_collection_gaps'].append({'entry':entry.as_posix(),
                    'reason':'missing or exceeds notice size limit'})
                continue
            dest=target/name/Path(str(entry))
            dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest)
            relative=dest.relative_to(target).as_posix()
            row['notices'].append(str(dest.relative_to(target)))
            row['notice_evidence'].append({'path':relative,'bytes':dest.stat().st_size,
                                           'sha256':notice_digest(dest)})
        inventory.append(row)
    for app in ('ffmpeg','ffprobe'):
        binary=ROOT/'bin'/(app+'.exe')
        if binary.is_file():
            result=subprocess.run([str(binary),'-version'],capture_output=True,text=True,timeout=15)
            (target/(app+'-build.txt')).write_text(result.stdout+result.stderr,encoding='utf-8')
    (target/'DEPENDENCY_INVENTORY.json').write_text(json.dumps(inventory,indent=2),encoding='utf-8')
    shutil.copyfile(ROOT/'docs'/'THIRD_PARTY_REVIEW.md',target/'THIRD_PARTY_REVIEW.md')
    # Preserve exact media provenance and verified archive hashes alongside
    # the distributed binaries. A receipt is evidence, not license approval.
    media_receipt=ROOT/'build'/'lgpl-wheel'/'lgpl-media-receipt.json'
    if media_receipt.is_file():
        shutil.copyfile(media_receipt,target/'LGPL_MEDIA_BUILD_RECEIPT.json')



if __name__=='__main__': main()
