"""Explicit copy-only migration of the legacy personal dictionary.

No legacy meeting or queue is silently converted: their historical receipts
and processing plans are not interchangeable with protected transcription.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import job
from .custom_dictionary import NAME
from .encrypted_dictionary import OBJECT, MAX_BYTES, _loads
from .encrypted_generation import _check
from .encrypted_objects import _root
from .portable_recovery import RecoveryError


def _snapshot(root):
    path = root / NAME
    before = _check(path)
    if before.st_size > MAX_BYTES:
        raise RecoveryError("Legacy dictionary exceeds its bound")
    with path.open("rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    after = _check(path)
    identity = lambda s: (s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_ino, s.st_dev)
    if len(raw) != before.st_size or len(raw) > MAX_BYTES or identity(before) != identity(after):
        raise RecoveryError("Legacy dictionary changed during migration")
    return raw, _loads(raw)


def migrate_dictionary(base, profile, *, expected_source_hash, expected_generation,
                       explicit=False, cancelled=None):
    """Copy validated rules into an empty dictionary slot, preserving legacy bytes."""
    if explicit is not True:
        raise RecoveryError("Explicit legacy dictionary migration authorization required")
    root = _root(base)
    if cancelled is not None and cancelled():
        raise RuntimeError("Dictionary migration cancelled")
    with job._job_lock(root):
        raw, parsed = _snapshot(root)
        digest = hashlib.sha256(raw).hexdigest()
        if digest != expected_source_hash:
            raise RecoveryError("Legacy dictionary changed; review it again")
        generation, objects = profile.snapshot_versioned()
        if generation != expected_generation:
            raise RecoveryError("Stale encrypted profile generation")
        if OBJECT in objects:
            raise RecoveryError("Encrypted dictionary already exists; no overwrite")
        encoded = json.dumps(parsed, ensure_ascii=False, sort_keys=True,
            separators=(",",":"), allow_nan=False).encode("utf-8")
        if len(encoded) > MAX_BYTES:
            raise RecoveryError("Migrated dictionary exceeds its bound")
        if _snapshot(root)[0] != raw:
            raise RecoveryError("Legacy dictionary changed before migration")
        if cancelled is not None and cancelled():
            raise RuntimeError("Dictionary migration cancelled")
        updated = dict(objects)
        updated[OBJECT] = encoded
        token = profile.commit(updated, expected_generation=generation)
        return {"generation":token, "rules":len(parsed["rules"]),
                "source_sha256":digest}
