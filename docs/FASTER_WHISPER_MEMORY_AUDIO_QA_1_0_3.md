# Faster-Whisper memory waveform adapter — QA-only proof

Date: 30 Nov 2026
Branch: feature/faster-whisper-memory-audio
Focused Windows run: [46351617047](https://github.com/kl4ne/meetingsplit/actions/runs/46351617047), 5 passed.

## Verified path

1. Meeting audio is stored in the QA-only v2 authenticated streaming container.
2. The container decrypts authenticated chunks into FFmpeg stdin (`pipe:0`).
3. FFmpeg decodes/resamples to mono 16 kHz signed 16-bit PCM and writes stdout (`pipe:1`).
4. The adapter converts little-endian s16 PCM to contiguous float32 NumPy samples using the same normalization as Faster-Whisper's `decode_audio`: `astype(float32) / 32768.0`.
5. Faster-Whisper 1.2.1's `WhisperModel.transcribe` annotation accepts `np.ndarray` and its implementation bypasses `decode_audio` for ndarray inputs.

Upstream pinned source:
- https://github.com/SYSTRAN/faster-whisper/blob/v1.2.1/faster_whisper/transcribe.py (audio annotation and ndarray bypass around lines 254–388)
- https://github.com/SYSTRAN/faster-whisper/blob/v1.2.1/faster_whisper/audio.py (s16 to float32 normalization)

## Scope and limitations

This is a QA adapter only; it does not load model weights or run actual transcription. It proves that the encrypted pipe can produce the waveform type Faster-Whisper 1.2.1 accepts without a plaintext intermediate file. It is not integrated into MeetingSplit's real job runner, silence detection, clip timeline, resume checkpoints, playback, batch queue or exports. No actual GPU/CPU transcription performance, cancellation behavior, diarization or transcript equivalence has been tested.

The complete app still stores other personal data and artifacts in plaintext. This does not clear privacy/security gates; keep `release_allowed=false`.
