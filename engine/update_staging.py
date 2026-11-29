"""Offline bounded installer staging; deliberately no network transport or launch."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import tempfile
from .control import Cancellation
from .update_state import _root,_unsafe,_read,_identity
from .update_verifier import verify_installer,verify_manifest
import base64


def stage_installer(root,update,stream,*,explicit_download,trusted_keys,installed_version,
                    installed_sequence,clock,progress=lambda *_:None,cancel=None):
    """Read an explicitly authorized binary stream into a private local directory.

    Recheck the stored signed reservation and expiry under the same lock
    before publication. No URL, network client, installer execution, or trust enrollment
    is provided here. Existing verified downloads may be reused; mismatches
    are never overwritten automatically.
    """
    from .job import _job_lock
    if explicit_download is not True:
        raise ValueError('Explicit download consent required')
    task=cancel or Cancellation()
    root=_root(root)
    # A deterministic directory for a signed digest; never use remote paths.
    import re
    if not re.fullmatch(r'[0-9a-f]{64}',update.sha256):
        raise ValueError('Invalid update digest')
    if not re.fullmatch(r'MeetingSplit_Setup_v\d+\.\d+\.\d+\.exe',update.filename):
        raise ValueError('Invalid installer filename')
    if type(update.size) is not int or not 0<update.size<=8*1024**3:
        raise ValueError('Invalid installer size')
    def recheck():
        state=_read(root)
        if state['installed']!=_identity(installed_version,installed_sequence) or state['pending'] is None:
            raise ValueError('No matching pending update')
        pending=state['pending']
        verified=verify_manifest(base64.b64decode(pending['manifest'],validate=True),pending['signature'],
            trusted_keys=trusted_keys,current_version=installed_version,highest_sequence=installed_sequence,now=clock())
        if verified!=update:
            raise ValueError('Update reservation changed')
    with _job_lock(root):
        task.check()
        recheck()
        target=root/('download-'+update.sha256)
        if target.exists() or target.is_symlink():
            if _unsafe(target) or not target.is_dir() or target.resolve().parent!=root:
                raise ValueError('Unsafe installer cache directory')
            path=target/update.filename
            verify_installer(path,update,cancel=task)
            recheck()
            return path
        # The staged directory is removed on any ordinary failure/cancellation.
        with tempfile.TemporaryDirectory(prefix='.update-',dir=root) as temp:
            ready=Path(temp)/'ready'
            ready.mkdir()
            path=ready/update.filename
            digest=hashlib.sha256()
            total=0
            with path.open('xb') as out:
                while True:
                    task.check()
                    chunk=stream.read(min(1024*1024,update.size-total+1))
                    if not isinstance(chunk,bytes):
                        raise ValueError('Invalid installer stream')
                    if not chunk:
                        break
                    total+=len(chunk)
                    if total>update.size:
                        raise ValueError('Installer exceeded signed size')
                    digest.update(chunk)
                    out.write(chunk)
                    progress('Verificando descarga',int(total*100/update.size))
                if total!=update.size or digest.hexdigest()!=update.sha256:
                    raise ValueError('Downloaded installer integrity mismatch')
                out.flush()
                os.fsync(out.fileno())
            verify_installer(path,update,cancel=task)
            recheck()
            task.check()
            if target.exists() or target.is_symlink():
                raise ValueError('Installer cache changed during staging')
            ready.rename(target)
        return target/update.filename
