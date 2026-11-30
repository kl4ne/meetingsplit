import copy
import hashlib
import json
from pathlib import Path

import pytest

from engine import job
from engine import transcript_editor
from engine import speaker_alignment
from engine import speaker_sidecar
import desktop.storage as storage


@pytest.fixture
def completed_job(tmp_path, monkeypatch):
    validate = lambda path: Path(path).resolve(strict=True)
    monkeypatch.setattr(job, "validate_local_folder", validate)
    monkeypatch.setattr(storage, "validate_local_folder", validate)
    folder = tmp_path / "MeetingSplit-speaker-test"
    folder.mkdir()
    rows = [
        {"start": 0.1, "end": 1.5, "text": "Secret original words.", "part": 1},
        {"start": 2.0, "end": 3.8, "text": "Another private sentence.", "part": 2},
    ]
    checkpoints = {}
    for row in rows:
        part = row["part"]
        path = folder / f"transcripcion_parte_{part:02}.json"
        job._write_json(path, {"segments": [row], "device": "CPU"})
        checkpoints[str(part)] = hashlib.sha256(path.read_bytes()).hexdigest()
    job._write_json(folder / transcript_editor.AGGREGATE, {"segments": rows})
    job._write_json(folder / "manifest.json", {
        "status": "complete",
        "transcript_ready": True,
        "resume_signature": {"settings": {"action": "both"}},
        "transcription_segments": len(rows),
        "clips": [{"number": 1}, {"number": 2}],
        "checkpoints": checkpoints,
    })
    (folder / "TRANSCRIPCION_COMPLETA.txt").write_text(
        "Secret original words.\nAnother private sentence.\n", encoding="utf-8"
    )
    (folder / "RESULTADOS_COMPLETOS.zip").write_bytes(b"original archive bytes")
    return folder, rows


def make_sidecar(folder):
    snapshot = transcript_editor.load_editor_snapshot(folder)
    return speaker_alignment.align_speakers(
        snapshot["segments"],
        [
            {"start": 0.1, "end": 1.5, "speaker": "SPEAKER_00"},
            {"start": 2.0, "end": 3.8, "speaker": "SPEAKER_01"},
        ],
        duration=4.0,
        source_transcript_sha256=snapshot["source_transcript_sha256"],
        model="pyannote/speaker-diarization-community-1",
        model_revision="3533c8cf8e369892e6b79ff1bf80f7b0286a54ee",
    )


def file_hashes(folder):
    return {
        path.relative_to(folder).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in folder.rglob("*")
        if path.is_file() and not path.is_symlink()
    }


def test_save_and_load_immutable_sidecar_without_touching_original(completed_job):
    folder, _ = completed_job
    before = file_hashes(folder)
    snapshot = transcript_editor.load_editor_snapshot(folder)
    sidecar = make_sidecar(folder)
    saved = speaker_sidecar.save_speaker_sidecar(
        folder, sidecar, snapshot["source_transcript_sha256"]
    )
    assert saved.is_dir()
    assert saved.name.startswith("DIARIZACION-")
    loaded = speaker_sidecar.load_speaker_sidecar(folder, saved.name)
    assert loaded["sidecar"] == sidecar
    assert loaded["receipt"]["source_transcript_sha256"] == snapshot["source_transcript_sha256"]
    assert "Secret original words." not in (saved / speaker_sidecar.SIDECAR_FILE).read_text(encoding="utf-8")
    after = file_hashes(folder)
    for name, digest in before.items():
        assert after[name] == digest
    assert (folder / "RESULTADOS_COMPLETOS.zip").read_bytes() == b"original archive bytes"


def test_save_is_idempotent_for_exact_same_result(completed_job):
    folder, _ = completed_job
    snapshot = transcript_editor.load_editor_snapshot(folder)
    sidecar = make_sidecar(folder)
    first = speaker_sidecar.save_speaker_sidecar(folder, sidecar, snapshot["source_transcript_sha256"])
    second = speaker_sidecar.save_speaker_sidecar(folder, sidecar, snapshot["source_transcript_sha256"])
    assert first == second
    assert speaker_sidecar.list_speaker_sidecars(folder) == [first.name]


def test_stale_expected_transcript_rejected(completed_job):
    folder, _ = completed_job
    sidecar = make_sidecar(folder)
    with pytest.raises(ValueError, match="Transcript changed"):
        speaker_sidecar.save_speaker_sidecar(folder, sidecar, "0" * 64)
    assert speaker_sidecar.list_speaker_sidecars(folder) == []


def test_stale_sidecar_rejected_after_valid_source_revision(completed_job):
    folder, rows = completed_job
    snapshot = transcript_editor.load_editor_snapshot(folder)
    sidecar = make_sidecar(folder)
    saved = speaker_sidecar.save_speaker_sidecar(folder, sidecar, snapshot["source_transcript_sha256"])

    updated = [dict(row) for row in rows]
    updated[0]["text"] = "Corrected original transcript."
    part_path = folder / "transcripcion_parte_01.json"
    job._write_json(part_path, {"segments": [updated[0]], "device": "CPU"})
    checkpoints = {
        "1": hashlib.sha256(part_path.read_bytes()).hexdigest(),
        "2": hashlib.sha256((folder / "transcripcion_parte_02.json").read_bytes()).hexdigest(),
    }
    job._write_json(folder / transcript_editor.AGGREGATE, {"segments": updated})
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    manifest["checkpoints"] = checkpoints
    job._write_json(folder / "manifest.json", manifest)

    with pytest.raises(ValueError, match="stale"):
        speaker_sidecar.load_speaker_sidecar(folder, saved.name)


