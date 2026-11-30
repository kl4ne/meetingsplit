from pathlib import Path
import copy

import pytest

from desktop.speaker_dialog import build_display_rows


def source():
    return {
        "source_transcript_sha256": "a" * 64,
        "segments": [
            {"start": 0.0, "end": 2.0, "text": "Hola, buenos días.", "part": 1},
            {"start": 2.0, "end": 4.0, "text": "Good morning.", "part": 2},
            {"start": 4.0, "end": 6.0, "text": "Overlapping words.", "part": 2},
        ],
    }


def sidecar():
    return {
        "schema": 1,
        "source_transcript_sha256": "a" * 64,
        "model": "pyannote/speaker-diarization-community-1",
        "model_revision": "3533c8cf8e369892e6b79ff1bf80f7b0286a54ee",
        "duration": 6.0,
        "speaker_ids": [
            {"speaker_id": "SPEAKER_00", "first_seen": 0.0},
            {"speaker_id": "SPEAKER_01", "first_seen": 3.0},
        ],
        "speaker_turns": [
            {"start": 0.0, "end": 3.0, "speaker": "SPEAKER_00"},
            {"start": 3.0, "end": 6.0, "speaker": "SPEAKER_01"},
        ],
        "segments": [
            {"segment_index": 0, "part": 1, "start": 0.0, "end": 2.0,
             "speaker_id": "SPEAKER_00", "status": "assigned",
             "candidates": [{"speaker_id": "SPEAKER_00", "coverage": 1.0}]},
            {"segment_index": 1, "part": 2, "start": 2.0, "end": 4.0,
             "speaker_id": None, "status": "mixed",
             "candidates": [{"speaker_id": "SPEAKER_00", "coverage": 0.5},
                            {"speaker_id": "SPEAKER_01", "coverage": 0.5}]},
            {"segment_index": 2, "part": 2, "start": 4.0, "end": 6.0,
             "speaker_id": None, "status": "overlap",
             "candidates": [{"speaker_id": "SPEAKER_01", "coverage": 1.0}]},
        ],
        "policy": {
            "identity_recognition": False,
            "source_transcript_modified": False,
            "text_split": False,
            "dominant_coverage": 0.7,
            "secondary_limit": 0.1,
            "overlap_threshold": 0.1,
        },
    }


def tr(english, spanish):
    return english


def test_read_only_rows_join_speaker_labels_with_original_text():
    snapshot, result = source(), sidecar()
    rows = build_display_rows(snapshot, result, tr)
    assert rows[0]["speaker"] == "Speaker 1 (100%)"
    assert rows[0]["text"] == "Hola, buenos días."
    assert rows[1]["status"] == "Multiple speakers in this segment"
    assert rows[1]["speaker"] == "Speaker 1 50% · Speaker 2 50%"
    assert rows[2]["status"] == "Overlapping speech"
    assert rows[2]["text"] == "Overlapping words."


def test_display_mapping_never_mutates_source_or_sidecar():
    snapshot, result = source(), sidecar()
    before_snapshot, before_result = copy.deepcopy(snapshot), copy.deepcopy(result)
    build_display_rows(snapshot, result, tr)
    assert snapshot == before_snapshot
    assert result == before_result


def test_display_rejects_sidecar_for_another_transcript():
    result = sidecar()
    result["source_transcript_sha256"] = "b" * 64
    with pytest.raises(ValueError, match="does not match"):
        build_display_rows(source(), result, tr)


def test_display_rejects_timeline_mismatch():
    result = sidecar()
    result["segments"][0]["start"] = 0.01
    with pytest.raises(ValueError, match="timeline"):
        build_display_rows(source(), result, tr)


def test_display_does_not_infer_names_or_split_text():
    rows = build_display_rows(source(), sidecar(), tr)
    assert all("Roberto" not in row["speaker"] for row in rows)
    assert rows[0]["text"] == source()["segments"][0]["text"]



def test_native_dialog_is_read_only_and_shows_uncertain_segments():
    from PySide6.QtWidgets import QApplication, QTableWidget
    from desktop.speaker_dialog import SpeakerAnalysisDialog
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    dlg = SpeakerAnalysisDialog(source(), [{
        "id": "DIARIZACION-" + "a" * 24,
        "model": "pyannote/speaker-diarization-community-1",
        "model_revision": "3533c8cf8e369892e6b79ff1bf80f7b0286a54ee",
        "sidecar_sha256": "b" * 64,
        "sidecar": sidecar(),
    }], tr)
    assert dlg.table.rowCount() == 3
    assert dlg.table.columnCount() == 4
    assert dlg.table.item(1, 2).text() == "Multiple speakers in this segment"
    assert dlg.table.item(2, 2).text() == "Overlapping speech"
    assert dlg.table.editTriggers() == QTableWidget.EditTrigger.NoEditTriggers
    dlg.close()
    app.processEvents()


def test_results_button_and_bridge_are_gated_by_verified_sidecars():
    root = Path(__file__).resolve().parents[1]
    html = (root / "ui" / "index.html").read_text(encoding="utf-8")
    js = (root / "ui" / "app.js").read_text(encoding="utf-8")
    bridge = (root / "desktop" / "main.py").read_text(encoding="utf-8")
    assert 'id="speaker-analysis"' in html and "hidden" in html.split('id="speaker-analysis"', 1)[1].split(">", 1)[0]
    assert "analyses.length>0" in js
    assert "load_speaker_sidecar(folder,name)" in bridge
    assert "def openSpeakerAnalysis(self)" in bridge
