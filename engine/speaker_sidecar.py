"""Immutable, transcript-bound storage for optional speaker diarization sidecars.

Speaker data is stored separately from source audio, transcript checkpoints,
manual revisions and the existing archive allowlist.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import tempfile
from pathlib import Path

from .job import _job_lock, _project_folder, _write_json
from .transcript_editor import load_editor_snapshot

SIDECAR_FILE = "SPEAKER_ALIGNMENT.json"
RECEIPT_FILE = "SPEAKER_ALIGNMENT_RECEIPT.json"
DIRECTORY_PATTERN = re.compile(r"DIARIZACION-[0-9a-f]{24}")
SHA256_PATTERN = re.compile(r"[0-9a-f]{64}")
STATUSES = frozenset(("assigned", "mixed", "overlap", "uncertain", "unassigned"))


def _sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _read_json(path: Path, *, max_bytes: int = 16 * 1024 * 1024) -> tuple[dict, str]:
    if path.is_symlink() or not path.is_file():
        raise ValueError("Missing or unsafe speaker sidecar file")
    raw = path.read_bytes()
    if len(raw) > max_bytes:
        raise ValueError("Speaker sidecar exceeds size limit")

    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate JSON key in speaker sidecar")
            result[key] = value
        return result

    data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    if not isinstance(data, dict):
        raise ValueError("Speaker sidecar JSON must be an object")
    return data, _sha256_bytes(raw)


def _finite(value) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def _validate_sidecar(sidecar: dict, snapshot: dict) -> None:
    required = {
        "schema", "source_transcript_sha256", "model", "model_revision",
        "duration", "speaker_ids", "speaker_turns", "segments", "policy",
    }
    if not isinstance(sidecar, dict) or set(sidecar) != required:
        raise ValueError("Invalid speaker sidecar fields")
    if sidecar["schema"] != 1:
        raise ValueError("Unsupported speaker sidecar schema")
    source_hash = snapshot.get("source_transcript_sha256")
    if (not isinstance(source_hash, str) or not SHA256_PATTERN.fullmatch(source_hash)
            or sidecar["source_transcript_sha256"] != source_hash):
        raise ValueError("Speaker sidecar belongs to a different transcript")
    model = sidecar["model"]
    revision = sidecar["model_revision"]
    if not isinstance(model, str) or not model.strip() or len(model) > 160:
        raise ValueError("Invalid speaker model identity")
    if not isinstance(revision, str) or not revision.strip() or len(revision) > 80:
        raise ValueError("Invalid speaker model revision")
    duration = sidecar["duration"]
    if not _finite(duration) or duration <= 0:
        raise ValueError("Invalid speaker recording duration")

    source_rows = snapshot.get("segments")
    segments = sidecar["segments"]
    if not isinstance(source_rows, list) or not isinstance(segments, list) or len(segments) != len(source_rows):
        raise ValueError("Speaker sidecar segment count differs from transcript")

    speaker_ids = sidecar["speaker_ids"]
    if not isinstance(speaker_ids, list):
        raise ValueError("Invalid speaker ID list")
    known = set()
    for item in speaker_ids:
        if not isinstance(item, dict) or set(item) != {"speaker_id", "first_seen"}:
            raise ValueError("Invalid speaker ID entry")
        speaker = item["speaker_id"]
        first_seen = item["first_seen"]
        if not isinstance(speaker, str) or not speaker.strip() or len(speaker) > 80 or speaker in known:
            raise ValueError("Invalid or duplicate anonymous speaker ID")
        if not _finite(first_seen) or not 0 <= first_seen <= duration:
            raise ValueError("Invalid speaker first-seen timestamp")
        known.add(speaker)

    turns = sidecar["speaker_turns"]
    if not isinstance(turns, list):
        raise ValueError("Invalid speaker turns")
    for turn in turns:
        if not isinstance(turn, dict) or set(turn) != {"start", "end", "speaker"}:
            raise ValueError("Invalid speaker turn fields")
        if (not _finite(turn["start"]) or not _finite(turn["end"])
                or not 0 <= turn["start"] < turn["end"] <= duration):
            raise ValueError("Invalid speaker turn timestamps")
        if turn["speaker"] not in known:
            raise ValueError("Speaker turn references an unknown ID")

    for index, (segment, source) in enumerate(zip(segments, source_rows)):
        expected_fields = {"segment_index", "part", "start", "end", "speaker_id", "status", "candidates"}
        if not isinstance(segment, dict) or set(segment) != expected_fields:
            raise ValueError("Invalid aligned transcript segment fields")
        if (segment["segment_index"] != index or segment["part"] != source["part"]
                or float(segment["start"]) != float(source["start"])
                or float(segment["end"]) != float(source["end"])):
            raise ValueError("Speaker sidecar changed the original transcript timeline")
        if "text" in segment:
            raise ValueError("Speaker sidecar must not duplicate transcript text")
        status = segment["status"]
        speaker = segment["speaker_id"]
        if status not in STATUSES:
            raise ValueError("Invalid speaker assignment status")
        if status == "assigned":
            if speaker not in known:
                raise ValueError("Assigned segment references an unknown speaker")
        elif speaker is not None:
            raise ValueError("Uncertain or mixed segment cannot force a speaker ID")
        candidates = segment["candidates"]
        if not isinstance(candidates, list):
            raise ValueError("Invalid speaker candidate list")
        seen_candidates = set()
        for candidate in candidates:
            if not isinstance(candidate, dict) or set(candidate) != {"speaker_id", "coverage"}:
                raise ValueError("Invalid speaker candidate")
            candidate_id, coverage = candidate["speaker_id"], candidate["coverage"]
            if candidate_id not in known or candidate_id in seen_candidates:
                raise ValueError("Unknown or duplicate speaker candidate")
            if not _finite(coverage) or not 0 < coverage <= 1:
                raise ValueError("Invalid speaker coverage")
            seen_candidates.add(candidate_id)

    policy = sidecar["policy"]
    if not isinstance(policy, dict):
        raise ValueError("Invalid speaker sidecar policy")
    if (policy.get("identity_recognition") is not False
            or policy.get("source_transcript_modified") is not False
            or policy.get("text_split") is not False):
        raise ValueError("Speaker sidecar violates the conservative alignment policy")


def _sidecar_key(sidecar: dict) -> str:
    canonical = json.dumps(sidecar, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return _sha256_bytes(canonical)[:24]


def list_speaker_sidecars(folder) -> list[str]:
    folder = Path(folder)
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("Unsafe meeting folder")
    found = []
    for path in folder.iterdir():
        if DIRECTORY_PATTERN.fullmatch(path.name) and path.is_dir() and not path.is_symlink():
            found.append(path.name)
    return sorted(found, key=lambda name: ((folder / name).stat().st_mtime_ns, name), reverse=True)


def save_speaker_sidecar(folder, sidecar: dict, expected_transcript_sha256: str) -> Path:
    """Save a new immutable sidecar; never overwrite source evidence or a prior result."""
    folder = Path(folder)
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("Unsafe meeting folder")
    folder = _project_folder(folder, folder.parent)
    with _job_lock(folder):
        snapshot = load_editor_snapshot(folder)
        if snapshot["source_transcript_sha256"] != expected_transcript_sha256:
            raise ValueError("Transcript changed; rerun or realign speaker analysis")
        _validate_sidecar(sidecar, snapshot)
        canonical = json.dumps(sidecar, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        key = _sha256_bytes(canonical)[:24]
        target = folder / ("DIARIZACION-" + key)
        if target.exists() or target.is_symlink():
            existing = load_speaker_sidecar(folder, target.name)
            if existing["sidecar"] != sidecar:
                raise ValueError("Existing speaker sidecar differs; refusing to overwrite")
            return target

        with tempfile.TemporaryDirectory(prefix=".speaker-sidecar-", dir=folder) as temporary:
            staged = Path(temporary) / "ready"
            staged.mkdir()
            _write_json(staged / SIDECAR_FILE, sidecar)
            sidecar_hash = _sha256_bytes((staged / SIDECAR_FILE).read_bytes())
            _write_json(staged / RECEIPT_FILE, {
                "schema": 1,
                "sidecar_sha256": sidecar_hash,
                "source_transcript_sha256": expected_transcript_sha256,
                "model": sidecar["model"],
                "model_revision": sidecar["model_revision"],
            })
            current = load_editor_snapshot(folder)
            if current["source_transcript_sha256"] != expected_transcript_sha256:
                raise ValueError("Original transcript changed while saving speaker sidecar")
            if target.exists() or target.is_symlink():
                raise FileExistsError("Speaker sidecar destination already exists")
            staged.rename(target)
        return target


def load_speaker_sidecar(folder, sidecar_id: str) -> dict:
    """Read and verify an immutable sidecar against the current original transcript."""
    folder = Path(folder)
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("Unsafe meeting folder")
    if not isinstance(sidecar_id, str) or not DIRECTORY_PATTERN.fullmatch(sidecar_id):
        raise ValueError("Invalid speaker sidecar identifier")
    directory = folder / sidecar_id
    if (directory.is_symlink() or not directory.is_dir()
            or directory.resolve().parent != folder.resolve()):
        raise ValueError("Unsafe or missing speaker sidecar directory")
    entries = {path.name for path in directory.iterdir()}
    if entries != {SIDECAR_FILE, RECEIPT_FILE}:
        raise ValueError("Unexpected speaker sidecar directory contents")
    sidecar, digest = _read_json(directory / SIDECAR_FILE)
    receipt, _ = _read_json(directory / RECEIPT_FILE, max_bytes=64 * 1024)
    if (set(receipt) != {"schema", "sidecar_sha256", "source_transcript_sha256", "model", "model_revision"}
            or receipt.get("schema") != 1 or receipt.get("sidecar_sha256") != digest):
        raise ValueError("Speaker sidecar receipt integrity failed")
    snapshot = load_editor_snapshot(folder)
    if receipt.get("source_transcript_sha256") != snapshot["source_transcript_sha256"]:
        raise ValueError("Speaker sidecar is stale for the current transcript")
    _validate_sidecar(sidecar, snapshot)
    if (receipt.get("model") != sidecar["model"]
            or receipt.get("model_revision") != sidecar["model_revision"]
            or _sidecar_key(sidecar)[:24] != sidecar_id.removeprefix("DIARIZACION-")):
        raise ValueError("Speaker sidecar identity receipt mismatch")
    return {"sidecar": sidecar, "sidecar_sha256": digest, "receipt": receipt}
