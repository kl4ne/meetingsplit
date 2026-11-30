"""New recovery adapter tests; existing cryptographic QA is not repeated."""
import os
from pathlib import Path
import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows CNG/DPAPI only")


@pytest.fixture
def example(tmp_path, monkeypatch):
    from desktop import storage
    from engine.encrypted_profile import EncryptedProfile
    from engine.encrypted_dictionary import load_dictionary, save_dictionary
    monkeypatch.setattr(storage, "validate_local_folder", lambda p: Path(p))
    source = tmp_path / "source"
    target = tmp_path / "target"
    source.mkdir()
    target.mkdir()
    profile = EncryptedProfile.create_internal(source)
    initial = load_dictionary(profile)
    rules = [{"from": "Private recovery sentinel", "to": "Corrected recovery sentinel"}]
    save_dictionary(profile, rules, expected_generation=initial["generation"], expected_hash=None)
    return profile, source, target, rules


def test_dictionary_recovery_new_dpapi_profile(example):
    from engine.encrypted_dictionary import load_dictionary
    from engine.encrypted_dictionary_recovery import backup_dictionary, restore_dictionary, generate_key
    profile, source, target, rules = example
    before = profile.snapshot()
    key = generate_key()
    backup = backup_dictionary(profile, key)
    assert b"Private recovery sentinel" not in backup and key not in backup
    restored = restore_dictionary(target, profile.identity, key, backup, explicit=True)
    assert restored.identity == profile.identity
    assert load_dictionary(restored)["rules"] == rules
    assert profile.snapshot() == before
    assert restored.snapshot() == before
    for path in target.rglob("*"):
        if path.is_file():
            assert b"Private recovery sentinel" not in path.read_bytes()


def test_dictionary_recovery_rejects_unauthorized_wrong_key_and_tamper(example):
    from engine.encrypted_dictionary_recovery import backup_dictionary, restore_dictionary, generate_key, RecoveryError
    profile, _, target, _ = example
    key = generate_key()
    backup = backup_dictionary(profile, key)
    with pytest.raises(RecoveryError, match="authorization"):
        restore_dictionary(target, profile.identity, key, backup)
    with pytest.raises(RecoveryError):
        restore_dictionary(target, profile.identity, generate_key(), backup, explicit=True)
    bad = backup[:-1] + bytes([backup[-1] ^ 1])
    with pytest.raises(RecoveryError):
        restore_dictionary(target, profile.identity, key, bad, explicit=True)
    assert list(target.iterdir()) == []


def test_dictionary_recovery_preserves_existing_profile(example):
    from engine.encrypted_profile import EncryptedProfile
    from engine.encrypted_dictionary_recovery import backup_dictionary, restore_dictionary, generate_key, RecoveryError
    profile, _, target, _ = example
    existing = EncryptedProfile.create_internal(target)
    before = existing.snapshot()
    key = generate_key()
    with pytest.raises(RecoveryError, match="existing"):
        restore_dictionary(target, profile.identity, key, backup_dictionary(profile, key), explicit=True)
    assert existing.snapshot() == before
    assert len(list(target.iterdir())) == 1


def test_dictionary_recovery_rejects_other_objects(example):
    from engine.encrypted_dictionary_recovery import restore_dictionary, generate_key, RecoveryError
    from engine.portable_recovery import seal
    profile, _, target, _ = example
    key = generate_key()
    backup = seal({**profile.snapshot(), "batch-index.json": b"[]"}, profile.identity, key)
    with pytest.raises(RecoveryError, match="dictionary-only"):
        restore_dictionary(target, profile.identity, key, backup, explicit=True)
    assert list(target.iterdir()) == []


def test_dictionary_recovery_fault_before_publication(example):
    from engine.encrypted_dictionary_recovery import backup_dictionary, restore_dictionary, generate_key
    profile, _, target, _ = example
    key = generate_key()
    def fail(step):
        if step == "verified":
            raise RuntimeError("synthetic interruption")
    with pytest.raises(RuntimeError, match="synthetic interruption"):
        restore_dictionary(target, profile.identity, key, backup_dictionary(profile, key), explicit=True, fault=fail)
    assert list(target.iterdir()) == []
