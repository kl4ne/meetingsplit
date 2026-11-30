"""Synthetic authenticated batch boundary, cross-fragment ranges and IPC."""
import hashlib
import io
import json
import os
import struct
import uuid

import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows CNG/DPAPI only")
PROJECT = "synthetic-reader"


def batch(tmp_path):
    from qa.bounded_encrypted_media import FragmentSink
    from qa.streaming_encrypted_container import encrypt_stream
    directory = tmp_path / uuid.uuid4().hex
    directory.mkdir()
    project = PROJECT + "-" + directory.name
    pcm = struct.pack("<100h", *range(100))
    sink = FragmentSink(directory, project, frames=30, max_pcm=1000)
    # Deliberately split between sample bytes.
    sink.write(pcm[:17])
    sink.write(pcm[17:])
    manifest = sink.finish()
    with (directory / "manifest.vault").open("xb") as f:
        encrypt_stream(io.BytesIO(json.dumps(manifest).encode()), f, project, "manifest.vault")
    return directory, pcm, manifest


def test_exact_ranges_and_ipc(tmp_path):
    from qa.authenticated_fragment_reader import VerifiedBatch
    from qa.private_inference_ipc import PrivateWorker
    directory, pcm, _ = batch(tmp_path)
    reader = VerifiedBatch(directory, PROJECT)
    assert reader.samples == 100
    assert b"".join(data for _, data in reader.fragments()) == pcm
    with PrivateWorker() as worker:
        for start, end in [(0, 30), (25, 65), (60, 100), (0, 100)]:
            window = reader.read_samples(start, end)
            assert window == pcm[start*2:end*2]
            assert worker.exchange(b"H", window) == hashlib.sha256(window).digest()


@pytest.mark.parametrize("kind", ["missing", "extra", "corrupt", "wrong_project", "manifest", "aggregate", "sequence"])
def test_reject_before_inference(tmp_path, kind):
    from qa.authenticated_fragment_reader import VerifiedBatch
    from qa.streaming_encrypted_container import encrypt_stream
    directory, _, manifest = batch(tmp_path)
    project = PROJECT
    target = directory / "0003.vault"
    if kind == "missing":
        target.unlink()
    elif kind == "extra":
        (directory / "extra.vault").write_bytes(b"unexpected")
    elif kind == "corrupt":
        raw = bytearray(target.read_bytes())
        raw[-1] ^= 1
        target.write_bytes(raw)
    elif kind == "wrong_project":
        project = "other"
    elif kind == "manifest":
        (directory / "manifest.vault").write_bytes(b"invalid")
    else:
        if kind == "aggregate":
            manifest["sha256"] = "0" * 64
        else:
            manifest["fragments"][1]["start_sample"] += 1
        with (directory / "manifest.vault").open("wb") as f:
            encrypt_stream(io.BytesIO(json.dumps(manifest).encode()), f, PROJECT + "-" + directory.name, "manifest.vault")
    with pytest.raises((ValueError, OSError)):
        VerifiedBatch(directory, project)


def test_revalidate_at_use_and_cancel(tmp_path):
    from qa.authenticated_fragment_reader import VerifiedBatch
    directory, _, _ = batch(tmp_path)
    reader = VerifiedBatch(directory, PROJECT)
    target = directory / "0001.vault"
    raw = bytearray(target.read_bytes())
    raw[-1] ^= 1
    target.write_bytes(raw)
    with pytest.raises(ValueError):
        reader.read_samples(25, 40)
    with pytest.raises(ValueError, match="cancelled"):
        VerifiedBatch(directory, PROJECT, cancelled=lambda: True)


def test_invalid_windows(tmp_path):
    from qa.authenticated_fragment_reader import VerifiedBatch
    directory, _, _ = batch(tmp_path)
    reader = VerifiedBatch(directory, PROJECT)
    for start, end in [(-1, 10), (1, 1), (0, 101), (0.5, 10)]:
        with pytest.raises(ValueError):
            reader.read_samples(start, end)
