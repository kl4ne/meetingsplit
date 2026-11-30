"""Portable recovery of one meeting's current authenticated metadata and media.

The archive is a directory of encrypted files, with a sealed inventory binding
every member. Single coordinating writer and trusted local storage required.
No profile/queue backup, legacy migration or user-facing activation.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

from .encrypted_generation import Vault, _check
from .encrypted_objects import NAMESPACE, _root, _project_id
from .encrypted_meeting import EncryptedMeeting, _decode
from .encrypted_media import SOURCE, INDEX, MAX_SOURCE, MAX_INDEX, _open
from .encrypted_media_reader import MAX_MANIFEST
from .encrypted_media_decode import MAX_FRAGMENT, MAX_FRAGMENTS, FRAME_BYTES
from .portable_recovery import seal, unseal, MAX_TOTAL, MAX_META, HEADER, TAG, LENGTH
from .portable_stream_recovery import backup_file, restore_file
from .storage_policy import require_legacy_location

METADATA = "metadata.enc"
INVENTORY = "inventory.enc"
MAX_ENVELOPE = HEADER.size + MAX_TOTAL + MAX_META + LENGTH.size + TAG
HEX = re.compile(r"[0-9a-f]{64}")
ID = re.compile(r"[0-9a-f]{32}")


def _cancel(cancelled):
    if cancelled is not None and cancelled():
        raise RuntimeError("Meeting recovery cancelled")


def _read(path):
    if _check(path).st_size > MAX_ENVELOPE:
        raise ValueError("Recovery envelope exceeds bound")
    with path.open("rb") as handle:
        data = handle.read(MAX_ENVELOPE + 1)
    if len(data) > MAX_ENVELOPE:
        raise ValueError("Recovery envelope exceeds bound")
    return data


def _write(path, data):
    with path.open("xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())


def _destination(path):
    path = Path(path).absolute()
    parent = _root(path.parent)
    destination = parent / path.name
    require_legacy_location(destination)
    if destination.exists() or destination.is_symlink():
        raise FileExistsError("Meeting backup destination already exists")
    return destination


def _layout(batch, count):
    if not isinstance(batch, str) or not ID.fullmatch(batch):
        raise ValueError("Invalid media batch identifier")
    if type(count) is not int or not 1 <= count <= MAX_FRAGMENTS:
        raise ValueError("Invalid media fragment count")
    return [(SOURCE, MAX_SOURCE), (INDEX, MAX_INDEX),
            (batch + "/manifest.vault", MAX_MANIFEST)] + [
                (batch + f"/{index:04d}.vault", MAX_FRAGMENT) for index in range(count)]


def _binding(project, path):
    if "/" not in path:
        return project, path
    batch, name = path.split("/")
    return project + "-" + batch, name


def _inventory(raw):
    value = json.loads(raw)
    if (not isinstance(value, dict) or set(value) != {"schema","batch","count","metadata_sha256","entries"}
            or type(value["schema"]) is not int or value["schema"] != 1
            or not isinstance(value["metadata_sha256"], str) or not HEX.fullmatch(value["metadata_sha256"])):
        raise ValueError("Invalid meeting backup inventory")
    layout = _layout(value["batch"], value["count"])
    entries = value["entries"]
    if not isinstance(entries, list) or len(entries) != len(layout):
        raise ValueError("Invalid meeting backup member count")
    for entry, (path, limit) in zip(entries, layout):
        if (not isinstance(entry, dict) or set(entry) != {"path","plaintext_bytes","sha256"}
                or entry["path"] != path or type(entry["plaintext_bytes"]) is not int
                or not 0 < entry["plaintext_bytes"] <= limit
                or not isinstance(entry["sha256"], str) or not HEX.fullmatch(entry["sha256"])):
            raise ValueError("Invalid meeting backup member")
    return value, layout


def _check_archive(archive, inventory):
    _check(archive, directory=True)
    if {p.name for p in archive.iterdir()} != {METADATA, INVENTORY, "media"}:
        raise ValueError("Unexpected meeting backup member")
    media = archive / "media"
    _check(media, directory=True)
    batch = inventory["batch"]
    if {p.name for p in media.iterdir()} != {SOURCE, INDEX, batch}:
        raise ValueError("Unexpected meeting media member")
    _check(media / batch, directory=True)
    expected = {"manifest.vault", *(f"{i:04d}.vault" for i in range(inventory["count"]))}
    if {p.name for p in (media / batch).iterdir()} != expected:
        raise ValueError("Unexpected meeting fragment member")


def backup_meeting(base, identity, destination, recovery_key, *, cancelled=None):
    root = _root(base)
    identity = _project_id(identity)
    destination = _destination(destination)
    folder = root / (NAMESPACE + identity)
    vault = Vault(folder, identity)
    # Hold the existing metadata lock while capturing current generation and
    # immutable admitted media. Do not copy old generations or orphan stages.
    with vault._lock():
        generation, objects = vault._recover_versioned()
        manifest, _, _, _ = _decode(objects, identity)
        _cancel(cancelled)
        reader = _open(folder / "media", identity, manifest, cancelled=cancelled)
        batch = reader.directory.name
        count = len(reader._manifest["fragments"])
        layout = _layout(batch, count)
        with tempfile.TemporaryDirectory(prefix=".restore-cipher-", dir=destination.parent) as temporary:
            stage = Path(temporary) / "backup"
            stage.mkdir()
            (stage / "media" / batch).mkdir(parents=True)
            metadata = seal(objects, identity, recovery_key)
            _write(stage / METADATA, metadata)
            entries = []
            for path, limit in layout:
                _cancel(cancelled)
                project, name = _binding(identity, path)
                receipt = backup_file(folder / "media" / path, stage / "media" / path,
                    project, name, recovery_key, max_total_bytes=limit, cancelled=cancelled)
                entries.append({"path":path,"plaintext_bytes":receipt["plaintext_bytes"],"sha256":receipt["sha256"]})
            # Immutable-media contract: check receipts against the authenticated
            # original and fragment manifest before accepting a snapshot.
            if entries[0]["sha256"] != manifest["source_sha256"] or entries[0]["plaintext_bytes"] != manifest["source_bytes"]:
                raise ValueError("Backup source receipt mismatch")
            for entry, fragment in zip(entries[3:], reader._manifest["fragments"]):
                if entry["sha256"] != fragment["sha256"] or entry["plaintext_bytes"] != fragment["samples"] * FRAME_BYTES:
                    raise ValueError("Backup fragment receipt mismatch")
            index = {"schema":1,"batch":batch,"count":count,
                "metadata_sha256":hashlib.sha256(metadata).hexdigest(),"entries":entries}
            raw = json.dumps(index, sort_keys=True, separators=(",",":")).encode("ascii")
            _inventory(raw)
            _write(stage / INVENTORY, seal({"index.json":raw}, identity, recovery_key))
            _check_archive(stage, index)
            _cancel(cancelled)
            if vault._recover_versioned()[0] != generation:
                raise ValueError("Meeting generation changed during backup")
            if destination.exists() or destination.is_symlink():
                raise FileExistsError("Meeting backup destination already exists")
            stage.rename(destination)
    return {"project_id":identity,"files":len(entries),"metadata_generation":generation}


def restore_meeting(base, identity, archive, recovery_key, *, explicit=False, cancelled=None, fault=lambda _: None):
    if explicit is not True:
        raise ValueError("Explicit meeting restore authorization required")
    identity = _project_id(identity)
    root = _root(base)
    archive = Path(archive).absolute()
    _check(archive, directory=True)
    archive = _root(archive)
    index_objects = unseal(_read(archive / INVENTORY), identity, recovery_key)
    if set(index_objects) != {"index.json"}:
        raise ValueError("Invalid meeting backup inventory scope")
    index, layout = _inventory(index_objects["index.json"])
    _check_archive(archive, index)
    metadata = _read(archive / METADATA)
    if hashlib.sha256(metadata).hexdigest() != index["metadata_sha256"]:
        raise ValueError("Meeting backup metadata receipt mismatch")
    objects = unseal(metadata, identity, recovery_key)
    manifest, _, _, _ = _decode(objects, identity)
    destination = root / (NAMESPACE + identity)
    if destination.exists() or destination.is_symlink():
        raise FileExistsError("Meeting restore destination already exists")
    _cancel(cancelled)
    with tempfile.TemporaryDirectory(prefix=".restore-cipher-", dir=root) as temporary:
        stage = Path(temporary) / "vault"
        vault = Vault.create(stage, identity)
        vault.publish(objects)
        (stage / "media" / index["batch"]).mkdir(parents=True)
        for entry, (path, limit) in zip(index["entries"], layout):
            _cancel(cancelled)
            project, name = _binding(identity, path)
            actual = restore_file(archive / "media" / path, stage / "media" / path,
                project, name, recovery_key, max_total_bytes=limit, explicit=True, cancelled=cancelled)
            if (actual["sha256"], actual["plaintext_bytes"]) != (entry["sha256"], entry["plaintext_bytes"]):
                raise ValueError("Meeting backup media receipt mismatch")
        if vault.recover() != objects:
            raise ValueError("Restored meeting metadata mismatch")
        _open(stage / "media", identity, manifest, cancelled=cancelled)
        fault("verified")
        _cancel(cancelled)
        if destination.exists() or destination.is_symlink():
            raise FileExistsError("Meeting restore destination already exists")
        stage.rename(destination)
        fault("published")
    return EncryptedMeeting.open_internal(root, identity)
