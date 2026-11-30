"""QA-only PCM pipe to Faster-Whisper float32 ndarray adapter."""
from __future__ import annotations

import numpy as np

SAMPLE_RATE = 16000
CHANNELS = 1


def pcm_s16le_to_float32(
    pcm: bytes,
    *,
    sample_rate: int = SAMPLE_RATE,
    channels: int = CHANNELS,
) -> np.ndarray:
    """Convert mono 16 kHz signed 16-bit little-endian PCM like faster-whisper.

    Faster-Whisper 1.2.1 accepts a 1-D float32 ndarray at its model sampling
    rate and bypasses its path/file decode step for ndarray inputs.
    """
    if not isinstance(pcm, bytes):
        raise TypeError("PCM must be bytes")
    if sample_rate != SAMPLE_RATE:
        raise ValueError("Faster-Whisper expects 16 kHz audio")
    if channels != CHANNELS:
        raise ValueError("This adapter requires mono PCM")
    if len(pcm) % 2:
        raise ValueError("PCM byte count must be even")
    if not pcm:
        raise ValueError("PCM cannot be empty")
    audio = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / 32768.0
    audio = np.ascontiguousarray(audio, dtype=np.float32)
    if audio.ndim != 1 or not np.isfinite(audio).all():
        raise ValueError("Decoded audio is not a finite mono waveform")
    if np.any(audio < -1.0) or np.any(audio > 1.0):
        raise ValueError("Normalized PCM is outside [-1, 1]")
    return audio
