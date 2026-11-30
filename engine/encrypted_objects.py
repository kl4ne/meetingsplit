"""Internal engine object-store boundary; not connected to user jobs.

The bounded v2 container and generation store have already been exercised in
QA. This adapter reserves a separate namespace and accepts only logical objects.
Encrypted mode remains unavailable to the desktop and production dispatcher.
"""
from __future__ import annotations

from pathlib import Path
import re
import sys
import uuid

from .storage_policy import require_legacy_location, StorageModeError

NAMESPACE = "MeetingSplitVault-"
IDENTITY = re.compile(r"[0-9a-f]{32}")


def _root(base):
    if sys.platform != "win32":
        raise StorageModeError("Encrypted storage requires Windows")
    from desktop.storage import validate_local_folder
    return require_legacy_location(validate_local_folder(Path(base)))


def _project_id(value):
    if not isinstance(value,str) or not IDENTITY.fullmatch(value):
        raise StorageModeError("Invalid opaque encrypted project ID")
    return value


class EncryptedObjects:
    """Bounded snapshots; caller coordinates whole-session writes.

    No plaintext path API and no fallback backend. All read results are
    returned only after complete authentication by the generation store.
    """

    def __init__(self, vault, identity):
        self._vault = vault
        self.identity = identity

    @classmethod
    def create_internal(cls, base, identity=None):
        from .encrypted_generation import Vault
        root = _root(base)
        identity = _project_id(identity) if identity is not None else uuid.uuid4().hex
        return cls(Vault.create(root / (NAMESPACE+identity),identity),identity)

    @classmethod
    def open_internal(cls, base, identity):
        identity = _project_id(identity)
        root = _root(base)
        from .encrypted_generation import Vault
        obj = cls(Vault(root / (NAMESPACE+identity),identity),identity)
        obj.snapshot()
        return obj

    def snapshot(self):
        return self._vault.recover()

    def snapshot_versioned(self):
        return self._vault.recover_versioned()

    def commit(self, objects, *, expected_generation=None):
        return self._vault.publish(objects, expected_generation=expected_generation)
