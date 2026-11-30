"""Encrypted speaker sidecar ledger tests; synthetic timeline only."""
import hashlib
import os
from pathlib import Path

import pytest
pytestmark=pytest.mark.skipif(os.name!="nt",reason="Windows CNG/DPAPI only")

SOURCE="a"*64
SETTINGS="b"*64
REQUEST="c"*64
PCM="d"*64
MODEL="pyannote/speaker-diarization-community-1"
MODEL_REVISION="3533c8cf8e369892e6b79ff1bf80f7b0286a54ee"


@pytest.fixture
def completed(root):
    from engine.encrypted_meeting import EncryptedMeeting
    meeting=EncryptedMeeting.create_internal(root,source_name="synthetic.wav",
        source_sha256=SOURCE,source_bytes=123,settings_sha256=SETTINGS,
        duration_seconds=10,part_count=1)
    rows=[
        {"part":1,"start":0.5,"end":1.5,"text":"PRIVATE-TRANSCRIPT-ALPHA"},
        {"part":1,"start":2.0,"end":3.0,"text":"PRIVATE-TRANSCRIPT-BETA"},
    ]
    entry={"part":1,"request_sha256":REQUEST,"pcm_sha256":PCM,"rows":rows}
    generation=meeting.append(entry,expected_generation=meeting.read()[0])
    meeting.set_status("complete",expected_generation=generation)
    return meeting.identity,rows


@pytest.fixture
def root(tmp_path,monkeypatch):
    from desktop import storage
    monkeypatch.setattr(storage,"validate_local_folder",lambda p:p)
    return tmp_path


def sidecar(rows,digest,revision=MODEL_REVISION):
    from engine.speaker_alignment import align_speakers
    return align_speakers(rows,[
        {"start":0.5,"end":1.5,"speaker":"SPEAKER_00"},
        {"start":2.0,"end":3.0,"speaker":"SPEAKER_01"},
    ],duration=10,source_transcript_sha256=digest,model=MODEL,model_revision=revision)


def test_sidecar_roundtrip_is_encrypted_and_original_transcript_immutable(root,completed):
    from engine.encrypted_meeting import EncryptedMeeting
    from engine.encrypted_objects import NAMESPACE
    identity,rows=completed
    meeting=EncryptedMeeting.open_internal(root,identity)
    digest=meeting.transcript_sha256()
    original=meeting.read()[2]
    data=sidecar(rows,digest)
    saved=meeting.save_speaker_sidecar(data,expected_generation=meeting.read()[0],
        expected_transcript_sha256=digest,expected_parent_sidecar_id=None)
    reopened=EncryptedMeeting.open_internal(root,identity)
    assert reopened.load_speaker_sidecar(saved["sidecar_id"])==data
    assert reopened.read()[2]==original
    summary=reopened.list_speaker_sidecars()
    assert summary[0]["id"]==saved["sidecar_id"]
    assert summary[0]["speaker_count"]==2 and summary[0]["segment_count"]==2
    folder=root/(NAMESPACE+identity)
    assert not list(folder.rglob("SPEAKER_ALIGNMENT.json"))
    for path in folder.rglob("*"):
        if path.is_file():
            raw=path.read_bytes()
            assert b"PRIVATE-TRANSCRIPT-ALPHA" not in raw
            assert b"SPEAKER_00" not in raw
            assert b"pyannote/speaker-diarization-community-1" not in raw


def test_sidecar_is_idempotent_and_stale_writes_rejected(root,completed):
    from engine.encrypted_meeting import EncryptedMeeting
    identity,rows=completed
    meeting=EncryptedMeeting.open_internal(root,identity)
    digest=meeting.transcript_sha256()
    initial_generation=meeting.read()[0]
    data=sidecar(rows,digest)
    first=meeting.save_speaker_sidecar(data,expected_generation=initial_generation,
        expected_transcript_sha256=digest,expected_parent_sidecar_id=None)
    current=EncryptedMeeting.open_internal(root,identity)
    duplicate=current.save_speaker_sidecar(data,expected_generation=current.read()[0],
        expected_transcript_sha256=digest,expected_parent_sidecar_id=first["sidecar_id"])
    assert duplicate["existing"] is True and duplicate["generation"]==first["generation"]
    with pytest.raises(ValueError,match="Stale"):
        meeting.save_speaker_sidecar(data,expected_generation=initial_generation,
            expected_transcript_sha256=digest,expected_parent_sidecar_id=None)
    changed=sidecar(rows,digest,"different-model-revision")
    with pytest.raises(ValueError,match="history changed"):
        current.save_speaker_sidecar(changed,expected_generation=current.read()[0],
            expected_transcript_sha256=digest,expected_parent_sidecar_id=None)


def test_sidecar_history_and_transcript_revisions_coexist(root,completed):
    from engine.encrypted_meeting import EncryptedMeeting
    identity,rows=completed
    meeting=EncryptedMeeting.open_internal(root,identity)
    digest=meeting.transcript_sha256()
    saved=meeting.save_speaker_sidecar(sidecar(rows,digest),
        expected_generation=meeting.read()[0],expected_transcript_sha256=digest,
        expected_parent_sidecar_id=None)
    edited=[dict(row) for row in rows]
    edited[0]["text"]="MANUAL-REVISION-PRIVATE"
    meeting=EncryptedMeeting.open_internal(root,identity)
    revision=meeting.save_revision(edited,expected_generation=meeting.read()[0],
        expected_transcript_sha256=digest,expected_parent_revision_id=None)
    reopened=EncryptedMeeting.open_internal(root,identity)
    assert reopened.load_speaker_sidecar(saved["sidecar_id"])["segments"][0]["speaker_id"]=="SPEAKER_00"
    assert reopened.load_revision(revision["revision_id"])==edited
    assert len(reopened.list_speaker_sidecars())==1
    assert len(reopened.list_revisions())==1


def test_invalid_or_wrong_transcript_sidecar_rejected(root,completed):
    from engine.encrypted_meeting import EncryptedMeeting
    identity,rows=completed
    meeting=EncryptedMeeting.open_internal(root,identity)
    digest=meeting.transcript_sha256()
    invalid=sidecar(rows,digest)
    invalid["segments"][0]["text"]="must not duplicate transcript"
    with pytest.raises(ValueError,match="fields"):
        meeting.save_speaker_sidecar(invalid,expected_generation=meeting.read()[0],
            expected_transcript_sha256=digest,expected_parent_sidecar_id=None)
    valid=sidecar(rows,digest)
    with pytest.raises(ValueError,match="transcript changed"):
        meeting.save_speaker_sidecar(valid,expected_generation=meeting.read()[0],
            expected_transcript_sha256="f"*64,expected_parent_sidecar_id=None)


def test_sidecar_duration_and_timeline_are_bound_to_encrypted_source(root,completed):
    from engine.encrypted_meeting import EncryptedMeeting
    identity,rows=completed
    meeting=EncryptedMeeting.open_internal(root,identity)
    digest=meeting.transcript_sha256()
    bad=sidecar(rows,digest)
    bad["duration"]=9.5
    with pytest.raises(ValueError,match="duration"):
        meeting.save_speaker_sidecar(bad,expected_generation=meeting.read()[0],
            expected_transcript_sha256=digest,expected_parent_sidecar_id=None)
