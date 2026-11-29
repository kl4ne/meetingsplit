"""Persist signed pending updates and installation floor under an OS-backed lock.

This prototype assumes an owner-controlled local state directory and trusted
installed-release identity. It is crash-aware, not a defense against an attacker
who can replace the entire state directory or the installed application.
"""
from __future__ import annotations
import base64
from datetime import datetime,timezone
import json
import os
import tempfile
from pathlib import Path
import stat

from .update_verifier import verify_manifest,_version,_unique,MAX_MANIFEST_BYTES

STATE='update-state.json'
MAX_STATE=131072


def _unsafe(path):
    info=path.lstat()
    return path.is_symlink() or bool(getattr(info,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',0x400))


def _root(root):
    from desktop.storage import validate_local_folder
    path=Path(root)
    if _unsafe(path) or not path.is_dir():
        raise ValueError('Unsafe update state directory')
    for parent in path.absolute().parents:
        if _unsafe(parent):
            raise ValueError('Reparse point in update state path')
    root=validate_local_folder(path)
    lock=root/'.job.lock'
    if (lock.exists() or lock.is_symlink()) and (_unsafe(lock) or not lock.is_file() or lock.stat().st_nlink!=1):
        raise ValueError('Unsafe update lock')
    return root


def _identity(version,sequence):
    _version(version)
    if type(sequence) is not int or not 0<=sequence<=2**63-1:
        raise ValueError('Invalid installed release sequence')
    return {'version':version,'sequence':sequence}


def _read(root):
    path=root/STATE
    if not path.exists() and not path.is_symlink():
        raise ValueError('Update state missing; trusted recovery required')
    if _unsafe(path) or not path.is_file() or path.stat().st_size>MAX_STATE:
        raise ValueError('Unsafe update state')
    if path.stat().st_nlink!=1:
        raise ValueError('Unsafe linked update state')
    from .update_dpapi import unseal
    state=json.loads(unseal(path.read_bytes()).decode('utf-8'),object_pairs_hook=_unique)
    if not isinstance(state,dict) or set(state)!={'schema','installed','pending'} or type(state['schema']) is not int or state['schema']!=1:
        raise ValueError('Invalid update state')
    installed=state['installed']
    if not isinstance(installed,dict) or set(installed)!={'version','sequence'}:
        raise ValueError('Invalid installed update identity')
    _identity(installed['version'],installed['sequence'])
    pending=state['pending']
    if pending is not None:
        if not isinstance(pending,dict) or set(pending)!={'manifest','signature'}:
            raise ValueError('Invalid pending update')
        if not isinstance(pending['manifest'],str) or len(pending['manifest'])>MAX_MANIFEST_BYTES*2 or not isinstance(pending['signature'],str):
            raise ValueError('Invalid pending update encoding')
    return state


def _write(root,state):
    from .update_dpapi import seal
    path=root/STATE
    if (path.exists() or path.is_symlink()) and (_unsafe(path) or not path.is_file() or path.stat().st_nlink!=1):
        raise ValueError('Unsafe update state destination')
    data=seal(json.dumps(state,ensure_ascii=True,separators=(',',':')).encode('utf-8'))
    if len(data)>MAX_STATE:
        raise ValueError('Protected update state exceeds size limit')
    fd,name=tempfile.mkstemp(prefix='.state-',suffix='.partial',dir=root)
    temp=Path(name)
    try:
        with os.fdopen(fd,'wb') as stream:
            stream.write(data);stream.flush();os.fsync(stream.fileno())
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def initialize_state(root,*,installed_version,installed_sequence,explicit_provisioning):
    """Only a trusted initial provisioning action may create missing state."""
    from .job import _job_lock
    if explicit_provisioning is not True:
        raise ValueError('Explicit trusted state provisioning required')
    root=_root(root)
    identity=_identity(installed_version,installed_sequence)
    with _job_lock(root):
        if (root/STATE).exists() or (root/STATE).is_symlink():
            raise ValueError('Update state already exists; no reset')
        _write(root,{'schema':1,'installed':identity,'pending':None})


def _verify_pending(state,keys,now):
    pending=state['pending']
    if pending is None:return None
    try:
        raw=base64.b64decode(pending['manifest'],validate=True)
    except ValueError as exc:
        raise ValueError('Invalid pending update encoding') from exc
    installed=state['installed']
    # Check signature even if expired. An expired accepted release still sets a
    # floor; verification at its signed issue time is only for historical state.
    from .update_verifier import _timestamp
    manifest=json.loads(raw.decode('utf-8'),object_pairs_hook=_unique)
    if not isinstance(manifest,dict):
        raise ValueError('Invalid pending manifest')
    return verify_manifest(raw,pending['signature'],trusted_keys=keys,
        current_version=installed['version'],highest_sequence=installed['sequence'],
        now=_timestamp(manifest.get('issued_at')))


def _check_trusted_floor(state,previous,trusted_floor):
    """Reject a restored snapshot below an independently trusted checkpoint.

    The floor must come from outside the replaceable DPAPI state. This
    prototype does not provision or persist the external monotonic anchor.
    Missing floor is permitted only for the existing disabled legacy QA path.
    """
    if trusted_floor is None:
        return
    if not isinstance(trusted_floor,dict) or set(trusted_floor)!={'version','sequence'}:
        raise ValueError('Invalid independent rollback floor')
    floor=_identity(trusted_floor['version'],trusted_floor['sequence'])
    high=state['installed'] if previous is None else _identity(previous.version,previous.sequence)
    # The two ordered dimensions must agree; equal sequence or version
    # identifies exactly one release, never a different version/sequence.
    sv=high['sequence']-floor['sequence']
    hv,fv=_version(high['version']),_version(floor['version'])
    if sv<0 or hv<fv or (sv==0)!=(hv==fv):
        raise ValueError('Protected update state rollback against independent floor')


def accept_update(root,raw,signature,*,trusted_keys,installed_version,installed_sequence,now,trusted_floor=None):
    """Reserve a signed release; exact same pending envelope may be retried.

    A newer sequence cannot name an older/equal version than pending. A
    cancelled download does not reset the reservation or the rollback floor.
    """
    from .job import _job_lock
    root=_root(root)
    identity=_identity(installed_version,installed_sequence)
    with _job_lock(root):
        state=_read(root)
        if state['installed']!=identity:
            raise ValueError('Installed release identity differs; recovery required')
        previous=_verify_pending(state,trusted_keys,now)
        _check_trusted_floor(state,previous,trusted_floor)
        update=verify_manifest(raw,signature,trusted_keys=trusted_keys,current_version=installed_version,
            highest_sequence=installed_sequence,now=now)
        if previous is not None:
            if update.sequence==previous.sequence:
                old=state['pending']
                old_manifest=json.loads(base64.b64decode(old['manifest']).decode('utf-8'),object_pairs_hook=_unique)
                new_manifest=json.loads(raw.decode('utf-8'),object_pairs_hook=_unique)
                if old_manifest!=new_manifest or old['signature']!=signature:
                    raise ValueError('Conflicting release at reserved sequence')
                return update
            if update.sequence<previous.sequence or _version(update.version)<=_version(previous.version):
                raise ValueError('Pending update rollback')
        state['pending']={'manifest':base64.b64encode(raw).decode('ascii'),'signature':signature}
        _write(root,state)
        return update


def pending_update(root,*,trusted_keys,installed_version,installed_sequence,now,trusted_floor=None):
    """Return current reservation only if still signed, newer and unexpired."""
    from .job import _job_lock
    root=_root(root)
    with _job_lock(root):
        state=_read(root)
        if state['installed']!=_identity(installed_version,installed_sequence):
            raise ValueError('Installed release identity differs; recovery required')
        if trusted_floor is not None:
            _check_trusted_floor(state,_verify_pending(state,trusted_keys,now),trusted_floor)
        if state['pending'] is None:return None
        pending=state['pending']
        return verify_manifest(base64.b64decode(pending['manifest'],validate=True),pending['signature'],
            trusted_keys=trusted_keys,current_version=installed_version,highest_sequence=installed_sequence,now=now)


def confirm_installed(root,*,trusted_keys,actual_version,actual_sequence,installation_verified,trusted_floor=None):
    """Commit after separate trusted installation verification, never launch."""
    from .job import _job_lock
    if installation_verified is not True:
        raise ValueError('Independent installation verification required')
    root=_root(root)
    identity=_identity(actual_version,actual_sequence)
    with _job_lock(root):
        state=_read(root)
        previous=_verify_pending(state,trusted_keys,None)
        _check_trusted_floor(state,previous,trusted_floor)
        if state['installed']==identity and state['pending'] is None:
            return
        if previous is None or identity!=_identity(previous.version,previous.sequence):
            raise ValueError('Installed release does not match pending reservation')
        _write(root,{'schema':1,'installed':identity,'pending':None})
