"""Synthetic real-model QA worker using approved private framed transport."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import math
import os
import sys
import threading

from qa.private_inference_ipc import (
    REQUEST, RESPONSE, ERROR, read_frame, write_frame, _watch_owner,
)
from qa.faster_whisper_memory_audio import pcm_s16le_to_float32
from qa.run_encrypted_faster_whisper_inference import MODEL_BIN_SHA256, sha256_file


def serve(owner):
    threading.Thread(target=_watch_owner, args=(owner,), daemon=True).start()
    source, sink = sys.stdin.buffer, sys.stdout.buffer
    model = None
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
        try:
            if op == b"L" and model is None:
                from faster_whisper import WhisperModel, __version__
                directory = Path(data.decode("utf-8"))
                if __version__ != "1.2.1" or sha256_file(directory / "model.bin") != MODEL_BIN_SHA256:
                    raise ValueError("Model identity mismatch")
                model = WhisperModel(str(directory), device="cpu", compute_type="int8", cpu_threads=2, num_workers=1)
                result = b"ready"
            elif op == b"P" and model is not None:
                from qa.encrypted_window_contract import execute
                result = json.dumps(execute(model,data), ensure_ascii=False).encode("utf-8")
            elif op == b"W" and model is not None:
                waveform = pcm_s16le_to_float32(data)
                if not 0 < waveform.size <= 60 * 16000:
                    raise ValueError("Waveform outside bound")
                segments, _ = model.transcribe(waveform, language="en", task="transcribe",
                    beam_size=1, vad_filter=False, condition_on_previous_text=False, word_timestamps=False)
                rows = []
                for seg in segments:
                    start, end = float(seg.start), float(seg.end)
                    if not math.isfinite(start) or not math.isfinite(end):
                        raise ValueError("Invalid segment time")
                    rows.append({"start": start, "end": end, "text": seg.text.strip()})
                result = json.dumps({"rows": rows, "sha256": hashlib.sha256(data).hexdigest()}, ensure_ascii=False).encode("utf-8")
            else:
                raise ValueError("Unsupported operation")
            write_frame(sink, RESPONSE, ident, result)
        except Exception:
            write_frame(sink, ERROR, ident, b"worker rejected operation")
            return 5


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "--worker":
        raise SystemExit(2)
    try:
        raise SystemExit(serve(int(sys.argv[2])))
    except Exception:
        raise SystemExit(4)
