import copy
import pytest

from engine.speaker_alignment import align_speakers

HASH = "a" * 64
MODEL = "pyannote/speaker-diarization-community-1"
REVISION = "3533c8cf8e369892e6b79ff1bf80f7b0286a54ee"


def row(start, end, text="hello", part=1):
    return {"start": start, "end": end, "text": text, "part": part}


def turn(start, end, speaker):
    return {"start": start, "end": end, "speaker": speaker}


def align(rows, turns, duration=10):
    return align_speakers(rows, turns, duration=duration,
                          source_transcript_sha256=HASH,
                          model=MODEL, model_revision=REVISION)


def test_single_speaker_dominates_row():
    result = align([row(0, 4)], [turn(0, 3.8, "SPEAKER_00")], 4)
    assert result["segments"][0]["status"] == "assigned"
    assert result["segments"][0]["speaker_id"] == "SPEAKER_00"


def test_two_sequential_speakers_are_mixed_not_guessed():
    result = align([row(0, 10)], [turn(0, 5, "A"), turn(5, 10, "B")])
    assert result["segments"][0]["status"] == "mixed"
    assert result["segments"][0]["speaker_id"] is None
    assert [x["speaker_id"] for x in result["segments"][0]["candidates"]] == ["A", "B"]


def test_simultaneous_speech_is_overlap():
    result = align([row(0, 10)], [turn(0, 8, "A"), turn(6, 10, "B")])
    assert result["segments"][0]["status"] == "overlap"
    assert result["segments"][0]["speaker_id"] is None


def test_no_turn_is_unassigned():
    result = align([row(2, 4)], [])
    assert result["segments"][0]["status"] == "unassigned"


def test_low_confidence_single_speaker_is_uncertain():
    result = align([row(0, 10)], [turn(0, 5, "A")])
    assert result["segments"][0]["status"] == "uncertain"


def test_duplicate_same_speaker_intervals_are_unioned():
    result = align([row(0, 10)], [turn(0, 6, "A"), turn(4, 10, "A")])
    assert result["segments"][0]["status"] == "assigned"
    assert result["segments"][0]["candidates"] == [{"speaker_id": "A", "coverage": 1.0}]


def test_original_rows_and_turns_are_not_mutated():
    rows = [row(0, 4)]
    turns = [turn(0, 4, "A")]
    rows_before, turns_before = copy.deepcopy(rows), copy.deepcopy(turns)
    align(rows, turns, 4)
    assert rows == rows_before
    assert turns == turns_before


@pytest.mark.parametrize("bad", [
    [row(-1, 2)], [row(0, 11)], [row(2, 2)],
    [{"start": 0, "end": 1, "part": 1}],
    [{"start": 0, "end": 1, "text": "x", "part": True}],
])
def test_invalid_transcript_rows_rejected(bad):
    with pytest.raises(ValueError):
        align(bad, [], 10)


@pytest.mark.parametrize("bad", [
    [turn(-1, 2, "A")], [turn(0, 11, "A")], [turn(2, 2, "A")],
    [turn(0, 1, "")], [{"start": 0, "end": 1, "speaker": 12}],
])
def test_invalid_speaker_turns_rejected(bad):
    with pytest.raises(ValueError):
        align([row(0, 1)], bad, 10)


def test_cross_part_rows_keep_original_offsets_and_part_numbers():
    rows = [row(10, 12, part=1), row(12, 14, part=2)]
    result = align(rows, [turn(10, 12, "A"), turn(12, 14, "B")], 20)
    assert [(x["start"], x["end"], x["part"]) for x in result["segments"]] == [
        (10.0, 12.0, 1), (12.0, 14.0, 2)]
    assert [x["speaker_id"] for x in result["segments"]] == ["A", "B"]


def test_speaker_ids_are_ordered_by_first_occurrence():
    result = align([row(0, 2)], [turn(5, 6, "B"), turn(0, 1, "A")])
    assert [x["speaker_id"] for x in result["speaker_ids"]] == ["A", "B"]


def test_overlapping_intervals_same_speaker_do_not_double_count():
    result = align([row(0, 10)], [turn(0, 7, "A"), turn(2, 9, "A")])
    assert result["segments"][0]["candidates"] == [{"speaker_id": "A", "coverage": 0.9}]


def test_thresholds_reject_inconsistent_values():
    with pytest.raises(ValueError):
        align_speakers([row(0, 1)], [], duration=10, source_transcript_sha256=HASH,
                       model="m", model_revision="r", dominant_coverage=.2, secondary_limit=.3)
    with pytest.raises(ValueError):
        align_speakers([row(0, 1)], [], duration=10, source_transcript_sha256=HASH,
                       model="m", model_revision="r", overlap_threshold=0)


def test_sidecar_is_bound_to_source_hash_and_never_contains_transcript_text():
    result = align([row(0, 2, "secret transcript words")], [turn(0, 2, "SPEAKER_00")], 2)
    assert result["source_transcript_sha256"] == HASH
    assert "secret transcript words" not in repr(result)
    assert result["policy"]["source_transcript_modified"] is False
    assert result["policy"]["identity_recognition"] is False
    assert result["policy"]["text_split"] is False


@pytest.mark.parametrize("bad_hash", ["", "A" * 64, "g" * 64, None])
def test_invalid_source_hash_rejected(bad_hash):
    with pytest.raises(ValueError):
        align_speakers([row(0, 1)], [], duration=10, source_transcript_sha256=bad_hash,
                       model="m", model_revision="r")


def test_exact_transcript_boundary_does_not_create_overlap():
    result = align([row(0, 10)], [turn(0, 5, "A"), turn(5, 10, "B")])
    assert result["segments"][0]["status"] == "mixed"
