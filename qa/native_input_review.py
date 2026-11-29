"""Evidence-only inventory of installed Windows wheel inputs, not a frozen package."""
from __future__ import annotations
import importlib.metadata as md
import json
from pathlib import Path
import re
from collections import defaultdict
from qa.native_inventory import hash_file
from qa.native_provenance import pe_version,GPU_VENDOR

DIST=('PySide6','PySide6_Essentials','PySide6_Addons','PySide6_WebEngine','PySide6_Pdf',
      'shiboken6','ctranslate2','av','reportlab','pillow','charset-normalizer')
MEDIA=re.compile(r'^(?:avcodec|avformat|avutil|avfilter|avdevice|swscale|swresample|postproc)[-_]?\d.*\.dll$',re.I)
NOTICE=re.compile(r'license|copying|copyright|notice|credits',re.I)

def inventory(distributions=None):
    if distributions is None:
        distributions=[md.distribution(name) for name in DIST]
    rows=[]
    native=[]
    media=defaultdict(list)
    fonts=[]
    for dist in distributions:
        name=dist.metadata['Name']
        notices=[]
        for entry in dist.files or ():
            entry=Path(str(entry))
            if entry.is_absolute() or '..' in entry.parts:
                continue
            source=Path(dist.locate_file(entry))
            if not source.is_file() or source.is_symlink():
                continue
            rel=entry.as_posix()
            if NOTICE.search(rel) and source.suffix.lower() in ('','.txt','.md','.rst','.html'):
                notices.append({'entry':rel,'sha256':hash_file(source)})
            if name.casefold()=='reportlab' and entry.name in ('Vera.ttf','VeraBd.ttf'):
                fonts.append({'entry':rel,'sha256':hash_file(source)})
            if source.suffix.lower() not in ('.dll','.pyd','.exe'):
                continue
            row={'distribution':name,'version':dist.version,'entry':rel,'sha256':hash_file(source),
                 'bytes':source.stat().st_size,'pe_version':pe_version(source),
                 'gpu_vendor':bool(GPU_VENDOR.fullmatch(entry.name))}
            native.append(row)
            if MEDIA.fullmatch(entry.name):
                media[entry.name.casefold()].append(row)
        rows.append({'name':name,'version':dist.version,'license':dist.metadata.get('License-Expression') or dist.metadata.get('License'),
                     'notices':notices})
    collisions=[{'basename':name,'inputs':members} for name,members in sorted(media.items())
                if len({row['sha256'] for row in members})>1]
    return {'schema':1,'scope':'installed wheel inputs only, not frozen package',
            'distributions':rows,'native':native,'media_basename_conflicts':collisions,'pdf_fonts':fonts,
            'gpu_vendor_inputs':[r for r in native if r['gpu_vendor']],
            'release_allowed':False,'license_review_complete':False,'security_review_complete':False}

def main():
    report=inventory()
    # Report only relative paths and hashes, no local machine path or private files.
    print('NATIVE_INPUT_SUMMARY '+json.dumps({
        'scope':report['scope'],'distributions':[{**d,'notices':len(d['notices'])} for d in report['distributions']],
        'native_count':len(report['native']),'media_basename_conflicts':report['media_basename_conflicts'],
        'gpu_vendor_inputs':report['gpu_vendor_inputs'],'pdf_fonts':report['pdf_fonts'],
        'multimedia_inputs':[r for r in report['native'] if re.search(r'multimedia|mediaplugin|ffmpeg',r['entry'],re.I)],
        'pdf_notice_inputs':[d for d in report['distributions'] if d['name'].casefold() in ('reportlab','pillow','charset-normalizer')],
        'release_allowed':False},ensure_ascii=True))
    return 0

if __name__=='__main__':
    raise SystemExit(main())
