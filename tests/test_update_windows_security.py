"""Windows state sealing and Authenticode inspection, no installer execution."""
import hashlib
import os
from pathlib import Path
import pytest
from engine import update_dpapi as dpapi,update_state as state,update_authenticode as auth
from test_update_state import setup,PAYLOAD


@pytest.mark.skipif(os.name!='nt',reason='Actual Windows DPAPI required')
def test_real_dpapi_roundtrip_and_corruption():
    plain=b'private synthetic state'
    blob=dpapi.seal(plain)
    assert blob.startswith(dpapi.PREFIX) and plain not in blob
    assert dpapi.unseal(blob)==plain
    assert dpapi.seal(plain)!=blob
    with pytest.raises(ValueError):
        dpapi.unseal(blob[:-1]+bytes([blob[-1]^1]))
    with pytest.raises(ValueError):
        dpapi.unseal(plain)


@pytest.mark.skipif(os.name!='nt',reason='Actual Windows DPAPI required')
def test_state_is_sealed_and_plaintext_replacement_fails(setup):
    root,opts,envelope=setup
    state.accept_update(root,*envelope(),**opts)
    path=root/state.STATE
    raw=path.read_bytes()
    assert raw.startswith(dpapi.PREFIX)
    assert b'"installed"' not in raw
    path.write_bytes(dpapi.unseal(raw))
    with pytest.raises(ValueError,match='Protected update state'):
        state.pending_update(root,**opts)


def test_state_hardlink_rejected(setup):
    root,opts,_=setup
    path=root/state.STATE
    alias=root/'alias'
    try:
        os.link(path,alias)
    except OSError as exc:
        pytest.skip('Hardlinks unavailable: '+str(exc))
    with pytest.raises(ValueError,match='linked update state'):
        state.pending_update(root,**opts)


def test_authenticode_requires_pin_and_platform_status(setup,monkeypatch):
    root,opts,envelope=setup
    update=state.accept_update(root,*envelope(),**opts)
    path=root/update.filename
    path.write_bytes(PAYLOAD)
    pin='a'*64
    with pytest.raises(ValueError,match='trusted Authenticode signer'):
        auth.verify_authenticode(path,update,trusted_certificate_hashes=[])
    for info in ({'status':'NotSigned','signature_type':'None','certificate_sha256':None},
                 {'status':'Valid','signature_type':'Catalog','certificate_sha256':pin},
                 {'status':'Valid','signature_type':'Authenticode','certificate_sha256':'b'*64}):
        monkeypatch.setattr(auth,'_inspect',lambda p,info=info:info)
        with pytest.raises(ValueError,match='not trusted'):
            auth.verify_authenticode(path,update,trusted_certificate_hashes=[pin])
    monkeypatch.setattr(auth,'_inspect',lambda p:{'status':'Valid','signature_type':'Authenticode','certificate_sha256':pin})
    assert auth.verify_authenticode(path,update,trusted_certificate_hashes=[pin])


@pytest.mark.skipif(os.name!='nt',reason='Actual Windows Authenticode inspection required')
def test_windows_unsigned_file_rejected(setup):
    root,opts,envelope=setup
    update=state.accept_update(root,*envelope(),**opts)
    path=root/update.filename
    path.write_bytes(PAYLOAD)
    info=auth._inspect(path)
    assert info['status']!='Valid'
    with pytest.raises(ValueError,match='not trusted'):
        auth.verify_authenticode(path,update,trusted_certificate_hashes=['a'*64])


def test_authenticode_rechecks_bytes_after_inspection(setup,monkeypatch):
    root,opts,envelope=setup
    update=state.accept_update(root,*envelope(),**opts)
    path=root/update.filename
    path.write_bytes(PAYLOAD)
    def inspect(p):
        p.write_bytes(b'x'*len(PAYLOAD))
        return {'status':'Valid','signature_type':'Authenticode','certificate_sha256':'a'*64}
    monkeypatch.setattr(auth,'_inspect',inspect)
    with pytest.raises(ValueError,match='digest mismatch'):
        auth.verify_authenticode(path,update,trusted_certificate_hashes=['a'*64])
