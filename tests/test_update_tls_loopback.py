"""Real loopback TLS handshakes; synthetic release, ephemeral certificates only.

The production connector still uses certificate and hostname validation.
Tests redirect the socket to a local server and provide a disposable CA.
No production trust material or external traffic.
"""
from datetime import datetime,timezone,timedelta
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import socket
import ssl
import threading
import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID,ExtendedKeyUsageOID
from engine import update_transport as transport,update_state as state
from test_update_state import setup,PAYLOAD
from test_update_transport import options

HOST='updates.example.invalid'


def certificate_files(tmp_path,hostname):
    now=datetime.now(timezone.utc)
    ca_key=ec.generate_private_key(ec.SECP256R1())
    ca_name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'Ephemeral MeetingSplit QA CA')])
    ca=(x509.CertificateBuilder().subject_name(ca_name).issuer_name(ca_name)
        .public_key(ca_key.public_key()).serial_number(x509.random_serial_number())
        .not_valid_before(now-timedelta(days=1)).not_valid_after(now+timedelta(days=1))
        .add_extension(x509.BasicConstraints(ca=True,path_length=0),critical=True)
        .sign(ca_key,hashes.SHA256()))
    key=ec.generate_private_key(ec.SECP256R1())
    leaf=(x509.CertificateBuilder().subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,hostname)]))
        .issuer_name(ca_name).public_key(key.public_key()).serial_number(x509.random_serial_number())
        .not_valid_before(now-timedelta(hours=1)).not_valid_after(now+timedelta(hours=1))
        .add_extension(x509.BasicConstraints(ca=False,path_length=None),critical=True)
        .add_extension(x509.SubjectAlternativeName([x509.DNSName(hostname)]),critical=False)
        .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]),critical=False)
        .sign(ca_key,hashes.SHA256()))
    ca_path=tmp_path/'qa-ca.pem';cert=tmp_path/'qa-cert.pem';private=tmp_path/'qa-key.pem'
    ca_path.write_bytes(ca.public_bytes(serialization.Encoding.PEM))
    cert.write_bytes(leaf.public_bytes(serialization.Encoding.PEM))
    private.write_bytes(key.private_bytes(serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
    return ca_path,cert,private


@pytest.fixture
def tls_server(tmp_path,monkeypatch):
    servers=[]
    def start(routes,*,hostname=HOST,trust_ca=True):
        ca,cert,key=certificate_files(tmp_path,hostname)
        requests=[]
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_GET(self):
                requests.append(self.path)
                status,body,extra=routes.get(self.path,(404,b'not found',{}))
                self.send_response(status)
                for k,v in extra.items():self.send_header(k,v)
                self.send_header('Content-Length',str(len(body)))
                self.end_headers()
                self.wfile.write(body)
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        server.daemon_threads=True
        context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.minimum_version=ssl.TLSVersion.TLSv1_2
        context.load_cert_chain(str(cert),str(key))
        server.socket=context.wrap_socket(server.socket,server_side=True)
        worker=threading.Thread(target=server.serve_forever,daemon=True)
        worker.start()
        servers.append((server,worker))
        original=socket.create_connection
        def local_only(address,*args,**kwargs):
            assert address==(HOST,443),'Unexpected network destination'
            return original(('127.0.0.1',server.server_port),*args,**kwargs)
        monkeypatch.setattr(socket,'create_connection',local_only)
        def test_context():
            ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            if trust_ca:ctx.load_verify_locations(cafile=str(ca))
            assert ctx.check_hostname and ctx.verify_mode==ssl.CERT_REQUIRED
            return ctx
        monkeypatch.setattr(transport.ssl,'create_default_context',test_context)
        return requests
    yield start
    for server,worker in servers:
        server.shutdown()
        server.server_close()
        worker.join(timeout=5)


def origin():
    return transport.UpdateOrigin.from_trusted_url('https://'+HOST+'/stable/')


def test_real_tls_signed_manifest_and_payload(setup,tls_server):
    root,opts,envelope=setup
    raw,signature=envelope()
    requests=tls_server({'/stable/manifest.json':(200,raw,{}),
        '/stable/manifest.sig':(200,signature.encode(),{}),
        '/stable/MeetingSplit_Setup_v1.0.2.exe':(200,PAYLOAD,{})})
    update=transport.check_update(root,origin(),explicit_check=True,**options(opts))
    assert update.version=='1.0.2'
    path=transport.download_update(root,origin(),explicit_download=True,**options(opts))
    assert path.read_bytes()==PAYLOAD
    assert requests==['/stable/manifest.json','/stable/manifest.sig','/stable/'+update.filename]


@pytest.mark.parametrize('hostname,trust_ca',[('wrong.example.invalid',True),(HOST,False)])
def test_real_tls_rejects_wrong_hostname_or_untrusted_ca(setup,tls_server,hostname,trust_ca):
    root,opts,envelope=setup
    raw,_=envelope()
    requests=tls_server({'/stable/manifest.json':(200,raw,{})},hostname=hostname,trust_ca=trust_ca)
    with pytest.raises(ssl.SSLCertVerificationError):
        transport.check_update(root,origin(),explicit_check=True,**options(opts))
    assert not requests
    assert state.pending_update(root,**opts) is None


def test_real_tls_redirect_is_not_followed(setup,tls_server):
    root,opts,_=setup
    requests=tls_server({'/stable/manifest.json':(302,b'x',{'Location':'https://elsewhere.invalid/manifest.json'})})
    with pytest.raises(ValueError,match='HTTP status'):
        transport.check_update(root,origin(),explicit_check=True,**options(opts))
    assert requests==['/stable/manifest.json']
    assert state.pending_update(root,**opts) is None
