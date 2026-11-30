"""QA-only persistent private stdio IPC; synthetic messages, no inference.

No disk IPC, shell, network, raw diagnostic output, or private command-line data.
Only the trusted directly launched Python worker is supported.
"""
from __future__ import annotations

import ctypes
import hashlib
import math
import os
import queue
import struct
import subprocess
import sys
import threading
import time

MAX_PAYLOAD = 4 * 1024 * 1024
HEADER = struct.Struct(">4sBQI")
MAGIC = b"MSP1"
REQUEST, RESPONSE, ERROR = 1, 2, 3


class IPCFailure(RuntimeError):
    pass


class IPCCancelled(IPCFailure):
    pass


def _exact(stream, count, *, eof=False):
    data = bytearray()
    while len(data) < count:
        chunk = stream.read(count - len(data))
        if not chunk:
            if eof and not data:
                return None
            raise IPCFailure("Truncated IPC frame")
        data.extend(chunk)
    return bytes(data)


def read_frame(stream, *, eof=False):
    header = _exact(stream, HEADER.size, eof=eof)
    if header is None:
        return None
    magic, kind, ident, size = HEADER.unpack(header)
    if magic != MAGIC or kind not in (REQUEST, RESPONSE, ERROR) or not ident or size > MAX_PAYLOAD:
        raise IPCFailure("Invalid IPC header")
    return kind, ident, _exact(stream, size)


def _write_all(stream, data):
    view = memoryview(data)
    while view:
        n = stream.write(view)
        if not isinstance(n, int) or not 0 < n <= len(view):
            raise IPCFailure("IPC write failed")
        view = view[n:]


def write_frame(stream, kind, ident, payload):
    if kind not in (REQUEST, RESPONSE, ERROR) or not 0 < ident < 2**64 or not isinstance(payload, bytes) or len(payload) > MAX_PAYLOAD:
        raise IPCFailure("Invalid IPC frame")
    _write_all(stream, HEADER.pack(MAGIC, kind, ident, len(payload)))
    _write_all(stream, payload)
    stream.flush()


def _watch_owner(pid):
    # Watch the actual application PID, not the launcher's PID.
    if os.name == "nt":
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel.OpenProcess.restype = wintypes.HANDLE
        kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        kernel.WaitForSingleObject.restype = wintypes.DWORD
        kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel.CloseHandle.restype = wintypes.BOOL
        handle = kernel.OpenProcess(0x00100000, False, pid)
        if not handle:
            os._exit(3)
        try:
            status = kernel.WaitForSingleObject(handle, 0xffffffff)
            os._exit(0 if status == 0 else 3)
        finally:
            kernel.CloseHandle(handle)
    else:
        while os.getppid() == pid:
            time.sleep(0.05)
        os._exit(0)


def worker(owner_pid):
    threading.Thread(target=_watch_owner, args=(owner_pid,), daemon=True).start()
    source, sink = sys.stdin.buffer, sys.stdout.buffer
    expected = 1
    while True:
        frame = read_frame(source, eof=True)
        if frame is None:
            return 0
        kind, ident, payload = frame
        if kind != REQUEST or ident != expected or not payload:
            return 4
        expected += 1
        op, data = payload[:1], payload[1:]
        if op == b"E":
            write_frame(sink, RESPONSE, ident, data)
        elif op == b"H":
            write_frame(sink, RESPONSE, ident, hashlib.sha256(data).digest())
        elif op == b"S":
            time.sleep(60)  # synthetic timeout/cancellation exercise
        elif op == b"D":
            os._exit(7)
        elif op == b"I":
            write_frame(sink, RESPONSE, ident + 1, b"wrong id")
        elif op == b"O":
            _write_all(sink, HEADER.pack(MAGIC, RESPONSE, ident, MAX_PAYLOAD + 1))
            sink.flush()
        elif op == b"T":
            _write_all(sink, HEADER.pack(MAGIC, RESPONSE, ident, 20) + b"short")
            sink.flush()
            return 5
        elif op == b"G":
            # Deliberately large diagnostic output; parent discards it.
            _write_all(sys.stderr.buffer, b"synthetic diagnostic" * 100000)
            sys.stderr.buffer.flush()
            write_frame(sink, RESPONSE, ident, b"ok")
        else:
            write_frame(sink, ERROR, ident, b"unsupported")
            return 6


class PrivateWorker:
    def __init__(self, *, inference_qa=False):
        # QA uses only stdlib; choose base interpreter, avoiding venv launcher
        # descendants on Windows. Frozen/packaged builds require separate proof.
        executable = sys.executable if inference_qa else getattr(sys, "_base_executable", sys.executable)
        module = "qa.authenticated_fragment_worker" if inference_qa else "qa.private_inference_ipc"
        self.process = subprocess.Popen(
            [executable, "-m", module, "--worker", str(os.getpid())],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            bufsize=0, shell=False, close_fds=True,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        self._next = 1
        self._closed = False
        self._mutex = threading.Lock()

    def _shutdown(self, thread=None):
        self._closed = True
        if self.process.poll() is None:
            self.process.kill()
        self.process.wait(timeout=5)
        if thread is not None:
            thread.join(timeout=5)
            if thread.is_alive():
                raise IPCFailure("IPC thread did not terminate")
        self.process.stdin.close()
        self.process.stdout.close()

    def close(self):
        with self._mutex:
            if not self._closed:
                self._shutdown()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def exchange(self, operation, payload=b"", *, timeout=10.0, cancelled=None):
        if not isinstance(operation, bytes) or len(operation) != 1 or not isinstance(payload, bytes) or len(payload) >= MAX_PAYLOAD or not math.isfinite(timeout) or not 0 < timeout <= 120:
            raise ValueError("Invalid bounded IPC parameters")
        if not self._mutex.acquire(blocking=False):
            raise IPCFailure("Concurrent IPC exchange rejected")
        try:
            if self._closed:
                raise IPCFailure("IPC worker closed")
            if cancelled is not None and cancelled():
                self._shutdown()
                raise IPCCancelled("IPC cancelled before request")
            ident = self._next
            self._next += 1
            results = queue.Queue(maxsize=1)

            def transact():
                try:
                    write_frame(self.process.stdin, REQUEST, ident, operation + payload)
                    frame = read_frame(self.process.stdout)
                    if frame[0] != RESPONSE or frame[1] != ident:
                        raise IPCFailure("Invalid worker response")
                    results.put((True, frame[2]))
                except Exception:
                    results.put((False, b""))

            thread = threading.Thread(target=transact, daemon=True)
            deadline = time.monotonic() + timeout
            thread.start()
            try:
                while True:
                    if cancelled is not None and cancelled():
                        raise IPCCancelled("IPC cancelled")
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        raise IPCFailure("IPC deadline exceeded")
                    try:
                        ok, data = results.get(timeout=min(remaining, 0.02))
                    except queue.Empty:
                        if self.process.poll() is not None:
                            raise IPCFailure("IPC worker exited")
                        continue
                    thread.join(timeout=1)
                    if thread.is_alive() or not ok or self.process.poll() is not None:
                        raise IPCFailure("IPC response rejected")
                    if time.monotonic() >= deadline:
                        raise IPCFailure("IPC deadline exceeded")
                    if cancelled is not None and cancelled():
                        raise IPCCancelled("IPC cancelled before response")
                    return data
            except BaseException:
                self._shutdown(thread)
                raise
        finally:
            self._mutex.release()


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "--worker":
        raise SystemExit(2)
    try:
        raise SystemExit(worker(int(sys.argv[2])))
    except Exception:
        # No exception content, request data or paths on stdout/stderr.
        raise SystemExit(4)
