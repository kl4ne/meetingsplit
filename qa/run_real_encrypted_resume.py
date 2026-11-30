"""Synthetic-only real overlapping-window inference and encrypted restart QA."""
from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
import tempfile
import time
import wave
import uuid

from huggingface_hub import snapshot_download
from qa.run_encrypted_faster_whisper_inference import (
    MODEL_ID, MODEL_REVISION, MODEL_BIN_SHA256, sha256_file,
    generate_synthetic_wav, write_report,
)
from qa.streaming_encrypted_container import encrypt_stream
from qa.bounded_encrypted_media import decode_fragments
from qa.authenticated_fragment_reader import VerifiedBatch
from qa.private_inference_ipc import PrivateWorker
from qa.encrypted_atomic_publication import Vault
from qa.encrypted_window_timing import plan_windows
from qa.encrypted_window_contract import unpack
from qa.encrypted_transcription_checkpoint import run_windows, OBJECT

PROJECT = "synthetic-real-resume-qa"
RELATIVE = "source.wav"


class PlannedInterruption(Exception):
    pass


def make_recording(tts):
    # 65 seconds, with speech in both cores and across the 36-second cut.
    # Source and composed WAV exist only in memory.
    with wave.open(io.BytesIO(tts), "rb") as inp:
        channels, width, rate = inp.getnchannels(), inp.getsampwidth(), inp.getframerate()
        speech = inp.readframes(inp.getnframes())
    if width != 2 or len(speech) > 12 * rate * channels * width:
        raise ValueError("Unexpected synthetic speech")
    pcm = bytearray(65 * rate * channels * width)
    for seconds in (3, 32, 50):
        start = seconds * rate * channels * width
        pcm[start:start+len(speech)] = speech
    out = io.BytesIO()
    with wave.open(out, "wb") as wav:
        wav.setnchannels(channels)
        wav.setsampwidth(width)
        wav.setframerate(rate)
        wav.writeframes(pcm)
    return out.getvalue()


def load_worker(worker, model_dir):
    if worker.exchange(b"L", str(model_dir.resolve()).encode("utf-8"), timeout=120) != b"ready":
        raise RuntimeError("Worker model load failed")


def run(args):
    started = time.monotonic()
    args.model_dir.mkdir(parents=True, exist_ok=True)
    snapshot_download(repo_id=MODEL_ID, revision=MODEL_REVISION, local_dir=str(args.model_dir),
        allow_patterns=["config.json", "model.bin", "tokenizer.json", "vocabulary.txt"])
    if sha256_file(args.model_dir / "model.bin") != MODEL_BIN_SHA256:
        raise RuntimeError("Model SHA mismatch")
    wav, _, _, _ = generate_synthetic_wav(args.tts_script.resolve())
    with tempfile.TemporaryDirectory(prefix="ms-real-resume-") as directory:
        root = Path(directory)
        media = root / "media"
        media.mkdir()
        source = root / "source.vault"
        with source.open("xb") as f:
            encrypt_stream(io.BytesIO(make_recording(wav)), f, PROJECT, RELATIVE)
        del wav
        ffmpeg = Path(__file__).resolve().parents[1] / "bin" / "ffmpeg.exe"
        batch = decode_fragments(source, media, ffmpeg, PROJECT, RELATIVE, fragment_frames=12*16000)
        reader = VerifiedBatch(batch, PROJECT)
        windows = plan_windows(reader.samples)
        if len(windows) != 2 or windows[0].export_end <= windows[1].export_start:
            raise RuntimeError("Expected two overlapping windows")
        vault_id = uuid.uuid4().hex
        vault = Vault.create(root / "checkpoints", vault_id)
        options = dict(batch_id=batch.name, model_sha256=MODEL_BIN_SHA256, language="en", device="cpu")
        first_calls, resumed_calls = [], []
        with PrivateWorker(inference_qa=True) as worker:
            load_worker(worker,args.model_dir)
            def interrupted(request):
                window, _, _, _ = unpack(request)
                if first_calls:
                    raise PlannedInterruption("Stop before second inference")
                first_calls.append(window.number)
                return json.loads(worker.exchange(b"P",request,timeout=120))
            try:
                run_windows(vault,reader,windows,interrupted,**options)
            except PlannedInterruption:
                pass
            else:
                raise RuntimeError("Expected interruption")
        first_state = json.loads(vault.recover()[OBJECT])
        prefix = first_state["completed"]
        if first_calls != [1] or len(prefix) != 1 or not prefix[0]["result"]["rows"]:
            raise RuntimeError("Expected a committed first window")
        # Reopen both stores and start an independent actual model worker.
        vault = Vault(root / "checkpoints",vault_id)
        reader = VerifiedBatch(batch,PROJECT)
        with PrivateWorker(inference_qa=True) as worker:
            load_worker(worker,args.model_dir)
            def resumed(request):
                window, _, _, _ = unpack(request)
                resumed_calls.append(window.number)
                return json.loads(worker.exchange(b"P",request,timeout=120))
            rows = run_windows(vault,reader,windows,resumed,**options)
        final = json.loads(vault.recover()[OBJECT])["completed"]
        if resumed_calls != [2] or len(final)!=2 or final[:1]!=prefix:
            raise RuntimeError("Completed first window was not preserved")
        def forbidden(_):
            raise RuntimeError("Completed checkpoint unexpectedly reran")
        if run_windows(vault,reader,windows,forbidden,**options)!=rows:
            raise RuntimeError("Recovered results differ")
        text=" ".join(r["text"] for r in rows)
        if {r["part"] for r in rows}!={1,2} or "meeting" not in text.lower():
            raise RuntimeError("Expected actual synthetic speech in both cores")
        for path in root.rglob("*"):
            if path.is_file():
                raw=path.read_bytes()
                if path.name=="writer.lock":
                    if raw!=b"0":
                        raise RuntimeError("Unexpected lock content")
                elif not raw.startswith(b"MSVLT002"):
                    raise RuntimeError("Unexpected non-ciphertext workspace file")
        return {"ok":True,"synthetic_only":True,"samples":reader.samples,
            "window_count":len(windows),"initial_inference_calls":first_calls,
            "resumed_inference_calls":resumed_calls,"first_checkpoint_preserved":True,
            "final_recovery_identical":True,"transcript":text,"rows":rows,
            "model_sha256":MODEL_BIN_SHA256,"workspace_ciphertext_only_except_lock":True,
            "release_gate_changed":False,"total_seconds":round(time.monotonic()-started,3)}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--tts-script",type=Path,required=True)
    parser.add_argument("--model-dir",type=Path,required=True)
    parser.add_argument("--report",type=Path,required=True)
    args=parser.parse_args()
    try:
        report=run(args)
        write_report(args.report,report)
        print(json.dumps(report,ensure_ascii=False))
        return 0
    except Exception as exc:
        report={"ok":False,"synthetic_only":True,"error":f"{type(exc).__name__}: {str(exc)[:500]}","release_gate_changed":False}
        write_report(args.report,report)
        print(json.dumps(report,ensure_ascii=False))
        raise


if __name__=="__main__":
    raise SystemExit(main())
