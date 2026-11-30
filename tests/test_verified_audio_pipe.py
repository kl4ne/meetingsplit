import io
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
import wave

import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows CNG pipe QA")


def _sealed(data):
    from qa.streaming_encrypted_container import encrypt_stream
    out = io.BytesIO()
    encrypt_stream(io.BytesIO(data), out, "synthetic", "audio/test.wav", chunk_size=4096)
    return out.getvalue()


def _echo(container, source, **options):
    from qa.verified_audio_pipe import _run_verified_pipe
    return _run_verified_pipe(container, [sys.executable, "-c", source],
                              "synthetic", "audio/test.wav", **options)


def test_drains_output_and_diagnostics_concurrently():
    payload = b"x" * 300000
    result = _echo(_sealed(payload),
        "import sys; sys.stderr.buffer.write(b'd'*500000); "
        "sys.stdout.buffer.write(sys.stdin.buffer.read())")
    assert result == payload


def test_footer_failure_never_returns_partial_output():
    from qa.verified_audio_pipe import PipeFailure
    sealed = bytearray(_sealed(b"x" * 200000))
    sealed[-1] ^= 1
    with pytest.raises(PipeFailure):
        _echo(bytes(sealed), "import sys; sys.stdout.buffer.write(sys.stdin.buffer.read())")


def test_output_cap_and_nonzero_exit():
    from qa.verified_audio_pipe import PipeFailure
    with pytest.raises(PipeFailure):
        _echo(_sealed(b"x"), "import sys; sys.stdout.buffer.write(b'x'*1000000)", max_output=4096)
    with pytest.raises(PipeFailure):
        _echo(_sealed(b"x"), "import sys; sys.stdin.buffer.read(); sys.exit(7)")


def test_timeout_and_cancellation_kill_child(monkeypatch):
    import qa.verified_audio_pipe as pipe
    children = []
    popen = subprocess.Popen
    def capture(*a, **kw):
        p = popen(*a, **kw)
        children.append(p)
        return p
    monkeypatch.setattr(pipe.subprocess, "Popen", capture)
    start = time.monotonic()
    with pytest.raises(pipe.PipeFailure, match="timed out"):
        _echo(_sealed(b"x"*200000), "import time; time.sleep(60)", timeout=0.5)
    assert time.monotonic() - start < 10
    assert children[-1].poll() is not None
    event = threading.Event()
    timer = threading.Timer(0.3, event.set)
    timer.start()
    try:
        with pytest.raises(pipe.PipeCancelled):
            _echo(_sealed(b"x"*200000), "import time; time.sleep(60)",
                  cancelled=event.is_set, timeout=10)
    finally:
        timer.cancel()
        timer.join()
    assert children[-1].poll() is not None


def test_real_ffmpeg_and_tampered_footer():
    from qa.verified_audio_pipe import decode_encrypted_pcm, PipeFailure
    from qa.faster_whisper_memory_audio import pcm_s16le_to_float32
    ffmpeg = Path(__file__).resolve().parents[1] / "bin" / "ffmpeg.exe"
    if not ffmpeg.is_file():
        pytest.skip("Pinned FFmpeg QA tools not prepared")
    stream = io.BytesIO()
    with wave.open(stream, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(16000)
        wav.writeframes(b"\x01\x00"*16000)
    encrypted = _sealed(stream.getvalue())
    pcm = decode_encrypted_pcm(encrypted, ffmpeg, "synthetic", "audio/test.wav")
    assert pcm == b"\x01\x00"*16000
    assert pcm_s16le_to_float32(pcm).shape == (16000,)
    bad = bytearray(encrypted)
    bad[-1] ^= 1
    with pytest.raises(PipeFailure):
        decode_encrypted_pcm(bytes(bad), ffmpeg, "synthetic", "audio/test.wav")
