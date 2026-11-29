"""Offline receipt reconciliation using invented inventory records."""
from copy import deepcopy
import pytest
from qa.reconcile_native_receipts import reconcile


@pytest.fixture
def receipts():
    rows = [
        dict(path='MeetingSplit.exe', bytes=10, sha256='a'*64, native=True),
        dict(path='_internal/cudnn64_9.dll', bytes=20, sha256='b'*64, native=True),
        dict(path='_internal/legal/Chromium-notice.txt', bytes=5, sha256='c'*64, native=False),
    ]
    inv = dict(schema=1, product='MeetingSplit', files=rows, file_count=3,
               native_file_count=2, package_bytes=35)
    records = [dict(path=r['path'], bytes=r['bytes'], sha256=r['sha256'],
                    pe_version=None, input_matches=[], optional_gpu_vendor_binary=i==1)
               for i,r in enumerate(rows[:2])]
    records[1]['input_matches'] = [{'kind':'python_distribution','name':'fixture'}]
    records[1]['pe_version'] = {'file':'9.1.0.0','product':'9.1.0.0'}
    prov = dict(schema=1, records=records, unmatched_paths=['MeetingSplit.exe'],
                unversioned_paths=['MeetingSplit.exe'],
                gpu_vendor_paths=['_internal/cudnn64_9.dll'],
                candidate_webengine_notice_paths=['_internal/legal/Chromium-notice.txt'])
    return inv, prov


def test_consistent_receipts_keep_release_blocked(receipts):
    result = reconcile(*receipts)
    assert result['file_count'] == 3
    assert result['native_count'] == 2
    assert result['matched_native_count'] == 1
    assert result['unmatched_paths'] == ['MeetingSplit.exe']
    assert not any(result[k] for k in ('release_allowed','license_review_complete',
                                       'security_review_complete'))


@pytest.mark.parametrize('change', ['digest','bytes','missing','extra','duplicate',
                                   'count','native','gpu','notice','origin','version','path'])
def test_inconsistent_receipts_rejected(receipts, change):
    inv, prov = deepcopy(receipts)
    if change == 'digest':
        prov['records'][0]['sha256'] = 'f'*64
    elif change == 'bytes':
        prov['records'][0]['bytes'] = 11
    elif change == 'missing':
        prov['records'].pop()
    elif change == 'extra':
        prov['records'].append(dict(prov['records'][0], path='extra.dll'))
    elif change == 'duplicate':
        inv['files'].append(dict(inv['files'][0], path='MEETINGSPLIT.EXE'))
    elif change == 'count':
        inv['file_count'] = 4
    elif change == 'native':
        inv['files'][0]['native'] = False
    elif change == 'gpu':
        prov['records'][1]['optional_gpu_vendor_binary'] = False
    elif change == 'notice':
        prov['candidate_webengine_notice_paths'] = []
    elif change == 'origin':
        prov['records'][0]['input_matches'] = ['not an origin']
    elif change == 'version':
        prov['records'][1]['pe_version'] = {'file':'unknown','product':'9.1.0.0'}
    elif change == 'path':
        inv['files'][0]['path'] = '../MeetingSplit.exe'
    with pytest.raises(ValueError):
        reconcile(inv, prov)
