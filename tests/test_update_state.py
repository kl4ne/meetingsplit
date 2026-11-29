"""Offline persistent state and staging: synthetic bytes, no real installer."""
import base64
from datetime import datetime,timezone,timedelta
import hashlib
import io
import json
from pathlib import Path
import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from engine import update_state as state,update_staging as staging,update_verifier as verifier
from engine.control import Cancellation,JobCancelled
import desktop.storage as storage

NOW=datetime(2026,11,29,12,tzinfo=timezone.utc)
PAYLOAD=b'not an executable; synthetic bytes'


@pytest.fixture
def setup(tmp_path,monkeypatch):
    monkeypatch.setattr(storage,'validate_local_folder',lambda p:Path(p).resolve(strict=True))
    key=Ed25519PrivateKey.generate()
    keys={'qa':key.public_key().public_bytes_raw()}
    opts=dict(trusted_keys=keys,installed_version='1.0.1',installed_sequence=1,now=NOW)
    def envelope(version='1.0.2',sequence=2,**extra):
        data={'schema':1,'product':'MeetingSplit','platform':'windows-x64','channel':'stable',
            'version':version,'sequence':sequence,'issued_at':'2026-11-28T12:00:00Z',
            'expires_at':'2026-12-05T12:00:00Z','filename':f'MeetingSplit_Setup_v{version}.exe',
            'bytes':len(PAYLOAD),'sha256':hashlib.sha256(PAYLOAD).hexdigest(),'key_id':'qa'}
        data.update(extra)
        return json.dumps(data).encode(),base64.b64encode(key.sign(verifier.signing_bytes(data))).decode()
    if __import__('os').name!='nt':
        from engine import update_dpapi
        monkeypatch.setattr(update_dpapi,'seal',lambda data:b'QA-only:'+data)
        monkeypatch.setattr(update_dpapi,'unseal',lambda data:data[8:] if data.startswith(b'QA-only:') else (_ for _ in ()).throw(ValueError('Invalid QA envelope')))
    state.initialize_state(tmp_path,installed_version='1.0.1',installed_sequence=1,explicit_provisioning=True)
    return tmp_path,opts,envelope


def test_restart_retry_and_rollback(setup):
    root,opts,envelope=setup
    raw,sig=envelope()
    update=state.accept_update(root,raw,sig,**opts)
    assert state.pending_update(root,**opts)==update
    assert state.accept_update(root,raw,sig,**opts)==update
    with pytest.raises(ValueError,match='Conflicting'):
        state.accept_update(root,*envelope('1.0.3',2),**opts)
    state.accept_update(root,*envelope('1.0.4',4),**opts)
    with pytest.raises(ValueError,match='rollback'):
        state.accept_update(root,*envelope('1.0.3',3),**opts)
    with pytest.raises(ValueError,match='rollback'):
        state.accept_update(root,*envelope('1.0.3',5),**opts)


def test_expired_pending_still_blocks_older_release(setup):
    root,opts,envelope=setup
    state.accept_update(root,*envelope('1.0.4',4),**opts)
    later=dict(opts,now=datetime(2026,12,6,12,tzinfo=timezone.utc))
    with pytest.raises(ValueError,match='expired'):
        state.pending_update(root,**later)
    with pytest.raises(ValueError,match='rollback'):
        state.accept_update(root,*envelope('1.0.3',3,issued_at='2026-12-05T12:00:00Z',
                          expires_at='2026-12-12T12:00:00Z'),**later)


def test_commit_only_verified_installed_identity(setup):
    root,opts,envelope=setup
    state.accept_update(root,*envelope(),**opts)
    confirm=dict(trusted_keys=opts['trusted_keys'],actual_version='1.0.2',actual_sequence=2)
    with pytest.raises(ValueError,match='Independent'):
        state.confirm_installed(root,installation_verified=False,**confirm)
    with pytest.raises(ValueError,match='does not match'):
        state.confirm_installed(root,installation_verified=True,**dict(confirm,actual_version='1.0.3'))
    state.confirm_installed(root,installation_verified=True,**confirm)
    state.confirm_installed(root,installation_verified=True,**confirm)
    with pytest.raises(ValueError,match='identity differs'):
        state.pending_update(root,**opts)
    assert state.pending_update(root,**dict(opts,installed_version='1.0.2',installed_sequence=2)) is None


