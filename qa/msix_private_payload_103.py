"""QA-only exact private 1.0.3 archive validation and optional MSIX staging.
No signing, installation, network, publication or release authorization.
Only run with authenticated receipts and a disposable local staging folder.
"""
import argparse
import hashlib
import json
from pathlib import Path, PureWindowsPath
import shutil
import stat
import zipfile
from xml.etree import ElementTree as ET

from .reconcile_native_receipts import _load, _rows, reconcile
from .msix_manifest_fixture import manifest, png, F, U

SOURCE = 'd137540b505a21f1820c6fc369df14b5b1123924'
QA = 'ad6e3a2e58364910a328527e31e5f9399a1e977f'
ZIP_SHA = '479cfcd2c32dd2890fb372306d15304e4874f13f9dc499f8989e98c74c11ce66'
ZIP_BYTES = 486942628
EXPECTED = (837, 239, 4, 1)


def verify(archive, receipt, inventory, provenance, stage=None):
    summary = reconcile(inventory, provenance)
    counts = (summary['file_count'], summary['native_count'],
              len(summary['unmatched_paths']), len(summary['gpu_vendor_paths']))
    if counts != EXPECTED or any(receipt.get(k) != v for k, v in {
        'source_sha': SOURCE, 'qa_sha': QA, 'version': '1.0.3',
        'zip_sha256': ZIP_SHA, 'zip_bytes': ZIP_BYTES,
        'extracted_inventory_verified': True, 'release_allowed': False,
    }.items()):
        raise ValueError('Receipt is not the recorded private 1.0.3 candidate')
    archive = Path(archive)
    expected = _rows(inventory['files'])
    if 'meetingsplit.exe' not in expected:
        raise ValueError('Missing executable receipt')
    stage = Path(stage) if stage is not None else None
    if stage is not None and (stage.exists() or stage.is_symlink()):
        raise ValueError('Staging folder must not exist')
    created = False
    try:
        with archive.open('rb') as raw:
            if archive.stat().st_size != ZIP_BYTES or hashlib.file_digest(raw, 'sha256').hexdigest() != ZIP_SHA:
                raise ValueError('Portable archive identity mismatch')
            raw.seek(0)
            with zipfile.ZipFile(raw) as z:
                seen, dirs = set(), set()
                if stage is not None:
                    stage.mkdir(exist_ok=False)
                    created = True
                for item in z.infolist():
                    name = item.filename.replace('\\', '/')
                    is_dir = name.endswith('/')
                    parts = name.rstrip('/').split('/')
                    if any(not p or p in ('.', '..') or p.endswith(('.', ' '))
                           or any(ord(c)<32 or c in '<>:"|?*' for c in p)
                           or PureWindowsPath(p).is_reserved() for p in parts):
                        raise ValueError('Unsafe archive path')
                    if stat.S_ISLNK(item.external_attr >> 16):
                        raise ValueError('Linked archive entry')
                    key = name.rstrip('/').casefold()
                    if is_dir:
                        if item.file_size or key in dirs or key in seen:
                            raise ValueError('Unexpected directory entry')
                        dirs.add(key)
                        continue
                    if key in seen or key in dirs or key not in expected:
                        raise ValueError('Unexpected or duplicate file')
                    row = expected[key]
                    if name != row['path'] or item.file_size != row['bytes']:
                        raise ValueError('Archive member differs from receipt')
                    digest = hashlib.sha256()
                    with z.open(item) as data:
                        if stage is None:
                            digest = hashlib.file_digest(data, 'sha256')
                        else:
                            out = stage.joinpath(*parts)
                            out.parent.mkdir(parents=True, exist_ok=True)
                            with out.open('xb') as stream:
                                for chunk in iter(lambda: data.read(1024*1024), b''):
                                    digest.update(chunk)
                                    stream.write(chunk)
                    if digest.hexdigest() != row['sha256']:
                        raise ValueError('Archive member hash mismatch')
                    seen.add(key)
                if seen != set(expected):
                    raise ValueError('Missing archive files')
        if stage is not None:
            root = ET.fromstring(manifest())
            root.find(f'{{{F}}}Identity').set('Version', '1.0.3.0')
            app = root.find(f'{{{F}}}Applications/{{{F}}}Application')
            app.set('Executable', 'MeetingSplit.exe')
            app.find(f'{{{U}}}VisualElements').set('Description', 'Private full-application QA only')
            (stage/'AppxManifest.xml').write_bytes(ET.tostring(root, encoding='utf-8', xml_declaration=True))
            assets = stage/'Assets'
            assets.mkdir(exist_ok=False)
            for name, size in [('StoreLogo', 50), ('Square150x150Logo', 150), ('Square44x44Logo', 44)]:
                (assets/(name+'.png')).write_bytes(png(size))
        return {'version': '1.0.3', 'source_commit': SOURCE, 'recorded_build_run': 46340673420,
                'verified_files': len(seen), 'native_files': counts[1], 'zip_sha256': ZIP_SHA,
                'staged_for_msix': stage is not None, 'msix_built': False,
                'windows_runtime_verified': False, 'release_allowed': False,
                'security_review_complete': False, 'license_review_complete': False}
    except BaseException:
        if created:
            shutil.rmtree(stage)
        raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('archive', 'receipt', 'inventory', 'provenance'):
        p.add_argument(name, type=Path)
    p.add_argument('--stage', type=Path)
    a = p.parse_args()
    print(json.dumps(verify(a.archive, _load(a.receipt), _load(a.inventory), _load(a.provenance), a.stage), indent=2))


if __name__ == '__main__':
    main()
