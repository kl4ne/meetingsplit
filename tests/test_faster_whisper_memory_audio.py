import inspect
import os
import subprocess
import threading
import io
import math
import struct
import wave
from pathlib import Path
from typing import get_args, get_type_hints

import numpy as np
import pytest

from qa.faster_whisper_memory_audio import pcm_s16le_to_float32

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows CNG/FFmpeg QA only")


def _wav_bytes():
    rate = 16000
    frames = b"".join(
        struct.pack("<h", int(9000 * math.sin(2 * math.pi * 440 * i / rate)))
        for i in range(rate)
    )
    stream = io.BytesIO()
    with wave.open(stream, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(frames)
    return stream.getvalue()


def _encrypted_wav_to_pcm(container: bytes) -> bytes:
    from qa.streaming_encrypted_container import decrypt_stream
    root = Path(__file__).resolve().parents[1]
    ffmpeg = root / "bin" / "ffmpeg.exe"
    process = subprocess.Popen(
        [
            str(ffmpeg), "-hide_banner", "-nostdin", "-loglevel", "error",
            "-i", "pipe:0", "-map", "0:a:0", "-vn",
            "-ar", "16000", "-ac", "1", "-f", "s16le", "-acodec", "pcm_s16le", "pipe:1",
        ],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    errors = []

    def feed():
        try:
            decrypt_stream(
                io.BytesIO(container), process.stdin,
                "fw-project", "audio/meeting.wav",
            )
        except BaseException as exc:
            errors.append(exc)
            process.kill()
        finally:
            try:
                process.stdin.close()
            except OSError:
                pass

    worker = threading.Thread(target=feed, daemon=True)
    worker.start()
    pcm = process.stdout.read()
    stderr = process.stderr.read().decode("utf-8", "replace")
    code = process.wait(timeout=20)
    worker.join(timeout=20)
    if worker.is_alive():
        process.kill()
        raise TimeoutError("Encrypted PCM feeder did not finish")
    if errors:
        raise errors[0]
    if code != 0:
        raise RuntimeError(stderr[-2000:])
    return pcm


def test_encrypted_audio_pipe_becomes_faster_whisper_float32_waveform():
    from qa.streaming_encrypted_container import encrypt_stream
    root = Path(__file__).resolve().parents[1]
    ffmpeg = root / "bin" / "ffmpeg.exe"
    if not ffmpeg.is_file():
        pytest.skip("Pinned LGPL FFmpeg QA tools not prepared")
    encrypted = io.BytesIO()
    encrypt_stream(
        io.BytesIO(_wav_bytes()), encrypted,
        "fw-project", "audio/meeting.wav", chunk_size=4096,
    )
    pcm = _encrypted_wav_to_pcm(encrypted.getvalue())
    audio = pcm_s16le_to_float32(pcm)
    assert audio.dtype == np.float32
    assert audio.ndim == 1
    assert audio.shape == (16000,)
    assert audio.flags.c_contiguous
    assert np.isfinite(audio).all()
    assert np.max(np.abs(audio)) <= 1.0


def test_faster_whisper_121_accepts_numpy_and_bypasses_file_decoder():
    import faster_whisper
    from faster_whisper import WhisperModel

    assert faster_whisper.__version__ == "1.2.1"
    annotation = get_type_hints(WhisperModel.transcribe)["audio"]
    assert np.ndarray in get_args(annotation)
    source = inspect.getsource(WhisperModel.transcribe)
    assert "if not isinstance(audio, np.ndarray)" in source
    assert "decode_audio(audio, sampling_rate=sampling_rate)" in source


@pytest.mark.parametrize("pcm", [b"\x00", b"\x00\x00\x00"])
def test_rejects_incomplete_s16le_sample(pcm):
    with pytest.raises(ValueError):
        pcm_s16le_to_float32(pcm)


def test_rejects_wrong_sample_rate_channels_and_empty_pcm():
    with pytest.raises(ValueError):
        pcm_s16le_to_float32(b"\x00\x00", sample_rate=44100)
    with pytest.raises(ValueError):
        pcm_s16le_to_float32(b"\x00\x00", channels=2)
    with pytest.raises(ValueError):
        pcm_s16le_to_float32(b"")
