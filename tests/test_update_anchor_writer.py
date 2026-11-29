"""Writer transaction tests using a registry double; no real key changes."""
import base64
import hashlib
import json
from contextlib import nullcontext

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from engine import update_anchor_writer as writer
from engine import update_machine_anchor as anchor
from engine.update_verifier import signing_bytes
from test_update_verifier import NOW


class Registry:
    HKEY_LOCAL_MACHINE = object()
    KEY_QUERY_VALUE = 1
    KEY_SET_VALUE = 2
    KEY_WOW64_64KEY = 0x100
    REG_SZ = 1

    def __init__(self, failure=None):
        self.raw = json.dumps(dict(schema=1, product='MeetingSplit', platform='windows-x64',
                                   version='1.0.1', sequence=1))
        self.failure = failure
        self.calls = []

    def OpenKey(self, hive, path, reserved, access):
        assert hive is self.HKEY_LOCAL_MACHINE and path == anchor.KEY
        assert access == 0x103 and reserved == 0
        if self.failure == 'missing':
            raise FileNotFoundError()
        return nullcontext(object())

    def QueryValueEx(self, key, value):
        assert value == anchor.VALUE
        self.calls.append('read')
        if self.failure == 'changed' and len(self.calls) == 2:
            return self.raw + ' ', self.REG_SZ
        if self.failure == 'readback' and 'flush' in self.calls:
            return self.raw + ' ', self.REG_SZ
        return self.raw, self.REG_SZ

    def SetValueEx(self, key, value, reserved, kind, raw):
        assert value == anchor.VALUE and reserved == 0 and kind == self.REG_SZ
        self.calls.append('write')
        if self.failure == 'write':
            raise PermissionError()
        self.raw = raw

    def FlushKey(self, key):
        self.calls.append('flush')
        if self.failure == 'flush':
            raise OSError()


@pytest.fixture
def request_advance():
    key = Ed25519PrivateKey.generate()
    keys = {'qa': key.public_key().public_bytes_raw()}
    manifest = dict(schema=1, product='MeetingSplit', platform='windows-x64',
                    channel='stable', version='1.0.2', sequence=2,
                    issued_at='2026-11-28T12:00:00Z', expires_at='2026-12-05T12:00:00Z',
                    filename='MeetingSplit_Setup_v1.0.2.exe', bytes=1,
                    sha256=hashlib.sha256(b'x').hexdigest(), key_id='qa')
    signature = base64.b64encode(key.sign(signing_bytes(manifest))).decode()
    def advance(reg, *, raw=None):
        return writer._advance_registry(reg, json.dumps(manifest).encode() if raw is None else raw,
                                        signature, trusted_keys=keys, now=NOW)
    return advance


def test_durable_acknowledgement_and_replay(request_advance):
    reg = Registry()
    assert request_advance(reg) == {'version': '1.0.2', 'sequence': 2}
    assert reg.calls == ['read', 'read', 'write', 'flush', 'read']
    with pytest.raises(ValueError):
        request_advance(reg)
    assert reg.calls.count('write') == 1


@pytest.mark.parametrize('failure', ['missing', 'changed', 'write', 'flush', 'readback'])
def test_failure_never_resets_or_acknowledges(request_advance, failure):
    reg = Registry(failure)
    initial = reg.raw
    with pytest.raises(ValueError):
        request_advance(reg)
    if failure in ('flush', 'readback'):
        assert anchor._decode(reg.raw)['sequence'] == 2
    else:
        assert reg.raw == initial
    assert reg.calls.count('write') <= 1


def test_invalid_manifest_does_not_write(request_advance):
    reg = Registry()
    with pytest.raises(ValueError):
        request_advance(reg, raw=b'{}')
    assert 'write' not in reg.calls
