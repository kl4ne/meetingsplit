"""Read-only local meeting history; never opens untrusted paths from manifests."""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
import stat
from .storage_policy import require_legacy_location

MAX_MANIFEST=16*1024*1024
STATUSES=frozenset(('started','complete','cancelled','failed'))


def _linked(path):
    info=path.lstat()
    return path.is_symlink() or bool(getattr(info,'st_file_attributes',0)&
        getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',0x400))


def _entry(base,folder):
    if (not folder.name.startswith('MeetingSplit-') or folder.parent!=base
            or _linked(folder) or not folder.is_dir() or folder.resolve().parent!=base):
        raise ValueError('Unsafe meeting folder')
    require_legacy_location(folder)
    manifest=folder/'manifest.json'
    if _linked(manifest) or not manifest.is_file() or manifest.stat().st_size>MAX_MANIFEST:
        raise ValueError('Unsafe or oversized manifest')
    data=json.loads(manifest.read_text(encoding='utf-8'))
    if not isinstance(data,dict) or data.get('status') not in STATUSES:
        raise ValueError('Invalid meeting status')
    source=data.get('source_name')
    if not isinstance(source,str) or not source.strip() or len(source)>1024:
        source=folder.name
    # Source name is a display label only, never a filesystem locator.
    duration=data.get('duration_seconds')
    if type(duration) not in (int,float) or not math.isfinite(duration) or not 0<=duration<=86400:
        duration=None
    created=data.get('created','')
    if not isinstance(created,str) or len(created)>80:
        created=''
    return {'folder':folder.name,'source_name':source,'created':created,'status':data['status'],
            'duration_seconds':duration,'transcript_ready':data.get('transcript_ready') is True,
            'mtime_ns':manifest.stat().st_mtime_ns}


def list_meetings(base):
    """Scan direct children only, ignore incomplete/malformed manifest files."""
    from desktop.storage import validate_local_folder
    base=require_legacy_location(validate_local_folder(Path(base)))
    meetings=[]
    skipped=0
    for folder in base.iterdir():
        if not folder.name.startswith('MeetingSplit-'):
            continue
        try:
            meetings.append(_entry(base,folder))
        except (OSError,ValueError,TypeError,UnicodeError):
            skipped+=1
    meetings.sort(key=lambda item:(item['mtime_ns'],item['folder']),reverse=True)
    return {'meetings':meetings,'skipped':skipped}


def completed_meeting(base,name):
    """Revalidate a selection before exposing it as completed results."""
    from desktop.storage import validate_local_folder
    base=validate_local_folder(Path(base))
    if (not isinstance(name,str) or Path(name).name!=name or
            '/' in name or '\\' in name or not name.startswith('MeetingSplit-')):
        raise ValueError('Invalid meeting identifier')
    folder=base/name
    info=_entry(base,folder)
    if info['status']!='complete':
        raise ValueError('Only completed meetings can be opened as results')
    if validate_local_folder(folder)!=folder:
        raise ValueError('Meeting folder changed')
    return folder
