"""Synthetic-only actual FFmpeg tests; no plaintext audio file."""
import hashlib
import io
import json
import os
from pathlib import Path
import struct
import subprocess
import wave

import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows CNG/DPAPI only")
PROJECT = "synthetic-fragment-qa"
RELATIVE = "audio/source.flac"


def ffmpeg():
    exe = Path(__file__).resolve().parents[1] / "bin" / "ffmpeg.exe"
    if not exe.is_file():
        pytest.skip("Pinned FFmpeg QA tool absent")
    return exe


def source(tmp_path, seconds=140):
    from qa.streaming_encrypted_container import encrypt_stream
    # Repeated deterministic, non-silent waveform; generated in RAM.
    period = struct.pack("<" + "h" * 160, *(i * 180 - 14000 for i in range(160)))
    pcm = period * (seconds * 100)
    wav = io.BytesIO()
    with wave.open(wav, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(16000)
        out.writeframes(pcm)
    flac = subprocess.run([str(ffmpeg()), "-hide_banner", "-loglevel", "error", "-i", "pipe:0",
                           "-f", "flac", "pipe:1"], input=wav.getvalue(), capture_output=True,
                          check=True, timeout=30).stdout
    path = tmp_path / "input.vault"
    with path.open("xb") as out:
        encrypt_stream(io.BytesIO(flac), out, PROJECT, RELATIVE)
    root = tmp_path / "output"
    root.mkdir()
    return path, root, pcm


def read(path, project, limit):
    from qa.streaming_encrypted_container import decrypt_stream
    output = io.BytesIO()
    with path.open("rb") as stream:
        receipt = decrypt_stream(stream, output, project, path.name, max_total_bytes=limit)
    return output.getvalue(), receipt


def test_real_flac_three_fragments_exact_samples(tmp_path):
    from qa.bounded_encrypted_media import decode_fragments, MAX_FRAGMENT
    path, root, expected = source(tmp_path)
    result = decode_fragments(path, root, ffmpeg(), PROJECT, RELATIVE)
    assert list(root.iterdir()) == [result]
    project = PROJECT + "-" + result.name
    manifest = json.loads(read(result / "manifest.vault", project, 256 * 1024)[0])
    assert manifest["samples"] == 140 * 16000
    assert manifest["sha256"] == hashlib.sha256(expected).hexdigest()
    assert [f["samples"] for f in manifest["fragments"]] == [960000, 960000, 320000]
    assert [f["start_sample"] for f in manifest["fragments"]] == [0, 960000, 1920000]
    actual = bytearray()
    for fragment in manifest["fragments"]:
        data, receipt = read(result / fragment["name"], project, MAX_FRAGMENT)
        assert fragment["sha256"] == receipt["sha256"]
        actual.extend(data)
    assert actual == expected
    assert all(p.read_bytes().startswith(b"MSVLT002") for p in result.iterdir())


@pytest.mark.parametrize("damage", ["footer", "truncated", "wrong_project", "wrong_path", "limit", "cancel"])
def test_failure_no_batch_publication(tmp_path, damage):
    from qa.bounded_encrypted_media import decode_fragments
    from qa.verified_audio_pipe import PipeFailure
    path, root, pcm = source(tmp_path, seconds=5)
    project, relative = PROJECT, RELATIVE
    options = {"fragment_frames": 16000}
    if damage in ("footer", "truncated"):
        raw = bytearray(path.read_bytes())
        if damage == "footer":
            raw[-1] ^= 1
        else:
            del raw[-10:]
        path.write_bytes(raw)
    elif damage == "wrong_project":
        project = "wrong"
    elif damage == "wrong_path":
        relative = "wrong.flac"
    elif damage == "limit":
        options["max_pcm"] = 40000
    elif damage == "cancel":
        options["cancelled"] = lambda: True
    with pytest.raises(PipeFailure):
        decode_fragments(path, root, ffmpeg(), project, relative, **options)
    assert list(root.iterdir()) == []


def test_invalid_media_no_publication(tmp_path):
    from qa.bounded_encrypted_media import decode_fragments
    from qa.streaming_encrypted_container import encrypt_stream
    from qa.verified_audio_pipe import PipeFailure
    path = tmp_path / "input.vault"
    root = tmp_path / "output"
    root.mkdir()
    with path.open("xb") as out:
        encrypt_stream(io.BytesIO(b"not media"), out, PROJECT, RELATIVE)
    with pytest.raises(PipeFailure):
        decode_fragments(path, root, ffmpeg(), PROJECT, RELATIVE)
    assert not list(root.iterdir())
