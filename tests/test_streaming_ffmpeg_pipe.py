import io
import math
import os
import struct
import subprocess
import threading
import wave
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows FFmpeg/CNG pipe QA only")


def _wav_bytes():
    sample_rate = 16000
    count = sample_rate
    frames = b"".join(
        struct.pack("<h", int(7000 * math.sin(2 * math.pi * 440 * i / sample_rate)))
        for i in range(count)
    )
    stream = io.BytesIO()
    with wave.open(stream, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(frames)
    return stream.getvalue()


def _feed_encrypted_container(container: bytes, command: list[str]) -> tuple[bytes, str]:
    from qa.streaming_encrypted_container import decrypt_stream
    process = subprocess.Popen(
        command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    errors = []

    def feed():
        try:
            decrypt_stream(
                io.BytesIO(container), process.stdin,
                "pipe-project", "audio/source.wav",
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
    stdout = process.stdout.read()
    stderr = process.stderr.read().decode("utf-8", "replace")
    code = process.wait(timeout=20)
    worker.join(timeout=20)
    if worker.is_alive():
        process.kill()
        raise TimeoutError("Encrypted pipe feeder did not finish")
    if errors:
        raise errors[0]
    if code != 0:
        raise RuntimeError(stderr[-2000:])
    return stdout, stderr


def test_ffprobe_and_ffmpeg_read_encrypted_audio_through_stdin_pipe():
    from qa.streaming_encrypted_container import encrypt_stream
    root = Path(__file__).resolve().parents[1]
    ffprobe = root / "bin" / "ffprobe.exe"
    ffmpeg = root / "bin" / "ffmpeg.exe"
    if not ffprobe.is_file() or not ffmpeg.is_file():
        pytest.skip("Pinned LGPL FFmpeg QA tools not prepared")

    encrypted = io.BytesIO()
    source = _wav_bytes()
    encrypt_stream(
        io.BytesIO(source), encrypted,
        "pipe-project", "audio/source.wav", chunk_size=4096,
    )
    container = encrypted.getvalue()

    metadata, _ = _feed_encrypted_container(container, [
        str(ffprobe), "-v", "error", "-select_streams", "a:0",
        "-show_entries", "stream=codec_name,sample_rate,channels",
        "-of", "json", "-i", "pipe:0",
    ])
    import json
    streams = json.loads(metadata.decode("utf-8"))["streams"]
    assert len(streams) == 1
    assert streams[0]["sample_rate"] == "16000"
    assert streams[0]["channels"] == 1

    pcm, _ = _feed_encrypted_container(container, [
        str(ffmpeg), "-hide_banner", "-nostdin", "-loglevel", "error",
        "-i", "pipe:0", "-map", "0:a:0", "-vn",
        "-f", "s16le", "-acodec", "pcm_s16le", "pipe:1",
    ])
    assert len(pcm) == 16000 * 2
