"""Internal bounded generation store, currently disabled for production jobs. Trusted local directory and cooperative lock; no power-loss durability claim."""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import tempfile
import uuid

import msvcrt
from .encrypted_stream import encrypt_stream, decrypt_stream

MAX_OBJECT = 2 * 1024 * 1024
MAX_TOTAL = 8 * 1024 * 1024
MAX_OBJECTS = 32
MAX_POINTER = 64 * 1024
ID = re.compile(r"[0-9a-f]{32}")
DIGEST = re.compile(r"[0-9a-f]{64}")
NAME = re.compile(r"[a-z0-9][a-z0-9_.-]{0,63}")
POINTER = "current.vault"
LOCK = "writer.lock"


class VaultError(ValueError):
    pass


def _check(path, *, directory=False):
    s = path.lstat()
    if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise VaultError("Reparse point rejected")
    if directory:
        if not stat.S_ISDIR(s.st_mode):
            raise VaultError("Expected directory")
    elif not stat.S_ISREG(s.st_mode) or s.st_nlink != 1:
        raise VaultError("Expected single-link regular file")
    return s


def _valid_id(value):
    return isinstance(value, str) and ID.fullmatch(value) is not None


def _bytes_json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


class Vault:
    def __init__(self, root, project_id):
        self.root = Path(root).absolute()
        if not _valid_id(project_id):
            raise VaultError("Opaque project ID required")
        self.project = project_id
        _check(self.root, directory=True)

    @classmethod
    def create(cls, root, project_id):
        if not _valid_id(project_id):
            raise VaultError("Opaque project ID required")
        root = Path(root).absolute()
        _check(root.parent, directory=True)
        root.mkdir(exist_ok=False)
        with (root / LOCK).open("xb") as f:
            f.write(b"0")
            f.flush()
            os.fsync(f.fileno())
        vault = cls(root, project_id)
        with vault._lock():
            vault._stage(POINTER, _bytes_json({"schema": 1, "generation": uuid.uuid4().hex, "objects": []}), replace=True)
        return vault

    @contextlib.contextmanager
    def _lock(self):
        _check(self.root, directory=True)
        path = self.root / LOCK
        _check(path)
        with path.open("r+b") as f:
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            try:
                yield
            finally:
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)

    def _read(self, filename, limit):
        path = self.root / filename
        size = _check(path).st_size
        if size > limit + 128 * 1024:
            raise VaultError("Ciphertext outside QA bounds")
        sink = io.BytesIO()
        with path.open("rb") as f:
            receipt = decrypt_stream(f, sink, self.project, filename, max_total_bytes=limit)
        return sink.getvalue(), receipt

    def _stage(self, filename, data, *, replace=False, fault=lambda step: None):
        dest = self.root / filename
        fd, name = tempfile.mkstemp(prefix=".cipher-", suffix=".partial", dir=self.root)
        temp = Path(name)
        try:
            with os.fdopen(fd, "wb") as f:
                receipt = encrypt_stream(io.BytesIO(data), f, self.project, filename, chunk_size=4096)
                f.flush()
                os.fsync(f.fileno())
            fault("ciphertext_flushed")
            output = io.BytesIO()
            with temp.open("rb") as f:
                verified = decrypt_stream(f, output, self.project, filename, max_total_bytes=len(data))
            if verified != receipt or output.getvalue() != data:
                raise VaultError("Staged verification failed")
            if replace:
                if dest.exists() or dest.is_symlink():
                    _check(dest)
                fault("before_pointer_replace")
                os.replace(temp, dest)
                fault("after_pointer_replace")
            else:
                # Windows rename refuses an existing destination.
                os.rename(temp, dest)
                fault("object_published")
            return receipt
        finally:
            temp.unlink(missing_ok=True)

    def _recover_versioned(self):
        raw, _ = self._read(POINTER, MAX_POINTER)
        pointer = json.loads(raw)
        if not isinstance(pointer, dict) or set(pointer) != {"schema", "generation", "objects"} or type(pointer["schema"]) is not int or pointer["schema"] != 1 or not _valid_id(pointer["generation"]):
            raise VaultError("Invalid pointer")
        entries = pointer["objects"]
        if not isinstance(entries, list) or len(entries) > MAX_OBJECTS:
            raise VaultError("Invalid object list")
        result = {}
        total = 0
        for index, entry in enumerate(entries):
            if not isinstance(entry, dict) or set(entry) != {"name", "sha256", "size"}:
                raise VaultError("Invalid object entry")
            name, digest, size = entry["name"], entry["sha256"], entry["size"]
            if not isinstance(name, str) or not NAME.fullmatch(name) or name in result or not isinstance(digest, str) or not DIGEST.fullmatch(digest) or type(size) is not int or not 0 <= size <= MAX_OBJECT:
                raise VaultError("Invalid object metadata")
            total += size
            if total > MAX_TOTAL:
                raise VaultError("Generation exceeds QA bound")
            filename = f"{pointer['generation']}-{index:03d}.vault"
            data, receipt = self._read(filename, size)
            if len(data) != size or receipt["sha256"] != digest:
                raise VaultError("Object receipt mismatch")
            result[name] = data
        return pointer["generation"], result

    def _recover(self):
        return self._recover_versioned()[1]

    def recover_versioned(self):
        with self._lock():
            return self._recover_versioned()

    def recover(self):
        # Never return partially verified objects, even on late failure.
        with self._lock():
            return self._recover()

    def publish(self, objects, *, fault=lambda step: None, expected_generation=None):
        if not isinstance(objects, dict) or not 1 <= len(objects) <= MAX_OBJECTS:
            raise VaultError("Invalid generation size")
        for name, data in objects.items():
            if not isinstance(name, str) or not NAME.fullmatch(name) or not isinstance(data, bytes) or len(data) > MAX_OBJECT:
                raise VaultError("Invalid object")
        if sum(map(len, objects.values())) > MAX_TOTAL:
            raise VaultError("Generation exceeds QA bound")
        with self._lock():
            previous, _ = self._recover_versioned()  # fail closed
            if expected_generation is not None and expected_generation != previous:
                raise VaultError("Stale encrypted generation; reopen before writing")
            generation = uuid.uuid4().hex
            entries = []
            for index, (name, data) in enumerate(sorted(objects.items())):
                filename = f"{generation}-{index:03d}.vault"
                receipt = self._stage(filename, data, fault=fault)
                entries.append({"name": name, "size": len(data), "sha256": receipt["sha256"]})
            pointer = _bytes_json({"schema": 1, "generation": generation, "objects": entries})
            self._stage(POINTER, pointer, replace=True, fault=fault)
            if self._recover() != objects:
                raise VaultError("Published generation mismatch")
            return generation
