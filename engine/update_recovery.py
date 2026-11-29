"""Recover an already installed release without lowering the machine floor.

This offline candidate does not discover trusted roots or configure trust.
The future trusted host must supply the installed root and independent keys.
No installer execution, registry writes, or repair of missing state.
"""
from . import update_state as state
from .update_installed_identity import verify_installed_identity
from .update_machine_anchor import read_machine_floor


def recover_confirmed_installation(root, installed_root, receipt, signature, *,
                                   trusted_update_keys, trusted_receipt_keys,
                                   required_paths, explicit_recovery=False,
                                   cancel=None):
    """Complete a previously reserved install only after three-way agreement.

    Signed historical reservation, verified installed bytes and machine floor
    must agree exactly on version/sequence. If the reservation is absent or
    the floor has advanced further, fail closed. A privileged single-writer
    host and trust provisioning remain prerequisites for production use.
    Confirmation requires a schema-2 manifest binding the exact receipt bytes;
    the already-confirmed return is a no-op, not historical release attestation.
    """
    if explicit_recovery is not True:
        raise ValueError('Explicit installation recovery required')
    from .job import _job_lock
    root = state._root(root)
    with _job_lock(root):
        saved = state._read(root)
        floor = read_machine_floor()
        previous = state._verify_pending(saved, trusted_update_keys, None)
        state._check_trusted_floor(saved, previous, floor)
        actual = verify_installed_identity(
            installed_root, receipt, signature,
            trusted_keys=trusted_receipt_keys,
            minimum_version=floor['version'],
            minimum_sequence=floor['sequence'],
            required_paths=required_paths, cancel=cancel)
        identity = state._identity(actual.version, actual.sequence)
        if identity != floor:
            raise ValueError('Installed receipt differs from machine floor')
        if read_machine_floor() != floor:
            raise ValueError('Machine floor changed during recovery')
        if cancel:
            cancel.check()
        if saved['pending'] is None:
            if saved['installed'] != identity:
                raise ValueError('Missing matching reservation; trusted recovery required')
            return 'already_confirmed'
        if previous is None or identity != state._identity(previous.version, previous.sequence):
            raise ValueError('Installed receipt differs from pending reservation')
        if (previous.installed_receipt_sha256 is None or
                actual.receipt_sha256 != previous.installed_receipt_sha256):
            raise ValueError('Installed receipt does not match signed release binding')
        state._write(root, {'schema': 1, 'installed': identity, 'pending': None})
        return 'confirmed'
