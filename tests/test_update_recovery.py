"""Recovery tests using real signed receipts, protected state and mocked floor."""
import base64
import hashlib
import json

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from engine import update_recovery as recovery, update_state as state
from engine.update_installed_identity import signing_bytes
from test_update_state import setup


@pytest.fixture
def recovery_case(setup, monkeypatch):
    root, opts, envelope = setup
    installed = root / 'installed'
    installed.mkdir()
    payload = b'installed synthetic executable'
    (installed / 'MeetingSplit.exe').write_bytes(payload)
    key = Ed25519PrivateKey.generate()
    keys = {'receipt': key.public_key().public_bytes_raw()}
    receipt = dict(schema=1, product='MeetingSplit', platform='windows-x64',
                   version='1.0.2', sequence=2, key_id='receipt',
                   files={'MeetingSplit.exe': dict(bytes=len(payload),
                       sha256=hashlib.sha256(payload).hexdigest())})
    receipt_digest = hashlib.sha256(json.dumps(receipt).encode()).hexdigest()
    state.accept_update(root, *envelope(schema=2, installed_receipt_sha256=receipt_digest), **opts)
    floor = {'version': '1.0.2', 'sequence': 2}
    monkeypatch.setattr(recovery, 'read_machine_floor', lambda: dict(floor))

    def recover(*, data=None, signature=None, consent=True):
        data = receipt if data is None else data
        if signature is None:
            signature = base64.b64encode(key.sign(signing_bytes(data))).decode()
        return recovery.recover_confirmed_installation(
            root, installed, json.dumps(data).encode(), signature,
            trusted_update_keys=opts['trusted_keys'], trusted_receipt_keys=keys,
            required_paths=['MeetingSplit.exe'], explicit_recovery=consent)
    return root, installed, floor, receipt, recover


def test_confirm_and_idempotent_retry(recovery_case):
    root, _, _, _, recover = recovery_case
    assert recover() == 'confirmed'
    saved = state._read(root)
    assert saved['installed'] == {'version': '1.0.2', 'sequence': 2}
    assert saved['pending'] is None
    original = (root/state.STATE).read_bytes()
    assert recover() == 'already_confirmed'
    assert (root/state.STATE).read_bytes() == original


def test_modified_installed_bytes_fail_closed(recovery_case):
    root, installed, _, _, recover = recovery_case
    original = (root/state.STATE).read_bytes()
    (installed/'MeetingSplit.exe').write_bytes(b'x')
    with pytest.raises(ValueError):
        recover()
    assert (root/state.STATE).read_bytes() == original


@pytest.mark.parametrize('floor', [
    {'version': '1.0.1', 'sequence': 1},
    {'version': '1.0.3', 'sequence': 3},
])
def test_mismatched_floor_preserves_state(recovery_case, floor):
    root, _, actual_floor, _, recover = recovery_case
    actual_floor.update(floor)
    original = (root/state.STATE).read_bytes()
    with pytest.raises(ValueError):
        recover()
    assert (root/state.STATE).read_bytes() == original


def test_requires_consent_and_signature(recovery_case):
    root, _, _, _, recover = recovery_case
    original = (root/state.STATE).read_bytes()
    with pytest.raises(ValueError):
        recover(consent=False)
    with pytest.raises(ValueError):
        recover(signature=base64.b64encode(bytes(64)).decode())
    assert (root/state.STATE).read_bytes() == original


def test_restored_state_without_reservation_rejected(recovery_case):
    root, _, _, _, recover = recovery_case
    state._write(root, {'schema': 1, 'installed': {'version': '1.0.1', 'sequence': 1},
                        'pending': None})
    original = (root/state.STATE).read_bytes()
    with pytest.raises(ValueError):
        recover()
    assert (root/state.STATE).read_bytes() == original


def test_floor_changes_before_commit(recovery_case, monkeypatch):
    root, _, floor, _, recover = recovery_case
    readings = iter([dict(floor), {'version': '1.0.3', 'sequence': 3}])
    monkeypatch.setattr(recovery, 'read_machine_floor', lambda: next(readings))
    original = (root/state.STATE).read_bytes()
    with pytest.raises(ValueError, match='changed'):
        recover()
    assert (root/state.STATE).read_bytes() == original


def test_alternate_valid_receipt_same_release_rejected(recovery_case):
    root, installed, _, receipt, recover = recovery_case
    original = (root/state.STATE).read_bytes()
    payload = b'alternate signed executable'
    (installed/'MeetingSplit.exe').write_bytes(payload)
    alternate = dict(receipt, files={'MeetingSplit.exe': dict(
        bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest())})
    with pytest.raises(ValueError, match='signed release binding'):
        recover(data=alternate)
    assert (root/state.STATE).read_bytes() == original


def test_unbound_legacy_reservation_cannot_confirm(recovery_case, setup):
    root, _, _, _, recover = recovery_case
    _, opts, envelope = setup
    state._write(root, {'schema': 1, 'installed': {'version': '1.0.1', 'sequence': 1},
                        'pending': None})
    state.accept_update(root, *envelope(), **opts)
    original = (root/state.STATE).read_bytes()
    with pytest.raises(ValueError, match='signed release binding'):
        recover()
    assert (root/state.STATE).read_bytes() == original
