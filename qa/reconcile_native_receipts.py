"""Reconcile existing native inventory and provenance receipts, offline.

Checks internal consistency, not authenticity, vendor rights, or actual package
bytes. Intended for previously decrypted owner-only build evidence. Never
executes binaries or uploads data. All release gates remain false.
"""
import argparse
import json
from pathlib import Path
import re

from .native_inventory import NATIVE_SUFFIXES
from .native_provenance import GPU_VENDOR

SHA = re.compile(r'[0-9a-f]{64}')
MAX_RECEIPT = 32 * 1024 * 1024


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate receipt JSON key')
        result[key] = value
    return result


def _load(path):
    with Path(path).open('rb') as stream:
        raw = stream.read(MAX_RECEIPT + 1)
    if len(raw) > MAX_RECEIPT:
        raise ValueError('Receipt exceeds size limit')
    return json.loads(raw.decode('utf-8-sig'), object_pairs_hook=_unique)


def _rows(rows):
    if not isinstance(rows, list):
        raise ValueError('Invalid receipt records')
    result = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError('Invalid receipt row')
        path = row.get('path')
        digest = row.get('sha256')
        size = row.get('bytes')
        if (not isinstance(path, str) or any(p in ('', '.', '..') for p in path.split('/'))
                or '\\' in path or ':' in path or '\0' in path
                or not isinstance(digest, str) or not SHA.fullmatch(digest)
                or type(size) is not int or size < 0):
            raise ValueError('Invalid receipt path, digest or size')
        if path.casefold() in result:
            raise ValueError('Duplicate case-insensitive receipt path')
        result[path.casefold()] = row
    return result


def _summary(document, field, expected):
    value = document.get(field)
    if not isinstance(value, list) or any(not isinstance(v, str) for v in value):
        raise ValueError('Invalid receipt summary: ' + field)
    if sorted(value) != sorted(expected):
        raise ValueError('Receipt summary differs from records: ' + field)


def reconcile(inventory, provenance):
    if (not isinstance(inventory, dict) or not isinstance(provenance, dict)
            or type(inventory.get('schema')) is not int or inventory['schema'] != 1
            or type(provenance.get('schema')) is not int or provenance['schema'] != 1
            or inventory.get('product') != 'MeetingSplit'):
        raise ValueError('Unsupported receipt schema or product')
    files = _rows(inventory.get('files'))
    natives = {}
    for key, row in files.items():
        expected = Path(row['path']).suffix.lower() in NATIVE_SUFFIXES
        if type(row.get('native')) is not bool or row['native'] != expected:
            raise ValueError('Native classification differs from path')
        if expected:
            natives[key] = row
    for field, expected in (
        ('file_count', len(files)), ('native_file_count', len(natives)),
        ('package_bytes', sum(r['bytes'] for r in files.values())),
    ):
        if type(inventory.get(field)) is not int or inventory[field] != expected:
            raise ValueError('Inventory count differs: ' + field)
    records = _rows(provenance.get('records'))
    if set(records) != set(natives):
        raise ValueError('Provenance and native inventory path sets differ')
    unmatched, unversioned, gpu = [], [], []
    for key, row in records.items():
        original = natives[key]
        if any(row.get(f) != original[f] for f in ('path', 'sha256', 'bytes')):
            raise ValueError('Native receipt identity mismatch')
        origins = row.get('input_matches')
        if not isinstance(origins, list) or any(not isinstance(o, dict) or not o for o in origins):
            raise ValueError('Invalid build input matches')
        if not origins:
            unmatched.append(row['path'])
        if 'pe_version' not in row:
            raise ValueError('Missing PE version evidence field')
        if row['pe_version'] is None:
            unversioned.append(row['path'])
        elif (not isinstance(row['pe_version'], dict)
              or set(row['pe_version']) != {'file', 'product'}
              or any(not isinstance(v, str) or not re.fullmatch(r'\d+\.\d+\.\d+\.\d+', v)
                     for v in row['pe_version'].values())):
            raise ValueError('Invalid PE version evidence')
        is_gpu = bool(GPU_VENDOR.fullmatch(Path(row['path']).name))
        if type(row.get('optional_gpu_vendor_binary')) is not bool or row['optional_gpu_vendor_binary'] != is_gpu:
            raise ValueError('GPU vendor classification differs from path')
        if is_gpu:
            gpu.append(row['path'])
    notices = [r['path'] for r in files.values()
               if re.search(r'chromium|webengine', r['path'], re.I)
               and re.search(r'license|notice|credit|copyright', r['path'], re.I)]
    for field, values in (
        ('unmatched_paths', unmatched), ('unversioned_paths', unversioned),
        ('gpu_vendor_paths', gpu), ('candidate_webengine_notice_paths', notices),
    ):
        _summary(provenance, field, values)
    return {
        'schema': 1, 'scope': 'existing receipt internal consistency only',
        'file_count': len(files), 'native_count': len(natives),
        'unmatched_paths': sorted(unmatched), 'unversioned_paths': sorted(unversioned),
        'gpu_vendor_paths': sorted(gpu), 'candidate_webengine_notice_paths': sorted(notices),
        'matched_native_count': len(natives) - len(unmatched),
        'release_allowed': False, 'license_review_complete': False,
        'security_review_complete': False,
        'limitations': ['No actual package bytes or upstream signatures verified',
                        'Input matches and notice filenames do not establish redistribution rights'],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('provenance', type=Path)
    args = parser.parse_args()
    report = reconcile(_load(args.inventory), _load(args.provenance))
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
