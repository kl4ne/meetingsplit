"""Internal portable dictionary recovery, not a full profile or meeting backup.

Only authenticated dictionary rules are included. Queue references and media
are intentionally excluded until coordinated recovery is implemented.
"""
from __future__ import annotations

import tempfile
from pathlib import Path

from .encrypted_dictionary import OBJECT, MAX_BYTES, _loads
from .encrypted_generation import Vault, _check
from .encrypted_objects import _root
from .encrypted_profile import EncryptedProfile, PROFILE_NAMESPACE
from .portable_recovery import seal, unseal, generate_key, RecoveryError


def backup_dictionary(profile, recovery_key):
    """Return a portable ciphertext snapshot, without writing a plaintext file."""
    _, objects = profile.snapshot_versioned()
    raw = objects.get(OBJECT)
    if not isinstance(raw, bytes) or len(raw) > MAX_BYTES:
        raise RecoveryError("No valid encrypted dictionary to back up")
    _loads(raw)
    return seal({OBJECT: raw}, profile.identity, recovery_key)


def _require_empty_profile_namespace(root):
    if any(p.name.casefold().startswith(PROFILE_NAMESPACE.casefold()) for p in root.iterdir()):
        raise RecoveryError("Restore requires a data root without an existing encrypted profile")


def restore_dictionary(base, source_identity, recovery_key, backup, *, explicit=False, fault=lambda _: None):
    """Restore dictionary only into a new DPAPI profile; never overwrite a profile.

    Caller supplies the separate recovery key and explicit consent. The directory
    is trusted local storage under a single coordinator. A crash after rename
    requires reopening, not blindly retrying. No full-profile or media recovery.
    """
    if explicit is not True:
        raise RecoveryError("Explicit dictionary restore authorization required")
    objects = unseal(backup, source_identity, recovery_key)
    if set(objects) != {OBJECT} or len(objects[OBJECT]) > MAX_BYTES:
        raise RecoveryError("Backup is not a dictionary-only snapshot")
    _loads(objects[OBJECT])
    root = _root(base)
    _check(root, directory=True)
    _require_empty_profile_namespace(root)
    destination = root / (PROFILE_NAMESPACE + source_identity)
    with tempfile.TemporaryDirectory(prefix=".restore-cipher-", dir=root) as directory:
        stage = Path(directory) / "vault"
        vault = Vault.create(stage, source_identity)
        fault("initialized")
        vault.publish(objects, fault=fault)
        if vault.recover() != objects:
            raise RecoveryError("Staged dictionary verification failed")
        fault("verified")
        _require_empty_profile_namespace(root)
        stage.rename(destination)  # Windows refuses an existing destination.
        fault("published")
        restored = EncryptedProfile.open_internal(root, source_identity)
        if restored.snapshot() != objects:
            raise RecoveryError("Published dictionary verification failed")
        return restored
