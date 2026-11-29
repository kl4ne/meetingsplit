"""Machine-anchor reader policy tests; no real registry writes."""
import json
from contextlib import nullcontext

import pytest

from engine import update_machine_anchor as anchor


class FakeRegistry:
    HKEY_LOCAL_MACHINE = object()
    KEY_WOW64_64KEY = 0x100
    KEY_QUERY_VALUE = 1
    KEY_SET_VALUE = 2
    KEY_CREATE_SUB_KEY = 4
    REG_SZ = 1

    def __init__(self, raw=None, kind=1, writable=(), missing=False):
        self.raw = raw if raw is not None else json.dumps(dict(
            schema=1, product='MeetingSplit', platform='windows-x64',
            version='1.0.2', sequence=2))
        self.kind = kind
        self.writable = writable
        self.missing = missing
        self.accesses = []

    def OpenKey(self, hive, path, reserved, access):
        assert hive is self.HKEY_LOCAL_MACHINE
        assert path == anchor.KEY and reserved == 0
        assert access & self.KEY_WOW64_64KEY
        right = access & ~self.KEY_WOW64_64KEY
        self.accesses.append(right)
        if self.missing:
            raise FileNotFoundError()
        if right == self.KEY_QUERY_VALUE or right in self.writable:
            return nullcontext(object())
        exc = PermissionError('denied')
        exc.winerror = 5
        raise exc

    def QueryValueEx(self, key, value):
        assert value == anchor.VALUE
        return self.raw, self.kind


def test_read_machine_scope_only():
    reg = FakeRegistry()
    assert anchor._read_registry(reg) == {'version': '1.0.2', 'sequence': 2}
    assert reg.accesses == [1, 2, 4, 0x10000, 0x40000, 0x80000]


@pytest.mark.parametrize('right', [2, 4, 0x10000, 0x40000, 0x80000])
def test_each_dangerous_right_rejected(right):
    with pytest.raises(ValueError, match='writable'):
        anchor._read_registry(FakeRegistry(writable=(right,)))


@pytest.mark.parametrize('raw', [
    '', 'x', 'x' * 4097, '[]', '{}',
    '{"schema":1,"schema":1,"product":"MeetingSplit","platform":"windows-x64","version":"1.0.2","sequence":2}',
])
def test_bad_json(raw):
    with pytest.raises(ValueError):
        anchor._read_registry(FakeRegistry(raw=raw))


@pytest.mark.parametrize('field,value', [
    ('schema', True), ('product', 'Other'), ('platform', 'windows-x86'),
    ('version', '01.0.2'), ('sequence', -1), ('sequence', True),
    ('sequence', 2**63), ('extra', 'unexpected'),
])
def test_strict_machine_identity(field, value):
    data = json.loads(FakeRegistry().raw)
    data[field] = value
    with pytest.raises(ValueError):
        anchor._read_registry(FakeRegistry(raw=json.dumps(data)))


def test_missing_and_wrong_type_fail_closed():
    with pytest.raises(ValueError, match='unavailable'):
        anchor._read_registry(FakeRegistry(missing=True))
    with pytest.raises(ValueError, match='registry type'):
        anchor._read_registry(FakeRegistry(kind=2))


def test_other_access_error_not_treated_as_acl_denial():
    class Unexpected(FakeRegistry):
        def OpenKey(self, hive, path, reserved, access):
            if access & ~self.KEY_WOW64_64KEY != self.KEY_QUERY_VALUE:
                exc = PermissionError('unexpected')
                exc.winerror = 1314
                raise exc
            return super().OpenKey(hive, path, reserved, access)

    with pytest.raises(ValueError, match='unavailable'):
        anchor._read_registry(Unexpected())


from test_update_verifier import signed, NOW


def test_prepare_floor_advance_requires_signed_newer_release(signed):
    manifest, sign, _ = signed
    raw = json.dumps(manifest).encode()
    floor = json.dumps(dict(schema=1, product='MeetingSplit', platform='windows-x64',
                            version='1.0.1', sequence=1))
    # Use the fixture's actual trusted key via a separate real signing fixture
    # in the test below; an empty keyring must fail closed.
    with pytest.raises(ValueError, match='Untrusted'):
        anchor.prepare_floor_advance(floor, raw, sign(manifest), trusted_keys={}, now=NOW)


def test_prepare_floor_advance_positive_and_replay():
    import base64
    import hashlib
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from engine.update_verifier import signing_bytes
    key = Ed25519PrivateKey.generate()
    keys = {'qa': key.public_key().public_bytes_raw()}
    floor = json.dumps(dict(schema=1, product='MeetingSplit', platform='windows-x64',
                            version='1.0.1', sequence=1))
    manifest = dict(schema=1, product='MeetingSplit', platform='windows-x64',
                    channel='stable', version='1.0.2', sequence=2,
                    issued_at='2026-11-28T12:00:00Z', expires_at='2026-12-05T12:00:00Z',
                    filename='MeetingSplit_Setup_v1.0.2.exe', bytes=1,
                    sha256=hashlib.sha256(b'x').hexdigest(), key_id='qa')
    def advance(current, data, *, sig=None):
        if sig is None:
            sig = base64.b64encode(key.sign(signing_bytes(data))).decode()
        return anchor.prepare_floor_advance(current, json.dumps(data).encode(), sig,
                                           trusted_keys=keys, now=NOW)
    new = advance(floor, manifest)
    assert anchor._decode(new) == {'version': '1.0.2', 'sequence': 2}
    with pytest.raises(ValueError):
        advance(new, manifest)
    with pytest.raises(ValueError):
        advance(new, dict(manifest, sequence=3))
    with pytest.raises(ValueError):
        advance(new, dict(manifest, version='1.0.3', filename='MeetingSplit_Setup_v1.0.3.exe'))
    with pytest.raises(ValueError, match='signature verification'):
        advance(floor, dict(manifest, sequence=3),
                sig=base64.b64encode(key.sign(signing_bytes(manifest))).decode())
