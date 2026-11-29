"""Real ephemeral Ed25519 keys; no production trust root or update server."""
import base64
from datetime import datetime,timezone,timedelta
import hashlib
import json
import pytest
pytest.importorskip('cryptography')
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from engine import update_verifier as u
from engine.control import Cancellation,JobCancelled

NOW=datetime(2026,11,29,12,tzinfo=timezone.utc)
PAYLOAD=b'synthetic installer fixture only'

@pytest.fixture
def signed():
    key=Ed25519PrivateKey.generate()
    public=key.public_key().public_bytes_raw()
    manifest={'schema':1,'product':'MeetingSplit','platform':'windows-x64',
        'channel':'stable','version':'1.0.2','sequence':2,
        'issued_at':'2026-11-28T12:00:00Z','expires_at':'2026-12-05T12:00:00Z',
        'filename':'MeetingSplit_Setup_v1.0.2.exe','bytes':len(PAYLOAD),
        'sha256':hashlib.sha256(PAYLOAD).hexdigest(),'key_id':'test-key'}
    def sign(data):
        return base64.b64encode(key.sign(u.signing_bytes(data))).decode('ascii')
    def verify(data=None,signature=None,**kwargs):
        data=manifest if data is None else data
        opts=dict(trusted_keys={'test-key':public},current_version='1.0.1',highest_sequence=1,now=NOW)
        opts.update(kwargs)
        return u.verify_manifest(json.dumps(data).encode('utf-8'),sign(data) if signature is None else signature,**opts)
    return manifest,sign,verify

def test_valid_signature_and_local_payload(signed,tmp_path):
    manifest,_,verify=signed
    update=verify()
    assert update.version=='1.0.2' and update.sequence==2
    path=tmp_path/update.filename
    path.write_bytes(PAYLOAD)
    assert u.verify_installer(path,update)
    assert path.read_bytes()==PAYLOAD

def test_valid_signature_cannot_authorize_changed_manifest(signed):
    manifest,sign,verify=signed
    signature=sign(manifest)
    altered=dict(manifest,sha256='0'*64)
    with pytest.raises(ValueError,match='signature verification'):
        verify(altered,signature=signature)

@pytest.mark.parametrize('field,value',[('version','1.0.0'),('version','1.0.1'),
    ('version','01.0.2'),('sequence',1),('sequence',True),('product','Other'),
    ('platform','windows-arm64'),('channel','preview'),('filename','../setup.exe'),
    ('bytes',True),('bytes',0),('bytes',u.MAX_INSTALLER_BYTES+1),('sha256','a'*63),
    ('expires_at','2026-11-29T12:00:00Z'),('issued_at','2026-11-30T12:00:00Z'),
    ('expires_at','2027-01-30T12:00:00Z'),('key_id','other')])
def test_signed_invalid_metadata_still_rejected(signed,field,value):
    manifest,_,verify=signed
    with pytest.raises(ValueError):
        verify(dict(manifest,**{field:value}))

def test_no_trust_key_or_replay(signed):
    _,_,verify=signed
    for options in ({'trusted_keys':{}},{'highest_sequence':2},{'current_version':'1.1.0'},
                    {'now':datetime(2026,11,29,12)}):
        with pytest.raises(ValueError):
            verify(**options)

def test_duplicate_and_extra_fields_rejected(signed):
    manifest,sign,verify=signed
    with pytest.raises(ValueError):
        verify(dict(manifest,url='https://example.invalid/setup.exe'))
    raw=json.dumps(manifest).replace('"schema": 1','"schema": 1,"schema": 1')
    with pytest.raises(ValueError,match='manifest JSON'):
        u.verify_manifest(raw.encode(),sign(manifest),trusted_keys={},
            current_version='1.0.1',highest_sequence=0,now=NOW)

def test_installer_tampering_and_cancellation(signed,tmp_path):
    _,_,verify=signed
    update=verify()
    path=tmp_path/update.filename
    path.write_bytes(PAYLOAD[:-1]+b'x')
    with pytest.raises(ValueError,match='digest mismatch'):
        u.verify_installer(path,update)
    path.write_bytes(PAYLOAD+b'x')
    with pytest.raises(ValueError,match='size mismatch'):
        u.verify_installer(path,update)
    path.write_bytes(PAYLOAD)
    task=Cancellation();task.cancel()
    with pytest.raises(JobCancelled):
        u.verify_installer(path,update,cancel=task)
    assert path.read_bytes()==PAYLOAD

def test_numeric_version_order(signed):
    manifest,_,verify=signed
    assert verify(dict(manifest,version='1.0.10',filename='MeetingSplit_Setup_v1.0.10.exe'),
                  current_version='1.0.9').version=='1.0.10'


def test_v2_manifest_binds_receipt_and_signature_domain(signed):
    manifest, sign, verify = signed
    bound = dict(manifest, schema=2, installed_receipt_sha256='a'*64)
    assert verify(bound).installed_receipt_sha256 == 'a'*64
    assert verify().installed_receipt_sha256 is None
    signature = sign(bound)
    with pytest.raises(ValueError, match='signature verification'):
        verify(dict(bound, installed_receipt_sha256='b'*64), signature=signature)
    with pytest.raises(ValueError, match='signature verification'):
        verify(manifest, signature=signature)


@pytest.mark.parametrize('digest', [None, '', 'a'*63, 'A'*64, 1])
def test_invalid_v2_receipt_digest_rejected(signed, digest):
    manifest, _, verify = signed
    with pytest.raises(ValueError):
        verify(dict(manifest, schema=2, installed_receipt_sha256=digest))


def test_v2_requires_receipt_and_v1_forbids_it(signed):
    manifest, _, verify = signed
    with pytest.raises(ValueError):
        verify(dict(manifest, schema=2))
    with pytest.raises(ValueError):
        verify(dict(manifest, installed_receipt_sha256='a'*64))
