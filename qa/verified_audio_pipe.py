"""QA-only bounded subprocess pipe supervisor for authenticated audio.

No plaintext files, no stderr contents returned, and no result is returned
until the encrypted input footer and child exit have both been verified.
Only bounded in-memory encrypted input and a trusted executable are supported.
"""
from __future__ import annotations

import io
import math
import queue
import subprocess
import threading
import time

from qa.streaming_encrypted_container import decrypt_stream

MAX_INPUT = 64 * 1024 * 1024
MAX_PCM = 64 * 1024 * 1024


class PipeFailure(RuntimeError):
    pass


class PipeCancelled(PipeFailure):
    pass


def _run_verified_pipe(container, command, project, path, *,
                       cancelled=None, timeout=20.0,
                       max_output=MAX_PCM, max_input=MAX_INPUT):
    """Return PCM only on complete input authentication and successful exit.

    Trusted command only. A cancellation callback must be nonblocking.
    This does not promise memory zeroization, protection from OS paging,
    or termination of arbitrary descendant processes.
    """
    if (not isinstance(container, bytes) or len(container) > MAX_INPUT
            or not isinstance(max_input, int) or not 0 < max_input <= MAX_INPUT
            or not isinstance(max_output, int) or not 0 < max_output <= MAX_PCM
            or not math.isfinite(timeout) or not 0 < timeout <= 120):
        raise ValueError("Invalid bounded pipe parameters")
    if cancelled is not None and cancelled():
        raise PipeCancelled("Cancelled before launch")

    errors = queue.Queue()
    authenticated = threading.Event()
    stop = threading.Event()
    output = bytearray()
    process = subprocess.Popen(
        command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, bufsize=0, shell=False,
    )

    def feed():
        try:
            decrypt_stream(io.BytesIO(container), process.stdin, project, path,
                           max_total_bytes=max_input)
            authenticated.set()
        except Exception:
            errors.put("Encrypted input rejected or pipe closed")
        finally:
            try:
                process.stdin.close()
            except OSError:
                pass

    def drain_stdout():
        try:
            while not stop.is_set():
                data = process.stdout.read(65536)
                if not data:
                    return
                if len(output) + len(data) > max_output:
                    errors.put("Decoded output limit exceeded")
                    return
                output.extend(data)
        except Exception:
            errors.put("Output pipe failed")

    def drain_stderr():
        try:
            while not stop.is_set():
                # Drain without retaining potentially sensitive diagnostic text.
                if not process.stderr.read(65536):
                    return
        except Exception:
            errors.put("Diagnostic pipe failed")

    workers = [threading.Thread(target=fn, daemon=True)
               for fn in (feed, drain_stdout, drain_stderr)]
    started = []
    deadline = time.monotonic() + timeout
    try:
        for worker in workers:
            worker.start()
            started.append(worker)
        while True:
            if cancelled is not None and cancelled():
                raise PipeCancelled("Cancelled during decode")
            try:
                problem = errors.get_nowait()
            except queue.Empty:
                problem = None
            if problem is not None:
                raise PipeFailure(problem)
            if time.monotonic() >= deadline:
                raise PipeFailure("Decode timed out")
            if process.poll() is not None and not any(w.is_alive() for w in started):
                break
            time.sleep(0.01)
        if not errors.empty() or not authenticated.is_set() or process.returncode != 0:
            raise PipeFailure("Decode did not complete and authenticate")
        if cancelled is not None and cancelled():
            raise PipeCancelled("Cancelled before result")
        return bytes(output)
    finally:
        stop.set()
        if process.poll() is None:
            process.kill()
        process.wait(timeout=5)
        for worker in started:
            worker.join(timeout=5)
        for pipe, worker in zip((process.stdin, process.stdout, process.stderr), workers):
            if not worker.is_alive():
                pipe.close()
        output.clear()
        if any(worker.is_alive() for worker in started):
            raise PipeFailure("Pipe worker did not terminate")


def decode_encrypted_pcm(container, ffmpeg, project, path, **options):
    """Decode to mono 16 kHz s16le PCM using a trusted FFmpeg executable."""
    return _run_verified_pipe(container, [
        str(ffmpeg), "-hide_banner", "-nostdin", "-loglevel", "error",
        "-i", "pipe:0", "-map", "0:a:0", "-vn", "-ar", "16000",
        "-ac", "1", "-f", "s16le", "-acodec", "pcm_s16le", "pipe:1",
    ], project, path, **options)
