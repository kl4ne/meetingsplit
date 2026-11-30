"""One bounded real Faster-Whisper inference through the encrypted audio pipe.

Synthetic Windows speech is generated into memory, encrypted in memory, streamed
through the authenticated container -> FFmpeg pipes -> float32 ndarray path, and
consumed by a pinned CPU QA model. No user audio or plaintext audio file is used.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import subprocess
import time
import wave
from pathlib import Path

import faster_whisper
import numpy as np
from faster_whisper import WhisperModel
from huggingface_hub import snapshot_download

from qa.faster_whisper_memory_audio import pcm_s16le_to_float32
from qa.streaming_encrypted_container import encrypt_stream
from qa.verified_audio_pipe import decode_encrypted_pcm

MODEL_ID = "Systran/faster-whisper-tiny"
MODEL_REVISION = "d90ca5fe260221311c53c58e660288d3deb8d356"
MODEL_BIN_SHA256 = "dcb76c6586fc06cbdac6dd21f14cfd129cc4cdd9dce19bf4ffa62e59cbe6e6d1"
PROJECT = "synthetic-faster-whisper-inference-qa"
AUDIO_PATH = "audio/synthetic-tts.wav"
EXPECTED_TEXT = (
    "This is a meeting test. The meeting starts at ten. "
    "Please review the audio pipeline."
)


def write_report(path: Path, report: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".partial")
    temporary.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def generate_synthetic_wav(script: Path) -> tuple[bytes, str, str, float]:
    completed = subprocess.run(
        [
            "powershell.exe", "-NoLogo", "-NoProfile", "-NonInteractive",
            "-ExecutionPolicy", "Bypass", "-File", str(script),
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=45,
    )
    data = completed.stdout
    if len(data) < 44 or not data.startswith(b"RIFF") or data[8:12] != b"WAVE":
        raise RuntimeError("Windows TTS did not return a valid in-memory WAV")
    voice_info = completed.stderr.decode("utf-8", "replace").strip()
    voice_name = "unknown"
    voice_culture = "unknown"
    for line in voice_info.splitlines():
        if line.startswith("VOICE_NAME="):
            voice_name = line.partition("=")[2].strip()
        elif line.startswith("VOICE_CULTURE="):
            voice_culture = line.partition("=")[2].strip()
    with wave.open(io.BytesIO(data), "rb") as wav:
        channels = wav.getnchannels()
        sample_width = wav.getsampwidth()
        sample_rate = wav.getframerate()
        frame_count = wav.getnframes()
    duration = frame_count / sample_rate if sample_rate else 0.0
    if channels not in (1, 2) or sample_width != 2 or not 2.0 <= duration <= 12.0:
        raise RuntimeError(
            f"Unexpected synthetic WAV format: channels={channels}, "
            f"sample_width={sample_width}, sample_rate={sample_rate}, "
            f"duration={duration:.2f}s"
        )
    return data, voice_name, voice_culture, duration


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run(args: argparse.Namespace) -> dict:
    root = Path(__file__).resolve().parents[1]
    ffmpeg = root / "bin" / "ffmpeg.exe"
    tts_script = args.tts_script.resolve()
    model_dir = args.model_dir.resolve()
    report_path = args.report.resolve()
    if not ffmpeg.is_file():
        raise FileNotFoundError(f"Pinned FFmpeg tool missing: {ffmpeg}")
    if not tts_script.is_file():
        raise FileNotFoundError(f"Synthetic TTS script missing: {tts_script}")

    started = time.monotonic()
    report = {
        "ok": False,
        "synthetic_only": True,
        "model_id": MODEL_ID,
        "model_revision": MODEL_REVISION,
        "model_bin_sha256_expected": MODEL_BIN_SHA256,
        "faster_whisper_version": faster_whisper.__version__,
        "device": "cpu",
        "compute_type": "int8",
        "encrypted_pipe": True,
        "plaintext_audio_written_to_disk": False,
        "release_gate_changed": False,
    }
    write_report(report_path, report)

    wav_bytes, voice_name, voice_culture, wav_duration = generate_synthetic_wav(tts_script)
    report.update(
        tts_voice=voice_name,
        tts_culture=voice_culture,
        tts_wav_duration_seconds=round(wav_duration, 3),
        tts_wav_bytes=len(wav_bytes),
    )

    encrypted = io.BytesIO()
    encrypt_stream(
        io.BytesIO(wav_bytes), encrypted, PROJECT, AUDIO_PATH, chunk_size=4096
    )
    encrypted_container = encrypted.getvalue()
    report["encrypted_container_bytes"] = len(encrypted_container)
    del wav_bytes

    pipe_started = time.monotonic()
    pcm = decode_encrypted_pcm(
        encrypted_container,
        ffmpeg,
        PROJECT,
        AUDIO_PATH,
        timeout=60.0,
        max_input=8 * 1024 * 1024,
        max_output=2 * 1024 * 1024,
    )
    report["pipe_seconds"] = round(time.monotonic() - pipe_started, 3)
    report["pcm_bytes"] = len(pcm)

    waveform = pcm_s16le_to_float32(pcm)
    if (
        waveform.dtype != np.float32
        or waveform.ndim != 1
        or not waveform.flags.c_contiguous
        or not np.isfinite(waveform).all()
        or not 2 * 16000 <= waveform.size <= 12 * 16000
    ):
        raise RuntimeError("Encrypted pipe produced an invalid Faster-Whisper waveform")
    report["waveform_samples"] = int(waveform.size)
    report["waveform_duration_seconds"] = round(waveform.size / 16000, 3)
    report["waveform_sample_rate"] = 16000

    model_dir.mkdir(parents=True, exist_ok=True)
    download_started = time.monotonic()
    snapshot_download(
        repo_id=MODEL_ID,
        revision=MODEL_REVISION,
        local_dir=str(model_dir),
        allow_patterns=["config.json", "model.bin", "tokenizer.json", "vocabulary.txt"],
    )
    report["model_download_seconds"] = round(time.monotonic() - download_started, 3)
    model_bin = model_dir / "model.bin"
    if not model_bin.is_file():
        raise RuntimeError("Pinned QA model download is missing model.bin")
    digest = sha256_file(model_bin)
    report["model_bin_sha256_actual"] = digest
    if digest != MODEL_BIN_SHA256:
        raise RuntimeError("Pinned QA model model.bin SHA-256 mismatch")

    load_started = time.monotonic()
    model = WhisperModel(
        str(model_dir),
        device="cpu",
        compute_type="int8",
        cpu_threads=2,
        num_workers=1,
    )
    report["model_load_seconds"] = round(time.monotonic() - load_started, 3)

    inference_started = time.monotonic()
    segments, info = model.transcribe(
        waveform,
        language="en",
        task="transcribe",
        beam_size=1,
        vad_filter=False,
        condition_on_previous_text=False,
        word_timestamps=False,
    )
    materialized = list(segments)
    transcript = " ".join(segment.text.strip() for segment in materialized if segment.text.strip())
    report["inference_seconds"] = round(time.monotonic() - inference_started, 3)
    report["detected_language"] = getattr(info, "language", None)
    report["segment_count"] = len(materialized)
    report["transcript"] = transcript

    normalized = " ".join(transcript.lower().split())
    if len(normalized.split()) < 4 or not any(
        token in normalized for token in ("meeting", "audio", "test", "pipeline")
    ):
        raise RuntimeError("Real Faster-Whisper inference returned no usable synthetic speech")
    if faster_whisper.__version__ != "1.2.1":
        raise RuntimeError("Unexpected Faster-Whisper runtime version")

    report.update(
        ok=True,
        expected_text=EXPECTED_TEXT,
        total_seconds=round(time.monotonic() - started, 3),
        inference_verified=True,
    )
    return report


def main() -> int:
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
        failure = {
            "ok": False,
            "synthetic_only": True,
            "error": f"{type(exc).__name__}: {str(exc)[:600]}",
            "release_gate_changed": False,
        }
        write_report(args.report, failure)
        print(json.dumps(failure, ensure_ascii=False))
        raise


if __name__ == "__main__":
    raise SystemExit(main())
