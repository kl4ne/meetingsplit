"""Independent signed installed release identity; synthetic local bytes only."""
import base64
import hashlib
import json
import os
import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from engine import update_installed_identity as identity


@pytest.fixture
def release(tmp_path):
    key = Ed25519PrivateKey.generate()
    files = {'MeetingSplit.exe': b'synthetic exe', '_internal/core.dll': b'synthetic dll'}
    for name, payload in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
    receipt = {'schema': 1, 'product': 'MeetingSplit', 'platform': 'windows-x64',
               'version': '1.0.2', 'sequence': 2, 'key_id': 'qa',
               'files': {name: {'bytes': len(payload), 'sha256': hashlib.sha256(payload).hexdigest()}
                         for name, payload in files.items()}}
    def sign(data):
        return base64.b64encode(key.sign(identity.signing_bytes(data))).decode('ascii')
    def verify(data=None, signature=None, **kwargs):
        data = receipt if data is None else data
        opts = dict(trusted_keys={'qa': key.public_key().public_bytes_raw()},
                    minimum_version='1.0.1', minimum_sequence=1,
                    required_paths=['_internal/core.dll'])
        opts.update(kwargs)
        return identity.verify_installed_identity(tmp_path, json.dumps(data).encode(),
                    sign(data) if signature is None else signature, **opts)
    return tmp_path, receipt, sign, verify


def test_verified_identity(release):
    _, _, _, verify = release
    result = verify()
    assert (result.version, result.sequence, result.verified_files) == ('1.0.2', 2, 2)


def test_tampering_and_missing_file(release):
    root, _, _, verify = release
    path = root / '_internal/core.dll'
    path.write_bytes(b'x' * len(path.read_bytes()))
    with pytest.raises(ValueError, match='digest mismatch'):
        verify()
    path.unlink()
    with pytest.raises((ValueError, OSError)):
        verify()


def test_signed_receipt_change_and_rollback(release):
    _, receipt, sign, verify = release
    changed = dict(receipt, sequence=3)
    with pytest.raises(ValueError, match='signature verification'):
        verify(changed, signature=sign(receipt))
    for opts in ({'minimum_sequence': 3}, {'minimum_version': '1.0.3'}):
        with pytest.raises(ValueError, match='rollback'):
            verify(**opts)
    with pytest.raises(ValueError, match='Untrusted'):
        verify(trusted_keys={})


@pytest.mark.parametrize('name', ['../outside.dll', '/abs.dll', 'C:/x.dll',
                                 '_internal/../core.dll', 'x.dll:stream', 'NUL.txt',
                                 'file.', 'MEETINGSPLIT.EXE'])
def test_reject_unsafe_or_duplicate_signed_paths(release, name):
    _, receipt, _, verify = release
    data = dict(receipt, files=dict(receipt['files']))
    data['files'][name] = receipt['files']['MeetingSplit.exe']
    with pytest.raises(ValueError):
        verify(data)


def test_required_files_and_wrong_product(release):
    _, receipt, _, verify = release
    with pytest.raises(ValueError, match='required'):
        verify(dict(receipt, files={'MeetingSplit.exe': receipt['files']['MeetingSplit.exe']}))
    with pytest.raises(ValueError, match='product'):
        verify(dict(receipt, product='Other'))


def test_hardlink_rejected(release):
    root, _, _, verify = release
    try:
        os.link(root / 'MeetingSplit.exe', root / 'alias.exe')
    except OSError as exc:
        pytest.skip(str(exc))
    with pytest.raises(ValueError, match='linked'):
        verify()
