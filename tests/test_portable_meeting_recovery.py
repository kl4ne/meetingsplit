"""Synthetic meeting archive tests; no new inference or FFmpeg runs."""
import hashlib
import io
import json
import os
import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows CNG/DPAPI only")


@pytest.fixture
def meeting(tmp_path, monkeypatch):
    from desktop import storage
    from engine.encrypted_meeting import EncryptedMeeting
    from engine.encrypted_objects import NAMESPACE
    from engine.encrypted_media import _write_index, INDEX, SOURCE
    from engine.encrypted_media_decode import FragmentSink
    from engine.encrypted_stream import encrypt_stream
    monkeypatch.setattr(storage, "validate_local_folder", lambda p: p)
    root = tmp_path / "source"
    target = tmp_path / "target"
    root.mkdir()
    target.mkdir()
    original = b"synthetic original recording"
    pcm = b"\x01\x00" * 16000
    m = EncryptedMeeting.create_internal(root, source_name="PRIVATE-MEETING-SENTINEL",
        source_sha256=hashlib.sha256(original).hexdigest(), source_bytes=len(original),
        settings_sha256="b"*64, duration_seconds=1, part_count=1)
    media = root / (NAMESPACE + m.identity) / "media"
    batch = "c"*32
    directory = media / batch
    directory.mkdir(parents=True)
    with (media / SOURCE).open("xb") as out:
        encrypt_stream(io.BytesIO(original), out, m.identity, SOURCE)
    sink = FragmentSink(directory, m.identity+"-"+batch, frames=8000, max_pcm=len(pcm))
    sink.write(pcm)
    manifest = sink.finish()
    with (directory / "manifest.vault").open("xb") as out:
        encrypt_stream(io.BytesIO(json.dumps(manifest).encode()), out, m.identity+"-"+batch, "manifest.vault")
    _write_index(media / INDEX, m.identity, {"schema":1,"batch_id":batch,
        "source_sha256":hashlib.sha256(original).hexdigest(),"source_bytes":len(original),
        "samples":16000,"pcm_sha256":hashlib.sha256(pcm).hexdigest()})
    generation = m.append({"part":1,"request_sha256":"d"*64,
        "pcm_sha256":hashlib.sha256(pcm).hexdigest(),
        "rows":[{"part":1,"start":0,"end":1,"text":"PRIVATE-TRANSCRIPT-SENTINEL"}]},
        expected_generation=m.read()[0])
    m.set_status("complete", expected_generation=generation)
    return root, target, m, pcm, tmp_path / "backup"


def test_meeting_archive_roundtrip(meeting):
    from engine.portable_meeting_recovery import backup_meeting, restore_meeting
    from engine.encrypted_media import open_internal
    root, target, m, pcm, archive = meeting
    key = os.urandom(32)
    before = m._store.snapshot()
    backup_meeting(root, m.identity, archive, key)
    restored = restore_meeting(target, m.identity, archive, key, explicit=True)
    assert restored._store.snapshot() == before == m._store.snapshot()
    assert open_internal(target, m.identity).read_samples(0,16000) == pcm
    for folder in (archive, target):
        for path in folder.rglob("*"):
            if path.is_file():
                data = path.read_bytes()
                assert b"PRIVATE-MEETING-SENTINEL" not in data
                assert b"PRIVATE-TRANSCRIPT-SENTINEL" not in data
    with pytest.raises(FileExistsError):
        restore_meeting(target, m.identity, archive, key, explicit=True)
    with pytest.raises(FileExistsError):
        backup_meeting(root, m.identity, archive, key)


def test_meeting_archive_authentication_and_inventory(meeting):
    from engine.portable_meeting_recovery import backup_meeting, restore_meeting
    root, target, m, _, archive = meeting
    key = os.urandom(32)
    backup_meeting(root, m.identity, archive, key)
    with pytest.raises(ValueError, match="authorization"):
        restore_meeting(target, m.identity, archive, key)
    with pytest.raises(ValueError):
        restore_meeting(target, m.identity, archive, os.urandom(32), explicit=True)
    (archive / "extra.txt").write_bytes(b"unexpected")
    with pytest.raises(ValueError, match="Unexpected"):
        restore_meeting(target, m.identity, archive, key, explicit=True)
    (archive / "extra.txt").unlink()
    member = archive / "media" / "source.vault"
    raw = member.read_bytes()
    member.write_bytes(raw[:-1]+bytes([raw[-1]^1]))
    with pytest.raises(ValueError):
        restore_meeting(target, m.identity, archive, key, explicit=True)
    assert list(target.iterdir()) == []


