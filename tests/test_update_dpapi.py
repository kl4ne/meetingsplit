"""Windows state sealing tests; Authenticode inspection remains isolated."""
import hashlib
import os
from pathlib import Path
import pytest
from engine import update_dpapi as dpapi,update_state as state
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


