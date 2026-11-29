"""Read-only preflight of an already-extracted private 1.0.2 payload.

No copying, execution, network, signing or packaging. Run on a dedicated copy,
not a live installation or meeting data directory. Receipt consistency and
byte equality are not authenticity, legal or security approval.
"""
import argparse
import json
from pathlib import Path
import stat

from .native_inventory import hash_file
from .reconcile_native_receipts import _load, _rows, reconcile

EXPECTED = (830, 239, 4, 1)


def ordinary(path):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & 0x400:
        raise ValueError('Linked or reparse-point input rejected')
    return info


def compare_payload(root, inventory):
    root = Path(root).absolute()
    for p in (root, *root.parents):
        ordinary(p)
    if not root.is_dir():
        raise ValueError('Payload root must be a directory')
    expected = _rows(inventory['files'])
    if 'meetingsplit.exe' not in expected:
        raise ValueError('Missing MeetingSplit.exe receipt')
    seen = set()
    pending = [root]
    while pending:
        for p in pending.pop().iterdir():
            info = ordinary(p)
            if stat.S_ISDIR(info.st_mode):
                pending.append(p)
                continue
            rel = p.relative_to(root).as_posix()
            key = rel.casefold()
            if not stat.S_ISREG(info.st_mode) or key in seen or key not in expected:
                raise ValueError('Unexpected payload entry')
            row = expected[key]
            if rel != row['path'] or info.st_size != row['bytes'] or hash_file(p) != row['sha256']:
                raise ValueError('Payload differs from receipt: ' + row['path'])
            seen.add(key)
    if seen != set(expected):
        raise ValueError('Missing payload entries')
    return len(seen)


def preflight(root, inventory, provenance):
    summary = reconcile(inventory, provenance)
    counts = (summary['file_count'], summary['native_count'],
              len(summary['unmatched_paths']), len(summary['gpu_vendor_paths']))
    if counts != EXPECTED:
        raise ValueError('Counts do not match the recorded private 1.0.2 candidate')
    checked = compare_payload(root, inventory)
    return dict(version='1.0.2', source_commit='ab3f9169a245af1d70050d79583104a9d1807aee',
                recorded_build_run=46264198481, verified_files=checked,
                receipt_consistent=True, payload_matches_supplied_receipt=True,
                receipt_authenticity_verified=False,
                unmatched_paths=summary['unmatched_paths'],
                gpu_vendor_paths=summary['gpu_vendor_paths'],
                package_authorized=False, release_allowed=False,
                security_review_complete=False, license_review_complete=False,
                limitations=['Supplied receipts must independently be tied to the authorized private build',
                             'No native binary executed; no package created'])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('payload',type=Path)
    p.add_argument('inventory',type=Path)
    p.add_argument('provenance',type=Path)
    args = p.parse_args()
    for receipt in (args.inventory,args.provenance):
        receipt = receipt.absolute()
        for part in (receipt,*receipt.parents):
            ordinary(part)
        if receipt.is_relative_to(args.payload.absolute()):
            raise ValueError('Receipts must remain separate from payload')
    print(json.dumps(preflight(args.payload,_load(args.inventory),_load(args.provenance)),indent=2))


if __name__=='__main__':
    main()
