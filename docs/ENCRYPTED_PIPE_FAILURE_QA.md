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