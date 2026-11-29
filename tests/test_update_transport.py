"""Hostile HTTP response tests: no external network or real installer."""
from email.message import Message
import io
import ssl
from pathlib import Path
import pytest
from engine import update_transport as transport,update_state as state
from engine.control import Cancellation,JobCancelled
from test_update_state import setup,NOW,PAYLOAD


class Response:
    def __init__(self,body,status=200,headers=None):
        self.stream=io.BytesIO(body)
        self.status=status
        self.headers=Message()
        for key,value in (headers if headers is not None else [('Content-Length',str(len(body)))]):
            self.headers.add_header(key,value)
        self.closed=False
    def read1(self,n):return self.stream.read(n)
    def close(self):self.closed=True


def fake_transport(monkeypatch,responses):
    requests=[]
    closed=[]
    class Connection:
        def request(self,method,path,headers):
            requests.append((method,path,headers))
        def getresponse(self):
            return responses.pop(0)
        def close(self):closed.append(True)
    monkeypatch.setattr(transport,'_connect',lambda origin:Connection())
    return requests,closed


@pytest.fixture
def origin():
    return transport.UpdateOrigin.from_trusted_url('https://updates.example.invalid/stable/')


def options(opts):
    return dict(trusted_keys=opts['trusted_keys'],installed_version=opts['installed_version'],
        installed_sequence=opts['installed_sequence'],clock=lambda:opts['now'])


@pytest.mark.parametrize('url',['http://example.invalid/','https://user@example.invalid/',
    'https://example.invalid:444/','https://example.invalid/../','https://example.invalid/%2e%2e/',
    'https://example.invalid/?x=1','https://example.invalid/#x','https://127.0.0.1/',
    'https://example.invalid/with space/','https://example.invalid/no-trailing-slash'])
def test_origin_restrictions(url):
    with pytest.raises(ValueError):
        transport.UpdateOrigin.from_trusted_url(url)


def test_explicit_check_then_download_and_cache(setup,origin,monkeypatch):
    root,opts,envelope=setup
    raw,sig=envelope()
    responses=[Response(raw),Response(sig.encode()),Response(PAYLOAD)]
    requests,closed=fake_transport(monkeypatch,responses)
    with pytest.raises(ValueError,match='consent'):
        transport.check_update(root,origin,explicit_check=False,**options(opts))
    assert not requests
    update=transport.check_update(root,origin,explicit_check=True,**options(opts))
    assert [r[1] for r in requests]==['/stable/manifest.json','/stable/manifest.sig']
    with pytest.raises(ValueError,match='consent'):
        transport.download_update(root,origin,explicit_download=False,**options(opts))
    path=transport.download_update(root,origin,explicit_download=True,**options(opts))
    assert path.read_bytes()==PAYLOAD
    assert requests[-1][1]=='/stable/'+update.filename
    assert transport.download_update(root,origin,explicit_download=True,**options(opts))==path
    assert len(requests)==3 and len(closed)==3 and not responses
    assert all(m=='GET' and h['Accept-Encoding']=='identity' and 'Authorization' not in h and 'Cookie' not in h for m,p,h in requests)


@pytest.mark.parametrize('status,headers,body',[
    (302,[('Location','https://evil.invalid/'),('Content-Length','1')],b'x'),
    (206,[('Content-Length',str(len(PAYLOAD)))],PAYLOAD),
    (200,[('Content-Length',str(len(PAYLOAD))),('Content-Length',str(len(PAYLOAD)))],PAYLOAD),
    (200,[('Transfer-Encoding','chunked'),('Content-Length',str(len(PAYLOAD)))],PAYLOAD),
    (200,[('Content-Encoding','gzip'),('Content-Length',str(len(PAYLOAD)))],PAYLOAD),
    (200,[('Content-Length','99999999999')],PAYLOAD),
    (200,[('Content-Length',str(len(PAYLOAD)))],PAYLOAD[:-1]),
    (200,[('Content-Length',str(len(PAYLOAD)))],PAYLOAD+b'x'),
    (200,[('Content-Length',str(len(PAYLOAD)))],b'x'*len(PAYLOAD))])
def test_hostile_response_is_never_published(setup,origin,monkeypatch,status,headers,body):
    root,opts,envelope=setup
    state.accept_update(root,*envelope(),**opts)
    response=Response(body,status,headers)
    requests,closed=fake_transport(monkeypatch,[response])
    with pytest.raises(ValueError):
        transport.download_update(root,origin,explicit_download=True,**options(opts))
    assert len(requests)==1 and len(closed)==1 and response.closed
    assert not list(root.glob('download-*')) and not list(root.glob('.update-*'))


def test_no_pending_or_key_no_network(setup,origin,monkeypatch):
    root,opts,_=setup
    requests,_=fake_transport(monkeypatch,[])
    with pytest.raises(ValueError,match='pending'):
        transport.download_update(root,origin,explicit_download=True,**options(opts))
    with pytest.raises(ValueError,match='key'):
        transport.check_update(root,origin,explicit_check=True,**dict(options(opts),trusted_keys={}))
    assert not requests


def test_cancelled_download_closes_response(setup,origin,monkeypatch):
    root,opts,envelope=setup
    state.accept_update(root,*envelope(),**opts)
    response=Response(PAYLOAD)
    requests,closed=fake_transport(monkeypatch,[response])
    task=Cancellation()
    with pytest.raises(JobCancelled):
        transport.download_update(root,origin,explicit_download=True,**options(opts),
            cancel=task,progress=lambda *_:task.cancel())
    assert response.closed and closed and not list(root.glob('download-*'))


def test_tls_context_requires_hostname_and_certificates(origin,monkeypatch):
    captures=[]
    monkeypatch.setattr(transport.http.client,'HTTPSConnection',lambda *a,**k:captures.append((a,k)))
    transport._connect(origin)
    args,kwargs=captures[0]
    ctx=kwargs['context']
    assert args==(origin.host,443) and ctx.check_hostname
    assert ctx.verify_mode==ssl.CERT_REQUIRED
    assert ctx.minimum_version>=ssl.TLSVersion.TLSv1_2
