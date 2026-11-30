"""Windows encrypted profile and dictionary tests; synthetic data only."""
import json
import os
from pathlib import Path
import pytest
pytestmark=pytest.mark.skipif(os.name!="nt",reason="Windows CNG/DPAPI only")


@pytest.fixture
def root(tmp_path,monkeypatch):
    from desktop import storage
    monkeypatch.setattr(storage,"validate_local_folder",lambda p:Path(p))
    return tmp_path


def test_encrypted_dictionary_roundtrip_and_suggestions(root):
    from engine.encrypted_profile import EncryptedProfile,PROFILE_NAMESPACE
    from engine.encrypted_dictionary import load_dictionary,save_dictionary,suggestions
    profile=EncryptedProfile.create_internal(root)
    first=load_dictionary(profile)
    rules=[{"from":"Jhon Smith","to":"John Smith"},{"from":"Meeting Split","to":"MeetingSplit"}]
    saved=save_dictionary(profile,rules,expected_generation=first["generation"],expected_hash=None)
    reopened=EncryptedProfile.open_internal(root,profile.identity)
    loaded=load_dictionary(reopened)
    assert loaded["rules"]==rules and loaded["sha256"]==saved["sha256"]
    matches=suggestions("Jhon Smith met the Jhon Smith team.",reopened)
    assert matches[0]["preview"]=="John Smith met the John Smith team."
    folder=root/(PROFILE_NAMESPACE+profile.identity)
    for path in folder.rglob("*"):
        if path.is_file():
            raw=path.read_bytes()
            assert b"Jhon Smith" not in raw and b"John Smith" not in raw
            assert b"MeetingSplit" not in raw


def test_dictionary_requires_generation_and_content_compare_and_swap(root):
    from engine.encrypted_profile import EncryptedProfile
    from engine.encrypted_dictionary import load_dictionary,save_dictionary
    profile=EncryptedProfile.create_internal(root)
    initial=load_dictionary(profile)
    rules=[{"from":"Alpha private","to":"Alpha corrected"}]
    save_dictionary(profile,rules,expected_generation=initial["generation"],expected_hash=None)
    with pytest.raises(ValueError,match="Stale"):
        save_dictionary(profile,[],expected_generation=initial["generation"],expected_hash=None)
    current=load_dictionary(profile)
    with pytest.raises(ValueError,match="changed"):
        save_dictionary(profile,[],expected_generation=current["generation"],expected_hash="0"*64)


def test_profile_open_or_create_never_imports_legacy_dictionary(root):
    from engine.encrypted_profile import EncryptedProfile,PROFILE_NAMESPACE
    from engine.encrypted_dictionary import load_dictionary
    legacy=root/"DICCIONARIO_PERSONAL.json"
    legacy.write_text(json.dumps({"schema":1,"rules":[{"from":"PRIVATE LEGACY","to":"PRIVATE"}]}),encoding="utf-8")
    before=legacy.read_bytes()
    profile=EncryptedProfile.find_or_create_internal(root)
    assert load_dictionary(profile)["rules"]==[]
    assert legacy.read_bytes()==before
    assert EncryptedProfile.find_or_create_internal(root).identity==profile.identity
    assert (root/(PROFILE_NAMESPACE+profile.identity)).is_dir()


def test_ambiguous_profiles_fail_closed(root):
    from engine.encrypted_profile import EncryptedProfile
    from engine.encrypted_generation import VaultError
    first=EncryptedProfile.create_internal(root)
    EncryptedProfile.create_internal(root)
    with pytest.raises(VaultError,match="Multiple encrypted profiles"):
        EncryptedProfile.find_or_create_internal(root)
    assert EncryptedProfile.open_internal(root,first.identity).identity==first.identity


def test_legacy_processing_cannot_open_profile_vault_path(root):
    from engine.encrypted_profile import EncryptedProfile,PROFILE_NAMESPACE
    from engine.storage_policy import require_legacy_location,StorageModeError
    profile=EncryptedProfile.create_internal(root)
    folder=root/(PROFILE_NAMESPACE+profile.identity)
    with pytest.raises(StorageModeError):
        require_legacy_location(folder)


def test_invalid_encrypted_dictionary_schema_fails_closed(root):
    from engine.encrypted_profile import EncryptedProfile
    from engine.encrypted_dictionary import load_dictionary,OBJECT
    profile=EncryptedProfile.create_internal(root)
    generation,objects=profile.snapshot_versioned()
    objects[OBJECT]=b'{"schema":1,"rules":[],"unexpected":true}'
    profile.commit(objects,expected_generation=generation)
    with pytest.raises(ValueError,match="schema"):
        load_dictionary(profile)
