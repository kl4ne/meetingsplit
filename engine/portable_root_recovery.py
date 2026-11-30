"""Coordinated portable recovery of a quiescent protected data root.

Only authenticated current profile and admitted meeting generations are included.
Legacy files, unadmitted recordings, old generations and runtime files are not.
The caller must stop all writers; generation checks detect cooperative changes.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import tempfile

from .encrypted_generation import Vault, _check
from .encrypted_objects import NAMESPACE, _project_id, _root
from .encrypted_profile import PROFILE_NAMESPACE
from .portable_meeting_recovery import (
    INVENTORY, _destination, _read, _write, backup_meeting, restore_meeting,
)
from .portable_profile_recovery import backup_profile, restore_profile
from .portable_recovery import seal, unseal, RecoveryError

ROOT_INDEX = "root-index.enc"
PROFILE = "profile.enc"
MEETINGS = "meetings"
MAX_MEETINGS = 1000
HEX = re.compile(r"[0-9a-f]{64}")


def _cancel(cancelled):
    if cancelled is not None and cancelled():
        raise RuntimeError("Protected root recovery cancelled")


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(",",":"), ensure_ascii=True).encode("ascii")


def _digest(path):
    return hashlib.sha256(_read(path)).hexdigest()


def _names(root, identity):
    profiles, meetings = [], []
    for path in root.iterdir():
        for prefix, collection in ((PROFILE_NAMESPACE, profiles), (NAMESPACE, meetings)):
            if not path.name.casefold().startswith(prefix.casefold()):
                continue
            if not path.name.startswith(prefix):
                raise RecoveryError("Malformed protected namespace")
            project = _project_id(path.name[len(prefix):])
            _check(path, directory=True)
            collection.append(project)
    if profiles != [identity]:
        raise RecoveryError("Expected exactly the selected encrypted profile")
    if len(meetings) > MAX_MEETINGS:
        raise RecoveryError("Protected root meeting count exceeds bound")
    return sorted(meetings)


def _generations(root, identity, meetings):
    profile = Vault(root / (PROFILE_NAMESPACE + identity), identity)
    return (profile.recover_versioned()[0], {
        project: Vault(root / (NAMESPACE + project), project).recover_versioned()[0]
        for project in meetings
    })


def _index(raw):
    data = json.loads(raw)
    if (not isinstance(data, dict) or set(data) != {"schema","profile_sha256","meetings"}
            or type(data["schema"]) is not int or data["schema"] != 1
            or not isinstance(data["profile_sha256"], str) or not HEX.fullmatch(data["profile_sha256"])):
        raise RecoveryError("Invalid protected root inventory")
    members = data["meetings"]
    if not isinstance(members, list) or len(members) > MAX_MEETINGS:
        raise RecoveryError("Invalid protected root member count")
    projects = []
    for member in members:
        if (not isinstance(member, dict) or set(member) != {"project_id","inventory_sha256"}
                or not isinstance(member["inventory_sha256"], str)
                or not HEX.fullmatch(member["inventory_sha256"])):
            raise RecoveryError("Invalid protected root member")
        projects.append(_project_id(member["project_id"]))
    if projects != sorted(set(projects)):
        raise RecoveryError("Invalid or duplicate protected root project order")
    return data, projects


def _archive_check(archive, index, projects):
    _check(archive, directory=True)
    if {p.name for p in archive.iterdir()} != {ROOT_INDEX, PROFILE, MEETINGS}:
        raise RecoveryError("Unexpected protected root archive member")
    folder = archive / MEETINGS
    _check(folder, directory=True)
    if {p.name for p in folder.iterdir()} != set(projects):
        raise RecoveryError("Missing or unexpected protected root meeting")
    if _digest(archive / PROFILE) != index["profile_sha256"]:
        raise RecoveryError("Protected profile ciphertext receipt mismatch")
    for member in index["meetings"]:
        directory = folder / member["project_id"]
        _check(directory, directory=True)
        if _digest(directory / INVENTORY) != member["inventory_sha256"]:
            raise RecoveryError("Protected meeting inventory receipt mismatch")


def backup_root(base, profile_id, destination, recovery_key, *, quiescent=False, cancelled=None):
    """Publish one verified portable archive without copying plaintext files."""
    if quiescent is not True:
        raise RecoveryError("Stop all protected data writers before root backup")
    identity = _project_id(profile_id)
    root = _root(base)
    destination = _destination(destination)
    if destination.is_relative_to(root):
        raise RecoveryError("Backup destination must be outside the source root")
    projects = _names(root, identity)
    initial = _generations(root, identity, projects)
    _cancel(cancelled)
    with tempfile.TemporaryDirectory(prefix=".ms-root-recovery-", dir=destination.parent) as temporary:
        stage = Path(temporary) / "archive"
        stage.mkdir()
        (stage / MEETINGS).mkdir()
        members = []
        for project in projects:
            _cancel(cancelled)
            directory = stage / MEETINGS / project
            result = backup_meeting(root, project, directory, recovery_key, cancelled=cancelled)
            if result["metadata_generation"] != initial[1][project]:
                raise RecoveryError("Meeting changed during root backup")
            members.append({"project_id":project,"inventory_sha256":_digest(directory / INVENTORY)})
        profile = backup_profile(root, identity, recovery_key, cancelled=cancelled)
        _write(stage / PROFILE, profile)
        index = {"schema":1,"profile_sha256":hashlib.sha256(profile).hexdigest(),"meetings":members}
        raw = _json(index)
        _index(raw)
        _write(stage / ROOT_INDEX, seal({"root-index.json":raw}, identity, recovery_key))
        _archive_check(stage, index, projects)
        _cancel(cancelled)
        if _names(root, identity) != projects or _generations(root, identity, projects) != initial:
            raise RecoveryError("Protected root changed during backup")
        if destination.exists() or destination.is_symlink():
            raise FileExistsError("Protected root backup destination already exists")
        stage.rename(destination)
    return {"profile_id":identity,"meetings":len(projects)}


def restore_root(destination, profile_id, archive, recovery_key, *, explicit=False, cancelled=None,
                 fault=lambda _: None):
    """Restore into a new root, publishing only after every component verifies."""
    if explicit is not True:
        raise RecoveryError("Explicit protected root restore authorization required")
    identity = _project_id(profile_id)
    destination = _destination(destination)
    archive = Path(archive).absolute()
    _check(archive, directory=True)
    archive = _root(archive)
    if destination.is_relative_to(archive):
        raise RecoveryError("Restore destination must be outside the backup archive")
    objects = unseal(_read(archive / ROOT_INDEX), identity, recovery_key)
    if set(objects) != {"root-index.json"}:
        raise RecoveryError("Invalid protected root inventory scope")
    index, projects = _index(objects["root-index.json"])
    _archive_check(archive, index, projects)
    profile = _read(archive / PROFILE)
    # Verify the profile envelope and receipt before creating the owned stage.
    if hashlib.sha256(profile).hexdigest() != index["profile_sha256"]:
        raise RecoveryError("Protected profile ciphertext receipt mismatch")
    unseal(profile, identity, recovery_key)
    _cancel(cancelled)
    # Internal staging root must be usable by the existing protected restore
    # adapters. It is not a configured user root and contains only ciphertext.
    with tempfile.TemporaryDirectory(prefix=".ms-root-recovery-", dir=destination.parent) as temporary:
        stage = Path(temporary) / "data"
        stage.mkdir()
        for project in projects:
            _cancel(cancelled)
            directory = archive / MEETINGS / project
            if _digest(directory / INVENTORY) != next(
                    m["inventory_sha256"] for m in index["meetings"] if m["project_id"] == project):
                raise RecoveryError("Protected meeting inventory changed")
            restore_meeting(stage, project, directory, recovery_key, explicit=True, cancelled=cancelled)
        restore_profile(stage, identity, recovery_key, profile, explicit=True, cancelled=cancelled)
        if _names(stage, identity) != projects:
            raise RecoveryError("Restored protected root membership mismatch")
        _archive_check(archive, index, projects)
        fault("verified")
        _cancel(cancelled)
        if destination.exists() or destination.is_symlink():
            raise FileExistsError("Protected root restore destination already exists")
        stage.rename(destination)
        fault("published")
    return {"profile_id":identity,"meetings":len(projects)}