def test_tampered_sidecar_json_rejected(completed_job):
    folder, _ = completed_job
    snapshot = transcript_editor.load_editor_snapshot(folder)
    saved = speaker_sidecar.save_speaker_sidecar(
        folder, make_sidecar(folder), snapshot["source_transcript_sha256"]
    )
    path = saved / speaker_sidecar.SIDECAR_FILE
    data = json.loads(path.read_text(encoding="utf-8"))
    data["segments"][0]["speaker_id"] = "UNAUTHORIZED"
    job._write_json(path, data)
    with pytest.raises(ValueError, match="receipt integrity"):
        speaker_sidecar.load_speaker_sidecar(folder, saved.name)


def test_invalid_alignment_cannot_be_persisted(completed_job):
    folder, _ = completed_job
    snapshot = transcript_editor.load_editor_snapshot(folder)
    sidecar = make_sidecar(folder)
    sidecar["segments"][0]["text"] = "Should never be duplicated"
    with pytest.raises(ValueError, match="fields"):
        speaker_sidecar.save_speaker_sidecar(folder, sidecar, snapshot["source_transcript_sha256"])
    assert speaker_sidecar.list_speaker_sidecars(folder) == []


def test_assignment_to_unknown_speaker_rejected(completed_job):
    folder, _ = completed_job
    snapshot = transcript_editor.load_editor_snapshot(folder)
    sidecar = make_sidecar(folder)
    sidecar["segments"][0]["speaker_id"] = "SPEAKER_99"
    with pytest.raises(ValueError, match="unknown speaker"):
        speaker_sidecar.save_speaker_sidecar(folder, sidecar, snapshot["source_transcript_sha256"])


def test_mixed_segment_cannot_force_a_speaker(completed_job):
    folder, _ = completed_job
    snapshot = transcript_editor.load_editor_snapshot(folder)
    sidecar = make_sidecar(folder)
    sidecar["segments"][0]["status"] = "mixed"
    with pytest.raises(ValueError, match="cannot force"):
        speaker_sidecar.save_speaker_sidecar(folder, sidecar, snapshot["source_transcript_sha256"])


def test_unsafe_sidecar_identifier_rejected(completed_job):
    folder, _ = completed_job
    for name in ("../manifest.json", "DIARIZACION-not-a-hash", "C:/Windows"):
        with pytest.raises(ValueError, match="identifier"):
            speaker_sidecar.load_speaker_sidecar(folder, name)


def test_list_ignores_untrusted_directory_names(completed_job):
    folder, _ = completed_job
    (folder / "DIARIZACION-not-valid").mkdir()
    (folder / "DIARIZACION-" + Path("a" * 24)).mkdir() if False else None
    assert speaker_sidecar.list_speaker_sidecars(folder) == []



def test_speaker_sidecar_is_not_added_to_existing_result_zip_members(completed_job):
    folder, _ = completed_job
    snapshot = transcript_editor.load_editor_snapshot(folder)
    saved = speaker_sidecar.save_speaker_sidecar(
        folder, make_sidecar(folder), snapshot["source_transcript_sha256"]
    )
    manifest = {
        "resume_signature": {"settings": {"action": "transcribe", "local_summary": False}},
        "checkpoints": {"1": "a" * 64, "2": "b" * 64},
    }
    members = job._job_archive_names(folder, manifest)
    assert "manifest.json" in members
    assert saved.name not in members
    assert not any(name.startswith(saved.name + "/") for name in members)



def test_unhashable_status_and_speaker_values_fail_closed(completed_job):
    folder, _ = completed_job
    snapshot = transcript_editor.load_editor_snapshot(folder)
    for field, value in (("status", []), ("speaker_id", [])):
        sidecar = make_sidecar(folder)
        sidecar["segments"][0][field] = value
        with pytest.raises(ValueError):
            speaker_sidecar.save_speaker_sidecar(folder, sidecar, snapshot["source_transcript_sha256"])


def test_first_seen_must_match_model_turns(completed_job):
    folder, _ = completed_job
    snapshot = transcript_editor.load_editor_snapshot(folder)
    sidecar = make_sidecar(folder)
    sidecar["speaker_ids"][0]["first_seen"] = 1.0
    with pytest.raises(ValueError, match="first-seen"):
        speaker_sidecar.save_speaker_sidecar(folder, sidecar, snapshot["source_transcript_sha256"])


def test_sidecar_duration_must_cover_original_timeline(completed_job):
    folder, _ = completed_job
    snapshot = transcript_editor.load_editor_snapshot(folder)
    sidecar = make_sidecar(folder)
    sidecar["duration"] = 3.0
    sidecar["speaker_turns"][1]["end"] = 3.0
    with pytest.raises(ValueError, match="shorter"):
        speaker_sidecar.save_speaker_sidecar(folder, sidecar, snapshot["source_transcript_sha256"])


def test_policy_thresholds_must_be_consistent(completed_job):
    folder, _ = completed_job
    snapshot = transcript_editor.load_editor_snapshot(folder)
    sidecar = make_sidecar(folder)
    sidecar["policy"]["secondary_limit"] = 0.9
    with pytest.raises(ValueError, match="thresholds"):
        speaker_sidecar.save_speaker_sidecar(folder, sidecar, snapshot["source_transcript_sha256"])
