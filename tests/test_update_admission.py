"""Real signed metadata and installed-file fixtures; independent floor simulated."""
import base64
import hashlib
import json

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from engine import update_admission as admission
from engine.update_installed_identity import signing_bytes as receipt_bytes
from engine.update_verifier import signing_bytes as manifest_bytes
from test_update_verifier import NOW


@pytest.fixture
def case(tmp_path, monkeypatch):
    payload = b'installed synthetic exe'
    (tmp_path/'MeetingSplit.exe').write_bytes(payload)
    receipt_key = Ed25519PrivateKey.generate()
    update_key = Ed25519PrivateKey.generate()
    receipt = dict(schema=1, product='MeetingSplit', platform='windows-x64',
                   version='1.0.1', sequence=1, key_id='receipt',
                   files={'MeetingSplit.exe': dict(bytes=len(payload),
                       sha256=hashlib.sha256(payload).hexdigest())})
    raw = json.dumps(receipt).encode()
    sig = base64.b64encode(receipt_key.sign(receipt_bytes(receipt))).decode()
    manifest = dict(schema=2, product='MeetingSplit', platform='windows-x64',
                    channel='stable', version='1.0.2', sequence=2,
                    issued_at='2026-11-28T12:00:00Z', expires_at='2026-12-05T12:00:00Z',
                    filename='MeetingSplit_Setup_v1.0.2.exe', bytes=1,
                    sha256=hashlib.sha256(b'x').hexdigest(), key_id='update',
                    installed_receipt_sha256='a'*64)
    floor = dict(version='1.0.1', sequence=1)
    monkeypatch.setattr(admission, 'read_machine_floor', lambda: dict(floor))

    def inspect(*, data=None, **changes):
        data = manifest if data is None else data
        opts = dict(trusted_receipt_keys={'receipt': receipt_key.public_key().public_bytes_raw()},
                    trusted_update_keys={'update': update_key.public_key().public_bytes_raw()},
                    current_receipt_sha256=hashlib.sha256(raw).hexdigest(),
                    required_paths=['MeetingSplit.exe'], now=NOW, explicit_check=True)
        opts.update(changes)
        return admission.inspect_admission(tmp_path, raw, sig, json.dumps(data).encode(),
                    base64.b64encode(update_key.sign(manifest_bytes(data))).decode(), **opts)
    return tmp_path, manifest, floor, inspect


def test_bound_admission(case):
    _, _, _, inspect = case
    assert inspect().installed_receipt_sha256 == 'a'*64


def test_legacy_manifest_rejected(case):
    _, manifest, _, inspect = case
    data = dict(manifest, schema=1)
    del data['installed_receipt_sha256']
    with pytest.raises(ValueError, match='schema-2'):
        inspect(data=data)


@pytest.mark.parametrize('opts', [
    {'explicit_check': False},
    {'current_receipt_sha256': None},
    {'current_receipt_sha256': 'b'*64},
    {'trusted_receipt_keys': {}},
    {'trusted_update_keys': {}},
])
def test_missing_or_wrong_trust_rejected(case, opts):
    _, _, _, inspect = case
    with pytest.raises(ValueError):
        inspect(**opts)


@pytest.mark.parametrize('new_floor', [
    dict(version='1.0.0', sequence=0), dict(version='1.0.2', sequence=2),
])
def test_floor_mismatch_rejected(case, new_floor):
    _, _, floor, inspect = case
    floor.update(new_floor)
    with pytest.raises(ValueError):
        inspect()


def test_tampered_installation_rejected(case):
    root, _, _, inspect = case
    (root/'MeetingSplit.exe').write_bytes(b'x')
    with pytest.raises(ValueError):
        inspect()


def test_floor_change_during_inspection(case, monkeypatch):
    _, _, floor, inspect = case
    readings = iter([dict(floor), dict(version='1.0.2', sequence=2)])
    monkeypatch.setattr(admission, 'read_machine_floor', lambda: next(readings))
    with pytest.raises(ValueError, match='changed'):
        inspect()
