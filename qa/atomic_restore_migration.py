"""QA-only staged restore and explicit non-destructive migration.

Trusted private directories, single coordinator. Publication is a same-volume
Windows directory rename; no power-loss or hostile filesystem race guarantee.
"""
from __future__ import annotations
import hashlib
import os
from pathlib import Path
import stat
import tempfile

from qa.encrypted_atomic_publication import Vault, _check
from qa.portable_recovery_envelope import (
    NAME, MAX_OBJECT, MAX_TOTAL, MAX_OBJECTS, seal, unseal, RecoveryError,
)


def _destination(destination):
    dest=Path(destination).absolute()
    _check(dest.parent,directory=True)
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(str(dest))
    return dest


def _publish(objects,destination,project,*,fault=lambda step:None):
    dest=_destination(destination)
    # A unique owned stage; normal failures clean only our own stage. Abrupt
    # process death may leave an orphan ciphertext directory; never scan/delete
    # unknown siblings or silently resume from an unverified stage.
    with tempfile.TemporaryDirectory(prefix=".restore-cipher-",dir=dest.parent) as directory:
        stage=Path(directory)/"vault"
        vault=Vault.create(stage,project)
        fault("initialized")
        vault.publish(objects,fault=fault)
        if vault.recover()!=objects:
            raise RecoveryError("Staged restore verification failed")
        fault("verified")
        _destination(dest)
        # Windows rename refuses an existing destination, including an empty dir.
        stage.rename(dest)
        fault("published")
        restored=Vault(dest,project)
        if restored.recover()!=objects:
            raise RecoveryError("Published restore verification failed")
        return restored


def atomic_restore(backup,destination,project,key,*,fault=lambda step:None):
    # Fully authenticate the backup before creating any stage or destination.
    objects=unseal(backup,project,key)
    return _publish(objects,destination,project,fault=fault)


def _snapshot(source):
    root=Path(source).absolute()
    _check(root,directory=True)
    paths=list(root.iterdir())
    if not 1<=len(paths)<=MAX_OBJECTS:
        raise RecoveryError("Invalid source object count")
    result={}
    total=0
    for path in paths:
        if not NAME.fullmatch(path.name):
            raise RecoveryError("Invalid source name")
        before=_check(path)
        if before.st_size>MAX_OBJECT:
            raise RecoveryError("Source exceeds bound")
        with path.open("rb") as handle:
            data=handle.read(MAX_OBJECT+1)
        after=_check(path)
        if len(data)!=before.st_size or (before.st_size,before.st_mtime_ns,before.st_ino)!=(after.st_size,after.st_mtime_ns,after.st_ino):
            raise RecoveryError("Source changed while reading")
        total+=len(data)
        if total>MAX_TOTAL:
            raise RecoveryError("Source total exceeds bound")
        result[path.name]=data
    return result


def migrate_copy(source,destination,project,key,*,explicit=False,fault=lambda step:None):
    """Copy a bounded flat synthetic fixture; leave every source file intact.

    No production migration, plaintext cleanup, or directory traversal.
    """
    if explicit is not True:
        raise RecoveryError("Explicit migration authorization required")
    src=Path(source).absolute()
    dest=_destination(destination)
    if src==dest or src in dest.parents:
        raise RecoveryError("Destination inside source")
    objects=_snapshot(src)
    backup=seal(objects,project,key)
    if unseal(backup,project,key)!=objects:
        raise RecoveryError("Backup verification failed")
    def checked(step):
        fault(step)
        if step=="verified" and _snapshot(src)!=objects:
            raise RecoveryError("Source changed before publication")
    return _publish(objects,dest,project,fault=checked),backup
