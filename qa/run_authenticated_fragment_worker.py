"""One new integration proof: encrypted fragments -> private IPC -> actual Whisper."""
from __future__ import annotations
import argparse
import hashlib
import io
import json
from pathlib import Path
import tempfile
import time

from huggingface_hub import snapshot_download
from qa.run_encrypted_faster_whisper_inference import (
    MODEL_ID, MODEL_REVISION, MODEL_BIN_SHA256, sha256_file,
    generate_synthetic_wav, write_report,
)
from qa.streaming_encrypted_container import encrypt_stream
from qa.bounded_encrypted_media import decode_fragments
from qa.authenticated_fragment_reader import VerifiedBatch
from qa.private_inference_ipc import PrivateWorker

PROJECT = "synthetic-fragment-worker-qa"
RELATIVE = "source.wav"


def run(args):
    started = time.monotonic()
    args.model_dir.mkdir(parents=True, exist_ok=True)
    snapshot_download(repo_id=MODEL_ID, revision=MODEL_REVISION, local_dir=str(args.model_dir),
        allow_patterns=["config.json", "model.bin", "tokenizer.json", "vocabulary.txt"])
    if sha256_file(args.model_dir / "model.bin") != MODEL_BIN_SHA256:
        raise RuntimeError("Model SHA mismatch")
    wav, voice, culture, duration = generate_synthetic_wav(args.tts_script.resolve())
    with tempfile.TemporaryDirectory(prefix="ms-fragment-worker-") as temp:
        root = Path(temp)
        source = root / "source.vault"
        out = root / "media"
        out.mkdir()
        with source.open("xb") as f:
            encrypt_stream(io.BytesIO(wav), f, PROJECT, RELATIVE)
        del wav
        ffmpeg = Path(__file__).resolve().parents[1] / "bin" / "ffmpeg.exe"
        batch = decode_fragments(source, out, ffmpeg, PROJECT, RELATIVE, fragment_frames=32000)
        reader = VerifiedBatch(batch, PROJECT)
        if len(list(batch.glob("[0-9][0-9][0-9][0-9].vault"))) < 2:
            raise RuntimeError("Expected multiple authenticated fragments")
        # A single synthetic speech window spans multiple physical fragments;
        # this validates the new boundary, not production segmentation accuracy.
        pcm = reader.read_samples(0, reader.samples)
        with PrivateWorker(inference_qa=True) as worker:
            if worker.exchange(b"L", str(args.model_dir.resolve()).encode("utf-8"), timeout=120) != b"ready":
                raise RuntimeError("Worker model load failed")
            result = json.loads(worker.exchange(b"W", pcm, timeout=120))
            if result["sha256"] != hashlib.sha256(pcm).hexdigest():
                raise RuntimeError("Worker PCM receipt mismatch")
            rows = result["rows"]
            text = " ".join(row["text"] for row in rows)
            if len(text.split()) < 4 or not any(token in text.lower() for token in ("meeting", "audio", "pipeline")):
                raise RuntimeError("No usable synthetic speech")
            if not all(0 <= row["start"] < row["end"] <= reader.samples / 16000 + 0.1 for row in rows):
                raise RuntimeError("Worker times outside synthetic window")
        for path in root.rglob("*"):
            if path.is_file() and not path.read_bytes()[:8] == b"MSVLT002":
                raise RuntimeError("Unexpected workspace file")
        return {"ok": True, "synthetic_only": True, "fragment_count": len(list(batch.glob("[0-9][0-9][0-9][0-9].vault"))),
            "samples": reader.samples, "duration_seconds": duration, "transcript": text, "rows": rows,
            "model_sha256": MODEL_BIN_SHA256, "private_ipc": True, "plaintext_audio_files_in_workspace": False,
            "total_seconds": round(time.monotonic()-started, 3), "release_gate_changed": False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tts-script", type=Path, required=True)
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = run(args)
        write_report(args.report, report)
        print(json.dumps(report, ensure_ascii=False))
        return 0
    except Exception as exc:
        report = {"ok": False, "synthetic_only": True, "error": f"{type(exc).__name__}: {str(exc)[:500]}", "release_gate_changed": False}
        write_report(args.report, report)
        print(json.dumps(report, ensure_ascii=False))
        raise


if __name__ == "__main__":
    raise SystemExit(main())
