"""Restricted HTTPS transport for the disabled-by-default update prototype.

No production origin, trust root, credentials, background requests or installer
execution. Only a trusted caller can supply the approved origin and keyring.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
import http.client
import re
import ssl
import time
from urllib.parse import urlsplit

from .control import Cancellation
from .update_verifier import MAX_MANIFEST_BYTES,MAX_INSTALLER_BYTES
from .update_state import accept_update,pending_update
from .update_staging import stage_installer

HOST=re.compile(r'(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z](?:[a-z0-9-]{0,61}[a-z0-9])?')
PREFIX=re.compile(r'/(?:[A-Za-z0-9_-]+/)*')
NAME=re.compile(r'MeetingSplit_Setup_v(?:0|[1-9][0-9]{0,5})\.(?:0|[1-9][0-9]{0,5})\.(?:0|[1-9][0-9]{0,5})\.exe')
READ_LIMIT=1024*1024
SOCKET_TIMEOUT=15
METADATA_DEADLINE=60
INSTALLER_DEADLINE=3600

@dataclass(frozen=True)
class UpdateOrigin:
    host:str
    prefix:str

    @classmethod
    def from_trusted_url(cls,url):
        if not isinstance(url,str) or len(url)>512 or not url.isascii() or any(ord(c)<33 for c in url):
            raise ValueError('Invalid trusted update origin')
        parts=urlsplit(url)
        if (parts.scheme!='https' or not HOST.fullmatch(parts.netloc)
                or parts.query or parts.fragment or not PREFIX.fullmatch(parts.path or '/')):
            raise ValueError('Update origin must be an exact HTTPS hostname and directory')
        return cls(parts.netloc,parts.path or '/')

    def request_path(self,name):
        if not HOST.fullmatch(self.host) or not PREFIX.fullmatch(self.prefix):
            raise ValueError('Invalid update origin')
        if name not in ('manifest.json','manifest.sig') and not NAME.fullmatch(name):
            raise ValueError('Unapproved update resource')
        return self.prefix+name


def _connect(origin):
    context=ssl.create_default_context()
    context.minimum_version=ssl.TLSVersion.TLSv1_2
    # http.client connects directly; it neither follows redirects nor reads
    # environment proxy configuration, and no cookies or credentials are sent.
    return http.client.HTTPSConnection(origin.host,443,timeout=SOCKET_TIMEOUT,context=context)


class _BoundedResponse:
    def __init__(self,response,size,task,deadline):
        self.response=response
        self.size=size
        self.task=task
        self.deadline=deadline
        self.total=0

    def read(self,n):
        self.task.check()
        if time.monotonic()>=self.deadline:
            raise TimeoutError('Update transfer exceeded its deadline')
        if type(n) is not int or n<=0:
            raise ValueError('Invalid update read size')
        data=self.response.read1(min(n,READ_LIMIT,self.size-self.total+1))
        self.task.check()
        if time.monotonic()>=self.deadline:
            raise TimeoutError('Update transfer exceeded its deadline')
        if not isinstance(data,bytes):
            raise ValueError('Invalid HTTP body')
        self.total+=len(data)
        if self.total>self.size:
            raise ValueError('Update response exceeded approved size')
        if not data and self.total!=self.size:
            raise ValueError('Truncated update response')
        return data


@contextmanager
def _response(origin,name,*,limit,expected_size,task,deadline_seconds):
    task.check()
    path=origin.request_path(name)
    deadline=time.monotonic()+deadline_seconds
    conn=_connect(origin)
    response=None
    try:
        conn.request('GET',path,headers={'Accept-Encoding':'identity','Connection':'close',
                                      'User-Agent':'MeetingSplit-Update/1'})
        response=conn.getresponse()
        task.check()
        if response.status!=200:
            raise ValueError('Update server returned an unexpected HTTP status')
        lengths=response.headers.get_all('Content-Length') or []
        encodings=response.headers.get_all('Content-Encoding') or []
        if (len(lengths)!=1 or not re.fullmatch(r'[0-9]{1,11}',lengths[0])
                or response.headers.get_all('Transfer-Encoding')
                or any(v.lower()!='identity' for v in encodings)):
            raise ValueError('Invalid update response framing')
        size=int(lengths[0])
        if not 0<size<=limit or (expected_size is not None and size!=expected_size):
            raise ValueError('Update response length differs from approved size')
        yield _BoundedResponse(response,size,task,deadline)
    finally:
        if response is not None:
            response.close()
        conn.close()


def _metadata(origin,name,limit,task):
    with _response(origin,name,limit=limit,expected_size=None,task=task,
                   deadline_seconds=METADATA_DEADLINE) as body:
        result=bytearray()
        while True:
            data=body.read(READ_LIMIT)
            if not data:break
            result.extend(data)
        return bytes(result)


def check_update(root,origin,*,explicit_check,trusted_keys,installed_version,
                 installed_sequence,clock,cancel=None):
    """Explicit metadata check only; no installer bytes are fetched."""
    if explicit_check is not True:
        raise ValueError('Explicit update check consent required')
    if not trusted_keys:
        raise ValueError('No trusted production update key configured')
    task=cancel or Cancellation()
    # Validate existing state before opening any connection. Expired pending
    # releases still retain their floor, and can be superseded by a newer one.
    from .update_state import _root,_read,_identity
    from .job import _job_lock
    directory=_root(root)
    with _job_lock(directory):
        if _read(directory)['installed']!=_identity(installed_version,installed_sequence):
            raise ValueError('Installed release identity differs; recovery required')
    raw=_metadata(origin,'manifest.json',MAX_MANIFEST_BYTES,task)
    signature=_metadata(origin,'manifest.sig',88,task).decode('ascii')
    task.check()
    return accept_update(root,raw,signature,trusted_keys=trusted_keys,installed_version=installed_version,
                         installed_sequence=installed_sequence,now=clock())


def download_update(root,origin,*,explicit_download,trusted_keys,installed_version,
                    installed_sequence,clock,progress=lambda *_:None,cancel=None):
    """Fetch only the current signed installer, then publish verified local bytes.

    Open the HTTPS response lazily under the staging lock. A valid cached
    installer needs no network call. No installer is executed here.
    """
    if explicit_download is not True:
        raise ValueError('Explicit download consent required')
    task=cancel or Cancellation()
    update=pending_update(root,trusted_keys=trusted_keys,installed_version=installed_version,
                          installed_sequence=installed_sequence,now=clock())
    if update is None:
        raise ValueError('No verified pending update')
    class LazyStream:
        context=None
        body=None
        def read(self,n):
            if self.body is None:
                self.context=_response(origin,update.filename,limit=MAX_INSTALLER_BYTES,
                                       expected_size=update.size,task=task,deadline_seconds=INSTALLER_DEADLINE)
                self.body=self.context.__enter__()
            return self.body.read(n)
        def close(self):
            if self.body is not None:
                self.context.__exit__(None,None,None)
    stream=LazyStream()
    try:
        return stage_installer(root,update,stream,explicit_download=True,trusted_keys=trusted_keys,
                               installed_version=installed_version,installed_sequence=installed_sequence,
                               clock=clock,progress=progress,cancel=task)
    finally:
        stream.close()
