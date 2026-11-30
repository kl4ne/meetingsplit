"""Portable current profile recovery with authenticated queue-project receipts.

This is the profile half of coordinated recovery: referenced admitted meetings
must already be restored into the target root. No queue source relocation,
whole-root transaction, automatic legacy migration or user-facing activation.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import tempfile

from . import job
from .encrypted_batch import INDEX, PREFIX, _index, _queue
from .encrypted_dictionary import OBJECT, MAX_BYTES, _loads
from .encrypted_generation import Vault, _check
from .encrypted_meeting import _decode
from .encrypted_media import _open
from .encrypted_objects import NAMESPACE, _root, _project_id
from .encrypted_profile import EncryptedProfile, PROFILE_NAMESPACE
from .encrypted_transcription import _settings, _settings_hash
from .portable_recovery import seal, unseal, RecoveryError

RECEIPTS = "profile-recovery.json"


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(",",":"), ensure_ascii=True).encode("ascii")


def _digest(objects):
    return hashlib.sha256(_json([
        [name, len(data), hashlib.sha256(data).hexdigest()]
        for name, data in sorted(objects.items())
    ])).hexdigest()


def _references(objects):
    ids = _index(objects)
    allowed = {INDEX, OBJECT, *(PREFIX + identity + ".json" for identity in ids)}
    if set(objects) - allowed:
        raise RecoveryError("Unknown encrypted profile object")
    if OBJECT in objects:
        if len(objects[OBJECT]) > MAX_BYTES:
            raise RecoveryError("Encrypted dictionary exceeds its bound")
        _loads(objects[OBJECT])
    refs = {}
    for queue_id in ids:
        queue = _queue(objects, queue_id)
        settings = queue["settings"]
        expected = _settings_hash(_settings(settings["model"], settings["language"],
            settings["preserve_quality"], settings["cpu_only"], settings.get("model_identity")))
        for entry in queue["entries"]:
            project = entry["project_id"]
            if project in refs:
                raise RecoveryError("Duplicate queue project reference")
            if entry["status"] == "running":
                raise RecoveryError("Stop the active queue before profile recovery")
            refs[project] = (entry, expected)
    return refs


def _receipts(root, objects, *, cancelled=None):
    result = {}
    for identity, (entry, settings_hash) in sorted(_references(objects).items()):
        if cancelled is not None and cancelled():
            raise RuntimeError("Profile recovery cancelled")
        folder = root / (NAMESPACE + identity)
        if not folder.exists() and not folder.is_symlink():
            if entry["status"] == "complete":
                raise RecoveryError("Completed queue meeting is missing")
            # Unadmitted entries still depend on the original recording path.
            result[identity] = None
            continue
        vault = Vault(folder, identity)
        with vault._lock():
            _, meeting_objects = vault._recover_versioned()
            manifest, completed, _, _ = _decode(meeting_objects, identity)
            if (manifest["source_sha256"], manifest["source_bytes"], manifest["settings_sha256"]) != (
                    entry["source_sha256"], entry["source_bytes"], settings_hash):
                raise RecoveryError("Queue meeting identity mismatch")
            if entry["status"] == "complete" and (
                    manifest["status"] != "complete" or len(completed) != manifest["part_count"]):
                raise RecoveryError("Completed queue entry has incomplete meeting")
            reader = _open(folder / "media", identity, manifest, cancelled=cancelled)
            result[identity] = {"metadata_sha256": _digest(meeting_objects),
                                "media_sha256": hashlib.sha256(_json(reader._manifest)).hexdigest()}
    return result


def backup_profile(base, identity, recovery_key, *, cancelled=None):
    """Return ciphertext only; admitted meetings require separate matching backups."""
    root = _root(base)
    identity = _project_id(identity)
    profile = EncryptedProfile.open_internal(root, identity)
    # Match queue runner lock order: job lock, then profile/meeting vault locks.
    with job._job_lock(profile._vault.root), profile._vault._lock():
        _, objects = profile._vault._recover_versioned()
        receipts = _receipts(root, objects, cancelled=cancelled)
        payload = dict(objects)
        payload[RECEIPTS] = _json({"schema":1,"projects":receipts})
        if cancelled is not None and cancelled():
            raise RuntimeError("Profile recovery cancelled")
        return seal(payload, identity, recovery_key)


def _require_no_profile(root):
    if any(p.name.casefold().startswith(PROFILE_NAMESPACE.casefold()) for p in root.iterdir()):
        raise RecoveryError("Restore requires a root without an existing encrypted profile")


def restore_profile(base, identity, recovery_key, backup, *, explicit=False, cancelled=None,
                    fault=lambda _: None):
    """Restore a new profile only if every admitted meeting receipt matches."""
    if explicit is not True:
        raise RecoveryError("Explicit profile restore authorization required")
    identity = _project_id(identity)
    payload = unseal(backup, identity, recovery_key)
    raw = payload.pop(RECEIPTS, None)
    if raw is None:
        raise RecoveryError("Missing profile recovery receipts")
    saved = json.loads(raw)
    if not isinstance(saved, dict) or set(saved) != {"schema","projects"} or type(saved["schema"]) is not int or saved["schema"] != 1:
        raise RecoveryError("Invalid profile recovery receipts")
    root = _root(base)
    _check(root, directory=True)
    _require_no_profile(root)
    if saved["projects"] != _receipts(root, payload, cancelled=cancelled):
        raise RecoveryError("Restored queue meeting receipts differ")
    destination = root / (PROFILE_NAMESPACE + identity)
    with tempfile.TemporaryDirectory(prefix=".restore-cipher-", dir=root) as temporary:
        stage = Path(temporary) / "profile"
        vault = Vault.create(stage, identity)
        if payload:
            vault.publish(payload)
        if vault.recover() != payload:
            raise RecoveryError("Staged profile verification failed")
        fault("verified")
        if cancelled is not None and cancelled():
            raise RuntimeError("Profile recovery cancelled")
        _require_no_profile(root)
        stage.rename(destination)
        fault("published")
    restored = EncryptedProfile.open_internal(root, identity)
    if restored.snapshot() != payload:
        raise RecoveryError("Published profile verification failed")
    return restored
