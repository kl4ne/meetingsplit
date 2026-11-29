"""Restore genuine older DPAPI ciphertext and enforce an external floor."""
import pytest
from engine import update_state as state
from test_update_state import setup


def test_restored_initial_state_rejected(setup):
    root, opts, envelope = setup
    path = root/state.STATE
    old = path.read_bytes()
    state.accept_update(root, *envelope(), **opts)
    floor = {'version':'1.0.2','sequence':2}
    assert state.pending_update(root, trusted_floor=floor, **opts).sequence == 2
    path.write_bytes(old)
    for call in (
        lambda: state.pending_update(root, trusted_floor=floor, **opts),
        lambda: state.accept_update(root, *envelope(), trusted_floor=floor, **opts),
        lambda: state.accept_update(root, *envelope('1.0.3',3), trusted_floor=floor, **opts),
    ):
        with pytest.raises(ValueError, match='rollback against independent floor'):
            call()
        assert path.read_bytes() == old


def test_restored_older_reservation_rejected(setup):
    root, opts, envelope = setup
    path = root/state.STATE
    state.accept_update(root, *envelope(), **opts)
    old = path.read_bytes()
    state.accept_update(root, *envelope('1.0.4',4), **opts)
    floor = {'version':'1.0.4','sequence':4}
    path.write_bytes(old)
    with pytest.raises(ValueError, match='rollback'):
        state.accept_update(root, *envelope('1.0.5',5), trusted_floor=floor, **opts)
    with pytest.raises(ValueError, match='rollback'):
        state.confirm_installed(root, trusted_keys=opts['trusted_keys'],
                                actual_version='1.0.2', actual_sequence=2,
                                installation_verified=True, trusted_floor=floor)
    assert path.read_bytes() == old


@pytest.mark.parametrize('floor', [
    {'version':'1.0.3','sequence':2},
    {'version':'1.0.2','sequence':1},
    {'version':'1.0.1','sequence':2},
    {'version':'1.0.2','sequence':True},
    {},
])
def test_inconsistent_floor_rejected(setup,floor):
    root,opts,envelope=setup
    state.accept_update(root,*envelope(),**opts)
    with pytest.raises(ValueError):
        state.pending_update(root,trusted_floor=floor,**opts)


def test_valid_floor_survives_confirmation(setup):
    root,opts,envelope=setup
    floor={'version':'1.0.2','sequence':2}
    state.accept_update(root,*envelope(),trusted_floor={'version':'1.0.1','sequence':1},**opts)
    state.confirm_installed(root,trusted_keys=opts['trusted_keys'],
                            actual_version='1.0.2',actual_sequence=2,
                            installation_verified=True,trusted_floor=floor)
    new_opts=dict(opts,installed_version='1.0.2',installed_sequence=2)
    assert state.pending_update(root,trusted_floor=floor,**new_opts) is None
    assert state.accept_update(root,*envelope('1.0.3',3),trusted_floor=floor,**new_opts).sequence==3
