"""QA-only bounded sequential FFmpeg decode to encrypted PCM fragments.

All staging is ciphertext. No fragment becomes authoritative before input
footer authentication and successful FFmpeg exit. Trusted local test directory.
Not a production clip planner, playback interface or power-loss durability proof.
"""
from __future__ import annotations

import hashlib
import io
import json
import math
import os
from pathlib import Path
import queue
import stat
import subprocess
import tempfile
import threading
import time
import uuid

from qa.streaming_encrypted_container import encrypt_stream, decrypt_stream
from qa.verified_audio_pipe import PipeFailure, PipeCancelled

SAMPLE_RATE = 16000
FRAME_BYTES = 2
MAX_FRAGMENT = 60 * SAMPLE_RATE * FRAME_BYTES
MAX_PCM = 256 * 1024 * 1024
MAX_INPUT = 256 * 1024 * 1024
MAX_FRAGMENTS = 512


def _regular(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or getattr(info, "st_file_attributes", 0) & 1024:
        raise ValueError("Expected private regular file")
    return info


def _directory(path):
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & 1024:
        raise ValueError("Expected private directory")


class FragmentSink:
    def __init__(self, stage, project, *, frames, max_pcm):
        self.stage = stage
        self.project = project
        self.limit = frames * FRAME_BYTES
        self.max_pcm = max_pcm
        self.pending = bytearray()
        self.receipts = []
        self.total = 0
        self.digest = hashlib.sha256()

    def _seal(self):
        if not self.pending or len(self.pending) % FRAME_BYTES:
            raise PipeFailure("Incomplete PCM sample")
        if len(self.receipts) >= MAX_FRAGMENTS:
            raise PipeFailure("Fragment count limit")
        index = len(self.receipts)
        name = f"{index:04d}.vault"
        data = bytes(self.pending)
        with (self.stage / name).open("xb") as output:
            receipt = encrypt_stream(io.BytesIO(data), output, self.project, name)
            output.flush()
            os.fsync(output.fileno())
        verified = io.BytesIO()
        with (self.stage / name).open("rb") as source:
            actual = decrypt_stream(source, verified, self.project, name, max_total_bytes=self.limit)
        if actual != receipt or verified.getvalue() != data:
            raise PipeFailure("Fragment verification failed")
        start = (self.total - len(self.pending)) // FRAME_BYTES
        self.receipts.append({"name": name, "start_sample": start, "samples": len(data) // FRAME_BYTES, "sha256": receipt["sha256"]})
        self.pending.clear()

    def write(self, data):
        if self.total + len(data) > self.max_pcm:
            raise PipeFailure("PCM limit exceeded")
        view = memoryview(data)
        while view:
            n = min(len(view), self.limit - len(self.pending))
            chunk = view[:n]
            self.pending.extend(chunk)
            self.total += n
            self.digest.update(chunk)
            view = view[n:]
            if len(self.pending) == self.limit:
                self._seal()

    def finish(self):
        if not self.total or self.total % FRAME_BYTES:
            raise PipeFailure("Empty or unaligned PCM")
        if self.pending:
            self._seal()
        return {"schema": 1, "sample_rate": SAMPLE_RATE, "channels": 1,
                "samples": self.total // FRAME_BYTES, "sha256": self.digest.hexdigest(),
                "fragments": self.receipts}


def decode_fragments(source, root, ffmpeg, project, relative_path, *,
                     fragment_frames=60 * SAMPLE_RATE, max_pcm=MAX_PCM,
                     max_input=MAX_INPUT, timeout=120.0, cancelled=None):
    """Return a new immutable synthetic batch directory only after validation."""
    if (type(fragment_frames) is not int or not 1 <= fragment_frames <= MAX_FRAGMENT // FRAME_BYTES
            or type(max_pcm) is not int or not 2 <= max_pcm <= MAX_PCM
            or type(max_input) is not int or not 1 <= max_input <= MAX_INPUT
            or not math.isfinite(timeout) or not 0 < timeout <= 180):
        raise ValueError("Invalid fragment bounds")
    source, root = Path(source), Path(root)
    _directory(root)
    if _regular(source).st_size > max_input:
        raise ValueError("Encrypted input file exceeds bound")
    if cancelled is not None and cancelled():
        raise PipeCancelled("Cancelled before launch")
    batch = uuid.uuid4().hex
    bound_project = project + "-" + batch
    destination = root / batch
    with tempfile.TemporaryDirectory(prefix=".media-cipher-", dir=root) as directory:
        stage = Path(directory)
        sink = FragmentSink(stage, bound_project, frames=fragment_frames, max_pcm=max_pcm)
        errors = queue.Queue()
        authenticated = threading.Event()
        stop = threading.Event()
        process = subprocess.Popen([
            str(ffmpeg), "-hide_banner", "-nostdin", "-loglevel", "error",
            "-i", "pipe:0", "-map", "0:a:0", "-vn", "-ar", str(SAMPLE_RATE),
            "-ac", "1", "-f", "s16le", "-acodec", "pcm_s16le", "pipe:1",
        ], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            bufsize=0, shell=False, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

        def feed():
            try:
                with source.open("rb") as stream:
                    decrypt_stream(stream, process.stdin, project, relative_path, max_total_bytes=max_input)
                authenticated.set()
            except Exception:
                errors.put("Input authentication or feed failed")
            finally:
                try:
                    process.stdin.close()
                except OSError:
                    pass

        def drain():
            try:
                while not stop.is_set():
                    data = process.stdout.read(65536)
                    if not data:
                        return
                    sink.write(data)
            except Exception:
                errors.put("PCM decode or staging failed")

        threads = [threading.Thread(target=fn, daemon=True) for fn in (feed, drain)]
        started = []
        deadline = time.monotonic() + timeout
        try:
            for thread in threads:
                thread.start()
                started.append(thread)
            while True:
                if cancelled is not None and cancelled():
                    raise PipeCancelled("Cancelled during decode")
                if not errors.empty():
                    raise PipeFailure(errors.get_nowait())
                if time.monotonic() >= deadline:
                    raise PipeFailure("Decode timed out")
                if process.poll() is not None and not any(t.is_alive() for t in started):
                    break
                time.sleep(0.01)
            if not authenticated.is_set() or process.returncode != 0 or not errors.empty():
                raise PipeFailure("Decode did not fully authenticate and exit")
            manifest = sink.finish()
            raw = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("ascii")
            with (stage / "manifest.vault").open("xb") as output:
                expected = encrypt_stream(io.BytesIO(raw), output, bound_project, "manifest.vault")
                output.flush()
                os.fsync(output.fileno())
            verified = io.BytesIO()
            with (stage / "manifest.vault").open("rb") as stream:
                actual = decrypt_stream(stream, verified, bound_project, "manifest.vault", max_total_bytes=len(raw))
            if actual != expected or verified.getvalue() != raw:
                raise PipeFailure("Manifest verification failed")
            if cancelled is not None and cancelled():
                raise PipeCancelled("Cancelled before publication")
            if time.monotonic() >= deadline:
                raise PipeFailure("Decode timed out before publication")
            # Windows rename refuses overwrite; destination is a fresh opaque ID.
            stage.rename(destination)
            return destination
        finally:
            stop.set()
            if process.poll() is None:
                process.kill()
            process.wait(timeout=5)
            for thread in started:
                thread.join(timeout=5)
            if not threads[0].is_alive():
                process.stdin.close()
            if not threads[1].is_alive():
                process.stdout.close()
            if any(t.is_alive() for t in started):
                raise PipeFailure("Pipe worker did not terminate")
