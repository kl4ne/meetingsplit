# Continuidad — inferencia real cifrada aprobada — 30 nov. 2026

Run [46363164378](https://github.com/kl4ne/meetingsplit/actions/runs/46363164378) SUCCESS, commit `b7a05597385369c1a55685cca7ea4eafc06981a8`. Log JSON verificado: TTS sintético Microsoft David 7.044 s, 112698 muestras mono float32 16 kHz, pipe 0.064 s, Faster-Whisper 1.2.1 tiny CPU int8, inferencia 0.549 s, 3 segmentos, texto correcto (ten→10). SHA-256 del modelo coincide con el fijado. Artefacto JSON 15351027832, digest SHA-256 exterior fb8a37582ab04bcccc100d115f0fce0d0ca816eb398302206299ab6a93d558d1, disponible; evidencia del log y metadatos, ZIP no abierto independientemente. No audio del propietario ni archivo WAV plaintext creado por el harness; no prueba de pagefile/crash, GPU, reuniones largas o integración productiva.

El fallo anterior fue `ModuleNotFoundError: No module named 'qa'`, no HTTP 429; FFmpeg pasó. Corrección mediante `python -m` y preflight. Siguiente: PR de la corrección, CI requerido y fusionar solo si pasa, sin marcador de inferencia para no repetirla. Después inventario de rutas/checkpoints y diseño de recuperación/workspace seguro. `release_allowed=false`; versión instalada 1.0.2 intacta; 1.0.3 solo QA privada.

---

## Corrección del diagnóstico (30 Nov 2026)

Actual log for [46362103011](https://github.com/kl4ne/meetingsplit/actions/runs/46362103011), job 141659357657: pinned FFmpeg preparation succeeded. The Python script failed on `ModuleNotFoundError: No module named 'qa'` before TTS or model execution; no JSON artifact. Earlier HTTP 429 explanation is incorrect and superseded. Use module invocation from the repository root, preflight `--help`, and one focused run on `fix/encrypted-inference-module-entry`. No downloader change, production integration, or release approval.

# Encrypted audio to real Faster-Whisper inference — QA only

Status: PR #39 merged. The first inference workflow [#46362103011](https://github.com/kl4ne/meetingsplit/actions/runs/46362103011) stopped before TTS/model execution because GitHub returned HTTP 429 while downloading the pinned FFmpeg archive. No inference result exists yet. Next: add retry/cache to the pinned downloader and trigger one new bounded run. No production integration.

## Bounded proof

The workflow creates one short English TTS fixture using Windows System.Speech into a memory stream. Python captures the WAV bytes in memory; it does not write a plaintext audio file. The fixture is encrypted in memory with the QA v2 authenticated container, decrypted directly into pinned LGPL FFmpeg stdin, decoded/resampled to mono 16 kHz s16le PCM on stdout, converted to contiguous float32 NumPy, and passed directly to a real Faster-Whisper 1.2.1 `WhisperModel.transcribe` call.

QA model:
- Repository: https://huggingface.co/Systran/faster-whisper-tiny
- Pinned revision: `d90ca5fe260221311c53c58e660288d3deb8d356`
- Expected `model.bin` SHA-256: `dcb76c6586fc06cbdac6dd21f14cfd129cc4cdd9dce19bf4ffa62e59cbe6e6d1`
- License shown by the model repository: MIT.
- Runtime: Faster-Whisper 1.2.1, CTranslate2 4.6.2, CPU `int8`; this is a path/inference proof, not a production performance benchmark.

The test writes only a JSON QA report artifact. It uploads no audio or model weights and uses no owner recording.

## Acceptance

- TTS WAV is generated in memory and is 2–12 seconds, 16-bit PCM, mono or stereo.
- Encrypted container authenticates fully before decoded PCM is returned.
- PCM adapter returns finite, contiguous float32 at 16 kHz.
- Pinned model revision downloads and the model.bin SHA-256 matches.
- Actual `WhisperModel.transcribe(np.ndarray, ...)` returns a non-empty synthetic transcript.
- QA report records voice, model revision/hash, durations, detected language and transcript.

## Explicit limits

This uses the tiny model on CPU and one English synthetic fixture. It does not validate medium-model accuracy, NVIDIA GPU performance, diarization, natural-meeting quality, real job-runner path integration, checkpoint/resume, playback/export, secure transient workspace, recovery, atomic encrypted publication, metadata confidentiality or whole-app migration. Keep `qa/release_gate.json` at `release_allowed: false` and leave the owner's installed 1.0.2 untouched.