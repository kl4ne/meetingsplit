"""QA-only authenticated batch reader. All verification precedes inference.

Reads one fragment at a time; verifies manifest, sequence, receipts and aggregate
hash before allowing any result. Revalidates every fragment at use. Trusted
immutable local batch directory; no hostile concurrent filesystem race proof.
"""
from __future__ import annotations
import hashlib
import io
import json
from pathlib import Path
import re

from qa.bounded_encrypted_media import (
    SAMPLE_RATE, FRAME_BYTES, MAX_FRAGMENT, MAX_PCM, MAX_FRAGMENTS,
    _regular, _directory,
)
from qa.streaming_encrypted_container import decrypt_stream

MAX_MANIFEST = 256 * 1024
HEX = re.compile(r"[0-9a-f]{64}")
BATCH = re.compile(r"[0-9a-f]{32}")


class BatchError(ValueError):
    pass


class VerifiedBatch:
    def __init__(self, directory, project, *, cancelled=None):
        self.directory = Path(directory)
        _directory(self.directory)
        if not BATCH.fullmatch(self.directory.name):
            raise BatchError("Invalid batch ID")
        self.project = project + "-" + self.directory.name
        self.cancelled = cancelled
        raw, _ = self._read("manifest.vault", MAX_MANIFEST)
        manifest = json.loads(raw)
        if (not isinstance(manifest, dict) or set(manifest) != {"schema", "sample_rate", "channels", "samples", "sha256", "fragments"}
                or type(manifest["schema"]) is not int or manifest["schema"] != 1
                or type(manifest["sample_rate"]) is not int or manifest["sample_rate"] != SAMPLE_RATE
                or type(manifest["channels"]) is not int or manifest["channels"] != 1
                or type(manifest["samples"]) is not int or not 0 < manifest["samples"] * FRAME_BYTES <= MAX_PCM
                or not isinstance(manifest["sha256"], str) or not HEX.fullmatch(manifest["sha256"])):
            raise BatchError("Invalid batch manifest")
        entries = manifest["fragments"]
        if not isinstance(entries, list) or not 1 <= len(entries) <= MAX_FRAGMENTS:
            raise BatchError("Invalid fragment count")
        cursor = 0
        for index, entry in enumerate(entries):
            if (not isinstance(entry, dict) or set(entry) != {"name", "start_sample", "samples", "sha256"}
                    or entry["name"] != f"{index:04d}.vault"
                    or type(entry["start_sample"]) is not int or entry["start_sample"] != cursor
                    or type(entry["samples"]) is not int or not 0 < entry["samples"] * FRAME_BYTES <= MAX_FRAGMENT
                    or not isinstance(entry["sha256"], str) or not HEX.fullmatch(entry["sha256"])):
                raise BatchError("Invalid fragment sequence")
            cursor += entry["samples"]
        if cursor != manifest["samples"]:
            raise BatchError("Invalid total samples")
        expected = {"manifest.vault", *(entry["name"] for entry in entries)}
        if {path.name for path in self.directory.iterdir()} != expected:
            raise BatchError("Unexpected or missing batch object")
        self._manifest = manifest
        self.samples = cursor
        self._verify_all()

    def _check_cancelled(self):
        if self.cancelled is not None and self.cancelled():
            raise BatchError("Batch cancelled")

    def _read(self, name, limit):
        self._check_cancelled()
        path = self.directory / name
        if _regular(path).st_size > limit + 128 * 1024:
            raise BatchError("Ciphertext exceeds QA bound")
        output = io.BytesIO()
        with path.open("rb") as source:
            receipt = decrypt_stream(source, output, self.project, name, max_total_bytes=limit)
        self._check_cancelled()
        return output.getvalue(), receipt

    def _fragment(self, entry):
        data, receipt = self._read(entry["name"], entry["samples"] * FRAME_BYTES)
        if len(data) != entry["samples"] * FRAME_BYTES or receipt["sha256"] != entry["sha256"]:
            raise BatchError("Fragment receipt mismatch")
        return data

    def _verify_all(self):
        digest = hashlib.sha256()
        for entry in self._manifest["fragments"]:
            digest.update(self._fragment(entry))
        if digest.hexdigest() != self._manifest["sha256"]:
            raise BatchError("Aggregate PCM digest mismatch")

    def fragments(self):
        for entry in self._manifest["fragments"]:
            yield entry["start_sample"], self._fragment(entry)

    def read_samples(self, start, end):
        """Bounded exact window, including ranges crossing fragment boundaries."""
        if (type(start) is not int or type(end) is not int or not 0 <= start < end <= self.samples
                or (end - start) * FRAME_BYTES > MAX_FRAGMENT):
            raise BatchError("Window outside bounded sample range")
        output = bytearray()
        for entry in self._manifest["fragments"]:
            left, right = entry["start_sample"], entry["start_sample"] + entry["samples"]
            if right <= start:
                continue
            if left >= end:
                break
            data = self._fragment(entry)
            output.extend(data[(max(start, left)-left)*FRAME_BYTES:(min(end, right)-left)*FRAME_BYTES])
        if len(output) != (end - start) * FRAME_BYTES:
            raise BatchError("Incomplete sample window")
        return bytes(output)