def test_missing_corrupt_and_no_implicit_reset(setup):
    root,opts,envelope=setup
    with pytest.raises(ValueError,match='already exists'):
        state.initialize_state(root,installed_version='1.0.1',installed_sequence=1,explicit_provisioning=True)
    (root/state.STATE).write_text('{broken',encoding='utf-8')
    with pytest.raises(ValueError):
        state.accept_update(root,*envelope(),**opts)
    (root/state.STATE).unlink()
    with pytest.raises(ValueError,match='missing'):
        state.accept_update(root,*envelope(),**opts)
    with pytest.raises(ValueError,match='provisioning'):
        state.initialize_state(root,installed_version='1.0.1',installed_sequence=1,explicit_provisioning=False)


def test_tampered_pending_signature_rejected(setup):
    root,opts,envelope=setup
    state.accept_update(root,*envelope(),**opts)
    path=root/state.STATE
    from engine.update_dpapi import seal,unseal
    saved=json.loads(unseal(path.read_bytes()).decode('utf-8'))
    saved['pending']['signature']=base64.b64encode(b'\0'*64).decode()
    path.write_bytes(seal(json.dumps(saved).encode('utf-8')))
    with pytest.raises(ValueError,match='signature'):
        state.accept_update(root,*envelope('1.0.3',3),**opts)


def stage(root,update,stream,opts,**kw):
    settings={k:v for k,v in opts.items() if k!='now'}
    settings['clock']=lambda:opts['now']
    settings.update(kw)
    return staging.stage_installer(root,update,stream,**settings)


def test_staging_exact_bytes_and_reuse(setup):
    root,opts,envelope=setup
    update=state.accept_update(root,*envelope(),**opts)
    path=stage(root,update,io.BytesIO(PAYLOAD),opts,explicit_download=True)
    assert path.read_bytes()==PAYLOAD
    assert stage(root,update,io.BytesIO(b''),opts,explicit_download=True)==path
    path.write_bytes(b'x'*len(PAYLOAD))
    with pytest.raises(ValueError,match='digest'):
        stage(root,update,io.BytesIO(PAYLOAD),opts,explicit_download=True)
    assert path.read_bytes()==b'x'*len(PAYLOAD)


@pytest.mark.parametrize('payload',[b'',PAYLOAD[:-1],PAYLOAD+b'x',b'x'*len(PAYLOAD)])
def test_bad_download_not_published(setup,payload):
    root,opts,envelope=setup
    update=state.accept_update(root,*envelope(),**opts)
    with pytest.raises(ValueError):
        stage(root,update,io.BytesIO(payload),opts,explicit_download=True)
    assert not list(root.glob('download-*'))
    assert not list(root.glob('.update-*'))
    assert state.pending_update(root,**opts)==update


def test_cancel_download_and_consent(setup):
    root,opts,envelope=setup
    update=state.accept_update(root,*envelope(),**opts)
    with pytest.raises(ValueError,match='consent'):
        stage(root,update,io.BytesIO(PAYLOAD),opts,explicit_download=False)
    task=Cancellation()
    def progress(*_):task.cancel()
    with pytest.raises(JobCancelled):
        stage(root,update,io.BytesIO(PAYLOAD),opts,explicit_download=True,progress=progress,cancel=task)
    assert not list(root.glob('download-*'))
    assert not list(root.glob('.update-*'))
    assert state.pending_update(root,**opts)==update


def test_superseded_update_cannot_be_staged(setup):
    root,opts,envelope=setup
    old=state.accept_update(root,*envelope(),**opts)
    state.accept_update(root,*envelope('1.0.3',3),**opts)
    with pytest.raises(ValueError,match='reservation changed'):
        stage(root,old,io.BytesIO(PAYLOAD),opts,explicit_download=True)
    assert not list(root.glob('download-*'))


def test_expiry_during_download_blocks_publication(setup):
    root,opts,envelope=setup
    update=state.accept_update(root,*envelope(),**opts)
    times=iter([NOW,datetime(2026,12,6,12,tzinfo=timezone.utc)])
    with pytest.raises(ValueError,match='expired'):
        stage(root,update,io.BytesIO(PAYLOAD),opts,explicit_download=True,clock=lambda:next(times))
    assert not list(root.glob('download-*'))
    assert not list(root.glob('.update-*'))
