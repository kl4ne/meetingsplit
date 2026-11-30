import os
import pytest

pytestmark=pytest.mark.skipif(os.name!="nt",reason="Windows CNG/DPAPI only")
SOURCE="a"*64
SETTINGS="b"*64
REQUEST="c"*64
PCM="d"*64


@pytest.fixture
def root(tmp_path,monkeypatch):
    from desktop import storage
    monkeypatch.setattr(storage,"validate_local_folder",lambda p:p)
    return tmp_path


def create(root):
    from engine.encrypted_meeting import EncryptedMeeting
    return EncryptedMeeting.create_internal(root,source_name="PRIVATE-SYNTHETIC-LABEL",
        source_sha256=SOURCE,source_bytes=123,settings_sha256=SETTINGS,
        duration_seconds=10,part_count=2)


def entry(part):
    return {"part":part,"request_sha256":REQUEST,"pcm_sha256":PCM,
            "rows":[{"part":part,"start":part,"end":part+1,"text":"PRIVATE-SYNTHETIC-ROW"}]}


def test_atomic_lifecycle_and_catalog(root):
    from engine.encrypted_meeting import EncryptedMeeting
    from engine.encrypted_catalog import list_encrypted_internal
    m=create(root)
    g,_,_=m.read()
    g=m.append(entry(1),expected_generation=g)
    m=EncryptedMeeting.open_internal(root,m.identity)
    assert m.resume_prefix(source_sha256=SOURCE,settings_sha256=SETTINGS,
        request_sha256s=[REQUEST],pcm_sha256s=[PCM])[1]==[entry(1)]
    g=m.append(entry(2),expected_generation=g)
    m.set_status("complete",expected_generation=g)
    assert list_encrypted_internal(root)["meetings"][0]["transcript_ready"]
    for path in root.rglob("*"):
        if path.is_file():
            raw=path.read_bytes()
            assert b"PRIVATE-SYNTHETIC-LABEL" not in raw and b"PRIVATE-SYNTHETIC-ROW" not in raw


def test_stale_and_incomplete_rejected(root):
    m=create(root)
    g,_,_=m.read()
    with pytest.raises(ValueError):
        m.set_status("complete",expected_generation=g)
    with pytest.raises(ValueError):
        m.append(entry(2),expected_generation=g)
    g2=m.append(entry(1),expected_generation=g)
    with pytest.raises(ValueError):
        m.append(entry(2),expected_generation=g)
    assert m.read()[0]==g2 and m.read()[2]==[entry(1)]


def test_generation_compare_and_swap(root):
    from engine.encrypted_objects import EncryptedObjects
    obj=EncryptedObjects.create_internal(root)
    a,_=obj.snapshot_versioned()
    b=obj.commit({"a":b"one"},expected_generation=a)
    with pytest.raises(ValueError,match="Stale"):
        obj.commit({"a":b"two"},expected_generation=a)
    assert obj.snapshot_versioned()==(b,{"a":b"one"})


@pytest.mark.parametrize("change",["source","settings","request","pcm"])
def test_resume_identity(root,change):
    m=create(root)
    m.append(entry(1),expected_generation=m.read()[0])
    kw=dict(source_sha256=SOURCE,settings_sha256=SETTINGS,request_sha256s=[REQUEST],pcm_sha256s=[PCM])
    key={"source":"source_sha256","settings":"settings_sha256","request":"request_sha256s","pcm":"pcm_sha256s"}[change]
    kw[key]=["e"*64] if key.endswith("s") else "e"*64
    with pytest.raises(ValueError):
        m.resume_prefix(**kw)


def test_cancel_resume_and_corrupt_catalog(root):
    from engine.encrypted_catalog import list_encrypted_internal
    from engine.encrypted_objects import NAMESPACE
    m=create(root)
    g=m.set_status("cancelled",expected_generation=m.read()[0])
    with pytest.raises(ValueError):
        m.append(entry(1),expected_generation=g)
    m.set_status("started",expected_generation=g)
    bad=root/(NAMESPACE+m.identity)/"current.vault"
    bad.write_bytes(b"corrupt")
    assert list_encrypted_internal(root)=={"meetings":[],"skipped":1}
