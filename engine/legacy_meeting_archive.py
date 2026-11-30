"""Portable copy-only preservation of a completed historical meeting.

Historical files are never represented as new protected inference checkpoints.
Paths and filenames are inside an authenticated inventory, not stream headers.
No plaintext output, automatic deletion, legacy resume or UI activation.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import tempfile
import uuid

from .encrypted_generation import _check
from .encrypted_objects import _root, _project_id
from .encrypted_media import BoundedSource
from .encrypted_stream import _encrypt_stream, _iter_decrypt_stream
from .meeting_history import completed_meeting
from .portable_meeting_recovery import _destination, _read, _write
from .portable_recovery import seal, unseal, RecoveryError
from .portable_stream_recovery import PORTABLE_MAGIC, _portable_material, _identity

INVENTORY = "history-index.enc"
MAX_FILES = 2048
MAX_DEPTH = 8
MAX_FILE = 4 * 1024**3
MAX_TOTAL = 16 * 1024**3
HEX = re.compile(r"[0-9a-f]{64}")


def _cancel(cancelled):
    if cancelled is not None and cancelled():
        raise RuntimeError("Historical archive cancelled")


def _path(value):
    if not isinstance(value, str) or not 1 <= len(value) <= 512:
        raise RecoveryError("Invalid historical relative path")
    parts = value.split("/")
    if len(parts) > MAX_DEPTH or any(
            not p or p in (".", "..") or p[-1] in " ." or
            any(ord(c) < 32 or c in '<>:"\\|?*' for c in p)
            for p in parts):
        raise RecoveryError("Unsafe historical relative path")
    return value


def _snapshot(folder):
    result = {}
    seen = set()
    pending = [(folder, 0)]
    total = 0
    directories = 0
    while pending:
        directory, depth = pending.pop()
        _check(directory, directory=True)
        directories += 1
        if directories > MAX_FILES or depth >= MAX_DEPTH:
            raise RecoveryError("Historical directory exceeds bound")
        for path in directory.iterdir():
            relative = _path(path.relative_to(folder).as_posix())
            if relative == ".job.lock":
                _check(path)
                continue
            folded = relative.casefold()
            if folded in seen:
                raise RecoveryError("Duplicate historical path")
            seen.add(folded)
            if path.is_dir():
                _check(path, directory=True)
                pending.append((path, depth + 1))
                continue
            stat = _check(path)
            if stat.st_size > MAX_FILE:
                raise RecoveryError("Historical file exceeds bound")
            total += stat.st_size
            if total > MAX_TOTAL or len(result) >= MAX_FILES:
                raise RecoveryError("Historical archive exceeds bound")
            result[relative] = _identity(stat)
    if "manifest.json" not in result:
        raise RecoveryError("Historical meeting manifest missing")
    return result


def _slot(index):
    return f"member-{index:04d}.enc"


def _inventory(raw):
    data = json.loads(raw)
    if not isinstance(data, dict) or set(data) != {"schema","kind","entries"} or type(data["schema"]) is not int or data["schema"] != 1 or data["kind"] != "legacy-completed-copy":
        raise RecoveryError("Invalid historical archive inventory")
    entries = data["entries"]
    if not isinstance(entries, list) or not 1 <= len(entries) <= MAX_FILES:
        raise RecoveryError("Invalid historical archive member count")
    paths, total = set(), 0
    for index, entry in enumerate(entries):
        if (not isinstance(entry, dict) or set(entry) != {"path","slot","bytes","sha256"}
                or entry["slot"] != _slot(index) or type(entry["bytes"]) is not int
                or not 0 <= entry["bytes"] <= MAX_FILE
                or not isinstance(entry["sha256"], str) or not HEX.fullmatch(entry["sha256"])):
            raise RecoveryError("Invalid historical archive member")
        path = _path(entry["path"]).casefold()
        if path in paths:
            raise RecoveryError("Duplicate historical archive path")
        paths.add(path)
        total += entry["bytes"]
    if "manifest.json" not in paths or total > MAX_TOTAL:
        raise RecoveryError("Invalid historical archive contents")
    return entries


def _verify(directory, identity, recovery_key, cancelled):
    _check(directory, directory=True)
    payload = unseal(_read(directory / INVENTORY), identity, recovery_key)
    if set(payload) != {"history.json"}:
        raise RecoveryError("Invalid historical archive scope")
    entries = _inventory(payload["history.json"])
    if {p.name for p in directory.iterdir()} != {INVENTORY, *(e["slot"] for e in entries)}:
        raise RecoveryError("Unexpected or missing historical archive member")
    _, resolve = _portable_material(recovery_key)
    for entry in entries:
        _cancel(cancelled)
        path = directory / entry["slot"]
        _check(path)
        with path.open("rb") as handle:
            chunks = _iter_decrypt_stream(handle, identity, entry["slot"],
                max_total_bytes=entry["bytes"], magic=PORTABLE_MAGIC, resolve_key=resolve)
            try:
                while True:
                    _cancel(cancelled)
                    try:
                        next(chunks)
                    except StopIteration as done:
                        receipt = done.value
                        break
            finally:
                chunks.close()
        if (receipt["plaintext_bytes"],receipt["sha256"]) != (entry["bytes"],entry["sha256"]):
            raise RecoveryError("Historical archive receipt mismatch")
    return {"archive_id":identity,"files":len(entries),"bytes":sum(e["bytes"] for e in entries)}


def verify_archive(archive, identity, recovery_key, *, cancelled=None):
    identity = _project_id(identity)
    archive = Path(archive).absolute()
    _check(archive, directory=True)
    return _verify(_root(archive), identity, recovery_key, cancelled)


def archive_completed_meeting(base, meeting_name, destination, recovery_key, *,
                              explicit=False, quiescent=False, cancelled=None):
    """Copy existing bytes, without modifying the source or inventing receipts."""
    if explicit is not True or quiescent is not True:
        raise RecoveryError("Explicit historical copy authorization and stopped writers required")
    root = _root(base)
    folder = completed_meeting(root, meeting_name)
    destination = _destination(destination)
    if destination.is_relative_to(root):
        raise RecoveryError("Historical archive destination must be outside the source root")
    identity = uuid.uuid4().hex
    material, _ = _portable_material(recovery_key)
    _cancel(cancelled)
    initial = _snapshot(folder)
    with tempfile.TemporaryDirectory(prefix=".restore-cipher-", dir=destination.parent) as temporary:
        stage = Path(temporary) / "history"
        stage.mkdir()
        entries = []
        for index, (relative, expected) in enumerate(sorted(initial.items())):
            _cancel(cancelled)
            source = folder / relative
            if _identity(_check(source)) != expected:
                raise RecoveryError("Historical source changed before copying")
            slot = _slot(index)
            with source.open("rb") as inp, (stage / slot).open("xb") as out:
                bounded = BoundedSource(inp, expected[0], cancelled)
                receipt = _encrypt_stream(bounded, out, identity, slot,
                    magic=PORTABLE_MAGIC, material=material)
                out.flush()
                os.fsync(out.fileno())
            if receipt["plaintext_bytes"] != expected[0] or _identity(_check(source)) != expected:
                raise RecoveryError("Historical source changed during copying")
            entries.append({"path":relative,"slot":slot,"bytes":expected[0],"sha256":receipt["sha256"]})
        raw = json.dumps({"schema":1,"kind":"legacy-completed-copy","entries":entries},
            sort_keys=True,separators=(",",":"),ensure_ascii=True).encode("ascii")
        _inventory(raw)
        _write(stage / INVENTORY, seal({"history.json":raw}, identity, recovery_key))
        result = _verify(stage, identity, recovery_key, cancelled)
        if _snapshot(folder) != initial:
            raise RecoveryError("Historical meeting changed during archiving")
        _cancel(cancelled)
        if destination.exists() or destination.is_symlink():
            raise FileExistsError("Historical archive destination already exists")
        stage.rename(destination)
    return result
