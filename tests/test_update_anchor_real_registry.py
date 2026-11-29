"""Real HKLM QA in a unique disposable test key, never production key."""
import base64
import hashlib
import json
import os
import uuid

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from engine import update_machine_anchor as anchor
from engine import update_anchor_writer as writer
from engine.update_verifier import signing_bytes
from test_update_verifier import NOW


@pytest.mark.skipif(os.name != 'nt' or os.environ.get('MEETINGSPLIT_REAL_REGISTRY_QA') != '1',
                    reason='Explicit isolated Windows QA only')
def test_real_hklm_write_flush_readback(monkeypatch):
    import winreg
    assert os.environ.get('GITHUB_ACTIONS') == 'true'
    assert os.environ.get('RUNNER_ENVIRONMENT') == 'github-hosted'
    path = r'SOFTWARE\MeetingSplit-QA-' + uuid.uuid4().hex
    view = winreg.KEY_WOW64_64KEY
    access = winreg.KEY_READ | winreg.KEY_WRITE | view
    initial = dict(schema=1, product='MeetingSplit', platform='windows-x64',
                   version='1.0.1', sequence=1)
    key = Ed25519PrivateKey.generate()
    keys = {'qa': key.public_key().public_bytes_raw()}
    manifest = dict(schema=1, product='MeetingSplit', platform='windows-x64',
                    channel='stable', version='1.0.2', sequence=2,
                    issued_at='2026-11-28T12:00:00Z', expires_at='2026-12-05T12:00:00Z',
                    filename='MeetingSplit_Setup_v1.0.2.exe', bytes=1,
                    sha256=hashlib.sha256(b'x').hexdigest(), key_id='qa')
    raw = json.dumps(manifest).encode()
    signature = base64.b64encode(key.sign(signing_bytes(manifest))).decode()
    monkeypatch.setattr(anchor, 'KEY', path)
    monkeypatch.setattr(writer, 'KEY', path)
    # Assert a new isolated path before any creation.
    with pytest.raises(FileNotFoundError):
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path, 0, winreg.KEY_READ | view):
            pass
    try:
        with winreg.CreateKeyEx(winreg.HKEY_LOCAL_MACHINE, path, 0, access) as handle:
            winreg.SetValueEx(handle, anchor.VALUE, 0, winreg.REG_SZ, json.dumps(initial))
            winreg.FlushKey(handle)
        # Elevated writer path is deliberately rejected by read-only client.
        with pytest.raises(ValueError, match='writable'):
            anchor.read_machine_floor()
        result = writer.advance_machine_floor(raw, signature, trusted_keys=keys, now=NOW)
        assert result == {'version': '1.0.2', 'sequence': 2}
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path, 0, winreg.KEY_READ | view) as handle:
            persisted, kind = winreg.QueryValueEx(handle, anchor.VALUE)
        assert kind == winreg.REG_SZ and anchor._decode(persisted) == result
        with pytest.raises(ValueError):
            writer.advance_machine_floor(raw, signature, trusted_keys=keys, now=NOW)
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path, 0, winreg.KEY_READ | view) as handle:
            assert winreg.QueryValueEx(handle, anchor.VALUE) == (persisted, kind)
    finally:
        try:
            winreg.DeleteKeyEx(winreg.HKEY_LOCAL_MACHINE, path, view, 0)
        except FileNotFoundError:
            pass
    with pytest.raises(FileNotFoundError):
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path, 0, winreg.KEY_READ | view):
            pass