def test_meeting_archive_interruption_and_cancel(meeting):
    from engine.portable_meeting_recovery import backup_meeting, restore_meeting
    root, target, m, _, archive = meeting
    key = os.urandom(32)
    with pytest.raises(RuntimeError, match="cancelled"):
        backup_meeting(root, m.identity, archive, key, cancelled=lambda: True)
    assert not archive.exists()
    backup_meeting(root, m.identity, archive, key)
    def interrupted(step):
        if step == "verified":
            raise RuntimeError("synthetic interruption")
    with pytest.raises(RuntimeError, match="synthetic interruption"):
        restore_meeting(target, m.identity, archive, key, explicit=True, fault=interrupted)
    assert list(target.iterdir()) == []


def _root_profile(root):
    from engine.encrypted_profile import EncryptedProfile
    from engine.encrypted_dictionary import load_dictionary, save_dictionary
    from engine.encrypted_batch import create_queue
    profile = EncryptedProfile.create_internal(root)
    current = load_dictionary(profile)
    save_dictionary(profile, [{"from":"PRIVATE-ROOT-TERM","to":"CORRECTED-TERM"}],
        expected_generation=current["generation"], expected_hash=None)
    source = root / "PRIVATE-UNADMITTED.wav"
    source.write_bytes(b"unadmitted source remains external to backup")
    create_queue(profile, [source], {"model":"tiny","language":"en",
        "preserve_quality":False,"cpu_only":True},
        expected_generation=profile.snapshot_versioned()[0])
    return profile, source


def test_protected_root_roundtrip(meeting):
    from engine.portable_root_recovery import backup_root, restore_root
    from engine.encrypted_profile import EncryptedProfile
    from engine.encrypted_meeting import EncryptedMeeting
    from engine.encrypted_media import open_internal
    root, target, m, pcm, archive = meeting
    profile, source = _root_profile(root)
    original = source.read_bytes()
    key = os.urandom(32)
    result = backup_root(root, profile.identity, archive, key, quiescent=True)
    assert result["meetings"] == 1
    restored_root = target / "restored"
    assert restore_root(restored_root, profile.identity, archive, key,
                        explicit=True) == result
    restored_profile = EncryptedProfile.open_internal(restored_root, profile.identity)
    restored_meeting = EncryptedMeeting.open_internal(restored_root, m.identity)
    assert restored_profile.snapshot() == profile.snapshot()
    assert restored_meeting._store.snapshot() == m._store.snapshot()
    assert open_internal(restored_root, m.identity).read_samples(0,16000) == pcm
    assert source.read_bytes() == original
    assert not (restored_root / source.name).exists()
    for folder in (archive, restored_root):
        for path in folder.rglob("*"):
            if path.is_file():
                raw = path.read_bytes()
                assert b"PRIVATE-ROOT-TERM" not in raw
                assert b"PRIVATE-UNADMITTED" not in raw
                assert b"PRIVATE-TRANSCRIPT-SENTINEL" not in raw
    with pytest.raises(FileExistsError):
        restore_root(restored_root, profile.identity, archive, key, explicit=True)


def test_root_requires_quiescence_and_rejects_tampered_members(meeting):
    from engine.portable_root_recovery import backup_root, restore_root
    root, target, m, _, archive = meeting
    profile, _ = _root_profile(root)
    key = os.urandom(32)
    with pytest.raises(ValueError, match="Stop all"):
        backup_root(root, profile.identity, archive, key)
    with pytest.raises(ValueError, match="outside"):
        backup_root(root, profile.identity, root / "archive", key, quiescent=True)
    backup_root(root, profile.identity, archive, key, quiescent=True)
    dest = target / "restored"
    with pytest.raises(ValueError, match="authorization"):
        restore_root(dest, profile.identity, archive, key)
    with pytest.raises(ValueError):
        restore_root(dest, profile.identity, archive, os.urandom(32), explicit=True)
    member = archive / "meetings" / m.identity / "inventory.enc"
    data = member.read_bytes()
    member.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
    with pytest.raises(ValueError, match="receipt mismatch"):
        restore_root(dest, profile.identity, archive, key, explicit=True)
    assert list(target.iterdir()) == []


def test_root_restore_interruption_cleans_owned_stage(meeting):
    from engine.portable_root_recovery import backup_root, restore_root
    root, target, _, _, archive = meeting
    profile, _ = _root_profile(root)
    key = os.urandom(32)
    backup_root(root, profile.identity, archive, key, quiescent=True)
    def interrupted(step):
        if step == "verified":
            raise RuntimeError("synthetic interruption")
    with pytest.raises(RuntimeError, match="interruption"):
        restore_root(target / "restored", profile.identity, archive, key,
                     explicit=True, fault=interrupted)
    assert list(target.iterdir()) == []
