# Continuidad — inferencia real cifrada aprobada — 30 nov. 2026

Run [46363164378](https://github.com/kl4ne/meetingsplit/actions/runs/46363164378) SUCCESS, commit `b7a05597385369c1a55685cca7ea4eafc06981a8`. Log JSON verificado: TTS sintético Microsoft David 7.044 s, 112698 muestras mono float32 16 kHz, pipe 0.064 s, Faster-Whisper 1.2.1 tiny CPU int8, inferencia 0.549 s, 3 segmentos, texto correcto (ten→10). SHA-256 del modelo coincide con el fijado. Artefacto JSON 15351027832, digest SHA-256 exterior fb8a37582ab04bcccc100d115f0fce0d0ca816eb398302206299ab6a93d558d1, disponible; evidencia del log y metadatos, ZIP no abierto independientemente. No audio del propietario ni archivo WAV plaintext creado por el harness; no prueba de pagefile/crash, GPU, reuniones largas o integración productiva.

El fallo anterior fue `ModuleNotFoundError: No module named 'qa'`, no HTTP 429; FFmpeg pasó. Corrección mediante `python -m` y preflight. Siguiente: PR de la corrección, CI requerido y fusionar solo si pasa, sin marcador de inferencia para no repetirla. Después inventario de rutas/checkpoints y diseño de recuperación/workspace seguro. `release_allowed=false`; versión instalada 1.0.2 intacta; 1.0.3 solo QA privada.

---

## Corrección del diagnóstico (30 Nov 2026)

Actual log for [46362103011](https://github.com/kl4ne/meetingsplit/actions/runs/46362103011), job 141659357657: pinned FFmpeg preparation succeeded. The Python script failed on `ModuleNotFoundError: No module named 'qa'` before TTS or model execution; no JSON artifact. Earlier HTTP 429 explanation is incorrect and superseded. Use module invocation from the repository root, preflight `--help`, and one focused run on `fix/encrypted-inference-module-entry`. No downloader change, production integration, or release approval.

# QA-only authenticated audio pipe failure safety

Status: focused QA and full PR CI passed; PR #38 merged. Post-merge main CI is running. No production integration.

- Merge: PR [#38](https://github.com/kl4ne/meetingsplit/pull/38), commit `2dde27a6183fae3b594b1b45aae26ffbb223e6d5`.
- Focused Windows workflow [46353063954](https://github.com/kl4ne/meetingsplit/actions/runs/46353063954): **5 passed in 1.08 s**.
- Full PR Windows CI [46359483740](https://github.com/kl4ne/meetingsplit/actions/runs/46359483740): **832 passed, 17 skipped**; browser UI regression **17 passed**.
- Dependency audit: no known vulnerabilities; 0 distinct package/version/advisory rows.
- Synthetic mono 16 kHz WAV decoded through pinned LGPL FFmpeg/ffprobe stdin/stdout pipes; PCM matched exactly; float32 adapter produced finite shape `(16000,)`.
- Main post-merge CI [46360152967](https://github.com/kl4ne/meetingsplit/actions/runs/46360152967) passed: **832 passed, 17 skipped**.

## Limits

QA-only, bounded in-memory input/output (64 MiB each), trusted executable only, no user audio, no plaintext temporary files. This is not Faster-Whisper model inference. It does not guarantee RAM/pagefile zeroization or arbitrary descendant cleanup, and it does not implement recovery keys, secure transient workspace, atomic encrypted publication, migration or production integration.

## Next gate

PR #39 is merged and its main CI passed. First inference workflow #46362103011 stopped before TTS/model execution due HTTP 429 downloading the pinned FFmpeg archive. Next fix the downloader with bounded retries/cache and trigger one new proof using `[encrypted-inference-qa]`. Keep `qa/release_gate.json` false and the installed 1.0.2 untouched.