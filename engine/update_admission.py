"""Offline pre-reservation admission checks; does not grant launch permission.

The trusted caller must supply deployment-owned trust roots and current
receipt pin, not metadata from the update server or per-user state.
No network, persistence, elevation, installer execution or UI wiring.
"""
from .update_installed_identity import verify_installed_identity
from .update_machine_anchor import read_machine_floor
from .update_verifier import verify_manifest, SHA256_RE


def inspect_admission(installed_root, installed_receipt, installed_signature,
                      manifest, manifest_signature, *,
                      trusted_receipt_keys, trusted_update_keys,
                      current_receipt_sha256, required_paths, now,
                      explicit_check=False, cancel=None):
    """Check a fresh release only if installed identity matches machine floor.

    A machine floor ahead of the installed release is a recovery situation,
    not permission to accept a new release through this fresh-check path.
    This read-only result is not a reservation or authorization to install.
    """
    if explicit_check is not True:
        raise ValueError('Explicit update check consent required')
    if (not isinstance(current_receipt_sha256, str) or
            not SHA256_RE.fullmatch(current_receipt_sha256)):
        raise ValueError('Trusted current receipt pin required')
    floor = read_machine_floor()
    actual = verify_installed_identity(
        installed_root, installed_receipt, installed_signature,
        trusted_keys=trusted_receipt_keys, minimum_version=floor['version'],
        minimum_sequence=floor['sequence'], required_paths=required_paths,
        cancel=cancel)
    if (actual.version != floor['version'] or actual.sequence != floor['sequence']
            or actual.receipt_sha256 != current_receipt_sha256):
        raise ValueError('Installed release differs from trusted machine identity')
    update = verify_manifest(manifest, manifest_signature, trusted_keys=trusted_update_keys,
                             current_version=actual.version, highest_sequence=actual.sequence,
                             now=now)
    if update.installed_receipt_sha256 is None:
        raise ValueError('Bound schema-2 update manifest required')
    if cancel:
        cancel.check()
    if read_machine_floor() != floor:
        raise ValueError('Machine floor changed during admission')
    return update
