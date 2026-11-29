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
