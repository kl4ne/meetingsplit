"""Only synthetic messages. No owner data or production inference."""
import hashlib
import io
import os
import subprocess
import sys
import time
import threading

import pytest

from qa.private_inference_ipc import (
    PrivateWorker, IPCFailure, IPCCancelled, MAX_PAYLOAD,
    HEADER, MAGIC, REQUEST, read_frame, write_frame,
)


def test_framing_roundtrip_and_eof():
    stream = io.BytesIO()
    write_frame(stream, REQUEST, 1, b"synthetic")
    stream.seek(0)
    assert read_frame(stream) == (REQUEST, 1, b"synthetic")
    assert read_frame(stream, eof=True) is None


@pytest.mark.parametrize("header", [
    b"bad", HEADER.pack(b"NOPE", REQUEST, 1, 0),
    HEADER.pack(MAGIC, 99, 1, 0), HEADER.pack(MAGIC, REQUEST, 0, 0),
    HEADER.pack(MAGIC, REQUEST, 1, MAX_PAYLOAD + 1),
    HEADER.pack(MAGIC, REQUEST, 1, 9) + b"short",
])
def test_malformed_frames(header):
    with pytest.raises(IPCFailure):
        read_frame(io.BytesIO(header))


def test_persistent_worker_large_payload():
    with PrivateWorker() as worker:
        pid = worker.process.pid
        data = b"synthetic-private-waveform" * 100000
        assert worker.exchange(b"E", data) == data
        assert worker.exchange(b"H", data) == hashlib.sha256(data).digest()
        assert worker.exchange(b"E") == b""
        assert worker.process.pid == pid
    assert worker.process.poll() is not None


@pytest.mark.parametrize("op", [b"D", b"I", b"O", b"T", b"?"])
def test_protocol_failure_discards_worker(op):
    with PrivateWorker() as worker:
        with pytest.raises(IPCFailure):
            worker.exchange(op)
        assert worker.process.poll() is not None
        with pytest.raises(IPCFailure):
            worker.exchange(b"E", b"must not reuse")


def test_timeout():
    with PrivateWorker() as worker:
        with pytest.raises(IPCFailure, match="deadline"):
            worker.exchange(b"S", timeout=0.2)
        assert worker.process.poll() is not None


def test_cancel_before_and_during():
    with PrivateWorker() as worker:
        with pytest.raises(IPCCancelled):
            worker.exchange(b"E", cancelled=lambda: True)
        assert worker.process.poll() is not None
    with PrivateWorker() as worker:
        start = time.monotonic()
        with pytest.raises(IPCCancelled):
            worker.exchange(b"S", cancelled=lambda: time.monotonic() - start > 0.2)
        assert worker.process.poll() is not None


def test_diagnostics_discard_and_no_files(tmp_path, monkeypatch):
    # Redirect temp environment, not cwd (module import needs repository root).
    for name in ("TMP", "TEMP", "TMPDIR"):
        monkeypatch.setenv(name, str(tmp_path))
    with PrivateWorker() as worker:
        assert worker.exchange(b"G") == b"ok"
        assert worker.exchange(b"E", b"SYNTHETIC_PRIVATE_SENTINEL") == b"SYNTHETIC_PRIVATE_SENTINEL"
    assert not list(tmp_path.iterdir())


def test_bound_rejection_no_worker_damage():
    with PrivateWorker() as worker:
        with pytest.raises(ValueError):
            worker.exchange(b"E", b"x" * MAX_PAYLOAD)
        assert worker.exchange(b"E", b"ok") == b"ok"


def test_concurrent_exchange_rejected():
    with PrivateWorker() as worker:
        entered = threading.Event()
        failures = []
        def blocked():
            try:
                def cancel():
                    entered.set()
                    return False
                worker.exchange(b"S", timeout=0.5, cancelled=cancel)
            except IPCFailure as exc:
                failures.append(exc)
        thread = threading.Thread(target=blocked)
        thread.start()
        assert entered.wait(5)
        with pytest.raises(IPCFailure, match="Concurrent"):
            worker.exchange(b"E")
        thread.join(10)
        assert not thread.is_alive()
        assert len(failures) == 1
