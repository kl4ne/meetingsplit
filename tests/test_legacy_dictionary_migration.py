"""Windows tests for explicit non-destructive legacy dictionary migration."""
import hashlib
import json
import os
from pathlib import Path
import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows CNG/DPAPI only")


@pytest.fixture
def migration(tmp_path, monkeypatch):
    from desktop import storage
    from engine.encrypted_profile import EncryptedProfile
    from engine.custom_dictionary import NAME
    from engine.encrypted_batch import create_queue
    monkeypatch.setattr(storage, "validate_local_folder", lambda p: Path(p))
    root=tmp_path/"legacy"
    target=tmp_path/"protected"
    root.mkdir()
    target.mkdir()
    rules=[{"from":"PRIVATE-LEGACY-TERM","to":"Corrected term"}]
    source=root/NAME
    raw=json.dumps({"schema":1,"rules":rules},indent=2).encode()
    source.write_bytes(raw)
    profile=EncryptedProfile.create_internal(target)
    recording=root/"synthetic.wav"
    recording.write_bytes(b"synthetic recording")
    create_queue(profile,[recording],{"model":"tiny","language":"en","preserve_quality":False,
        "cpu_only":True},expected_generation=profile.snapshot_versioned()[0])
    return root,target,profile,source,raw,rules


def test_migrate_dictionary_preserves_source_and_queue(migration):
    from engine.legacy_dictionary_migration import migrate_dictionary
    from engine.encrypted_dictionary import load_dictionary,OBJECT
    root,target,profile,source,raw,rules=migration
    generation,before=profile.snapshot_versioned()
    result=migrate_dictionary(root,profile,expected_source_hash=hashlib.sha256(raw).hexdigest(),
        expected_generation=generation,explicit=True)
    assert result["rules"]==1 and source.read_bytes()==raw
    assert load_dictionary(profile)["rules"]==rules
    after=profile.snapshot()
    assert {k:v for k,v in after.items() if k!=OBJECT}==before
    for path in target.rglob("*"):
        if path.is_file():
            assert b"PRIVATE-LEGACY-TERM" not in path.read_bytes()
    with pytest.raises(ValueError,match="already exists"):
        migrate_dictionary(root,profile,expected_source_hash=hashlib.sha256(raw).hexdigest(),
            expected_generation=profile.snapshot_versioned()[0],explicit=True)
    assert profile.snapshot()==after and source.read_bytes()==raw


def test_migrate_refuses_without_consent_or_matching_receipts(migration):
    from engine.legacy_dictionary_migration import migrate_dictionary
    root,_,profile,source,raw,_=migration
    generation,before=profile.snapshot_versioned()
    digest=hashlib.sha256(raw).hexdigest()
    with pytest.raises(ValueError,match="authorization"):
        migrate_dictionary(root,profile,expected_source_hash=digest,expected_generation=generation)
    with pytest.raises(ValueError,match="changed"):
        migrate_dictionary(root,profile,expected_source_hash="0"*64,
            expected_generation=generation,explicit=True)
    with pytest.raises(ValueError,match="Stale"):
        migrate_dictionary(root,profile,expected_source_hash=digest,
            expected_generation="0"*32,explicit=True)
    assert profile.snapshot_versioned()==(generation,before)
    assert source.read_bytes()==raw


def test_invalid_legacy_schema_and_cancellation_leave_data_intact(migration):
    from engine.legacy_dictionary_migration import migrate_dictionary
    root,_,profile,source,raw,_=migration
    generation,before=profile.snapshot_versioned()
    with pytest.raises(RuntimeError,match="cancelled"):
        migrate_dictionary(root,profile,expected_source_hash=hashlib.sha256(raw).hexdigest(),
            expected_generation=generation,explicit=True,cancelled=lambda:True)
    bad=b'{"schema":1,"rules":[],"rules":[]}'
    source.write_bytes(bad)
    with pytest.raises(ValueError,match="Duplicate"):
        migrate_dictionary(root,profile,expected_source_hash=hashlib.sha256(bad).hexdigest(),
            expected_generation=generation,explicit=True)
    assert profile.snapshot_versioned()==(generation,before)
    assert source.read_bytes()==bad
