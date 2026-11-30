"""Pure, conservative alignment of diarization intervals to transcript rows.

This module does not identify people and never mutates the source transcript.
Results are a separate sidecar tied to the exact source transcript hash.
"""
from __future__ import annotations

import math
import re
from collections import defaultdict
from typing import Any, Iterable

_SHA256 = re.compile(r"[0-9a-f]{64}")


def _number(value: Any) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def _validate_transcript(rows: list[dict], duration: float) -> list[dict]:
    if not _number(duration) or duration <= 0:
        raise ValueError("Invalid recording duration")
    if not isinstance(rows, list):
        raise ValueError("Transcript rows must be a list")
    checked = []
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError("Invalid transcript row")
        start, end = row.get("start"), row.get("end")
        part, text = row.get("part"), row.get("text")
        if (not _number(start) or not _number(end) or
                not 0 <= start < end <= duration):
            raise ValueError("Invalid transcript timestamp")
        if type(part) is not int or part <= 0:
            raise ValueError("Invalid transcript part")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Invalid transcript text")
        checked.append({
            "segment_index": index,
            "part": part,
            "start": float(start),
            "end": float(end),
            "text": text,
        })
    return checked


def _validate_turns(turns: Iterable[dict], duration: float) -> list[dict]:
    if not isinstance(turns, (list, tuple)):
        raise ValueError("Speaker turns must be a list")
    checked = []
    for turn in turns:
        if not isinstance(turn, dict):
            raise ValueError("Invalid speaker interval")
        start, end, speaker = turn.get("start"), turn.get("end"), turn.get("speaker")
        if (not _number(start) or not _number(end) or
                not 0 <= start < end <= duration):
            raise ValueError("Invalid speaker interval timestamp")
        if not isinstance(speaker, str) or not speaker.strip() or len(speaker) > 80:
            raise ValueError("Invalid anonymous speaker label")
        checked.append({"start": float(start), "end": float(end), "speaker": speaker})
    return sorted(checked, key=lambda x: (x["start"], x["end"], x["speaker"]))


def _union(intervals: list[tuple[float, float]]) -> list[tuple[float, float]]:
    if not intervals:
        return []
    merged: list[list[float]] = []
    for start, end in sorted(intervals):
        if not merged or start > merged[-1][1]:
            merged.append([start, end])
        else:
            merged[-1][1] = max(merged[-1][1], end)
    return [(start, end) for start, end in merged]


def _clip(intervals: list[tuple[float, float]], start: float, end: float) -> list[tuple[float, float]]:
    return [(max(a, start), min(b, end)) for a, b in intervals if a < end and b > start]


def _intersection_seconds(
    left: list[tuple[float, float]], right: list[tuple[float, float]]
) -> float:
    i = j = 0
    total = 0.0
    while i < len(left) and j < len(right):
        start = max(left[i][0], right[j][0])
        end = min(left[i][1], right[j][1])
        if end > start:
            total += end - start
        if left[i][1] <= right[j][1]:
            i += 1
        else:
            j += 1
    return total


def _covered_seconds(intervals: list[tuple[float, float]], start: float, end: float) -> float:
    return sum(b - a for a, b in _union(_clip(intervals, start, end)))


def align_speakers(
    transcript_rows: list[dict],
    speaker_turns: list[dict],
    *,
    duration: float,
    source_transcript_sha256: str,
    model: str,
    model_revision: str,
    dominant_coverage: float = 0.70,
    secondary_limit: float = 0.10,
    overlap_threshold: float = 0.10,
) -> dict:
    """Create a sidecar; never split transcript text or alter original rows.

    A row is assigned only when one speaker covers >=70% of it and every
    other speaker covers <=10%. Simultaneous speech is "overlap"; rows
    spanning multiple sequential speakers are "mixed"; gaps stay unassigned.
    """
    if not isinstance(source_transcript_sha256, str) or not _SHA256.fullmatch(source_transcript_sha256):
        raise ValueError("Invalid source transcript SHA-256")
    if not isinstance(model, str) or not model.strip() or len(model) > 160:
        raise ValueError("Invalid model identity")
    if not isinstance(model_revision, str) or not model_revision.strip() or len(model_revision) > 80:
        raise ValueError("Invalid model revision")
    for value, name in ((dominant_coverage, "dominant coverage"),
                        (secondary_limit, "secondary limit"),
                        (overlap_threshold, "overlap threshold")):
        if not _number(value) or not 0 <= value <= 1:
            raise ValueError("Invalid " + name)
    if dominant_coverage <= 0 or secondary_limit >= dominant_coverage or overlap_threshold <= 0:
        raise ValueError("Inconsistent assignment thresholds")

    rows = _validate_transcript(transcript_rows, duration)
    turns = _validate_turns(speaker_turns, duration)

    by_speaker: dict[str, list[tuple[float, float]]] = defaultdict(list)
    for turn in turns:
        by_speaker[turn["speaker"]].append((turn["start"], turn["end"]))
    by_speaker = {speaker: _union(intervals) for speaker, intervals in by_speaker.items()}

    first_seen = {}
    for turn in turns:
        first_seen.setdefault(turn["speaker"], turn["start"])
    ordered_speakers = sorted(by_speaker, key=lambda s: (first_seen[s], s))
    sidecar_segments = []

    for row in rows:
        start, end = row["start"], row["end"]
        span = end - start
        clipped = {speaker: _clip(intervals, start, end) for speaker, intervals in by_speaker.items()}
        coverage = {
            speaker: sum(b - a for a, b in intervals) / span
            for speaker, intervals in clipped.items()
        }
        ranked = sorted(coverage.items(), key=lambda item: (-item[1], item[0]))
        candidates = [
            {"speaker_id": speaker, "coverage": round(value, 6)}
            for speaker, value in ranked if value > 0
        ]

        simultaneous = False
        active_speakers = [speaker for speaker, value in ranked if value > 0]
        for i, left_speaker in enumerate(active_speakers):
            for right_speaker in active_speakers[i + 1:]:
                overlap = _intersection_seconds(clipped[left_speaker], clipped[right_speaker])
                if overlap / span >= overlap_threshold:
                    simultaneous = True
                    break
            if simultaneous:
                break

        speaker_id = None
        if not ranked or ranked[0][1] <= 0:
            status = "unassigned"
        elif simultaneous:
            status = "overlap"
        elif (ranked[0][1] >= dominant_coverage and
              all(value <= secondary_limit for _, value in ranked[1:])):
            status = "assigned"
            speaker_id = ranked[0][0]
        elif len([value for _, value in ranked if value > 0]) >= 2:
            status = "mixed"
        else:
            status = "uncertain"

        sidecar_segments.append({
            "segment_index": row["segment_index"],
            "part": row["part"],
            "start": row["start"],
            "end": row["end"],
            "speaker_id": speaker_id,
            "status": status,
            "candidates": candidates,
        })

    return {
        "schema": 1,
        "source_transcript_sha256": source_transcript_sha256,
        "model": model,
        "model_revision": model_revision,
        "duration": float(duration),
        "speaker_ids": [
            {"speaker_id": speaker, "first_seen": first_seen[speaker]}
            for speaker in ordered_speakers
        ],
        "speaker_turns": turns,
        "segments": sidecar_segments,
        "policy": {
            "identity_recognition": False,
            "source_transcript_modified": False,
            "text_split": False,
            "dominant_coverage": dominant_coverage,
            "secondary_limit": secondary_limit,
            "overlap_threshold": overlap_threshold,
        },
    }
