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

The bounded real Faster-Whisper inference proof is now PR #39 (CI #46361334550 in progress). Merge only after required checks pass, using the documented workflow marker; then inspect the synthetic-only JSON report. Keep `qa/release_gate.json` false and the installed 1.0.2 untouched.