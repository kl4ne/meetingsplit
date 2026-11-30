# QA-only authenticated audio pipe failure safety

Status: focused Windows QA passed; draft PR #38 is open. No production integration.

- Branch/commit: `feature/encrypted-pipe-failure-safety` / `ffa5a64213f605a6069a330de969220622be0728`.
- Workflow: [46353063954](https://github.com/kl4ne/meetingsplit/actions/runs/46353063954), Windows Server 2022, Python 3.14.10 — **5 passed in 1.08 s**.
- Pinned LGPL FFmpeg/ffprobe test tools were prepared using the existing SHA-256-pinned helper.
- Coverage: concurrent stdout/stderr draining under backpressure; tampered footer never returns partial PCM; output bound; nonzero child exit; timeout and cancellation terminate the direct child; real synthetic WAV decode through FFmpeg stdin/stdout pipes.
- The synthetic mono 16 kHz s16le output matched the fixture exactly; the PCM adapter produced finite float32 samples with shape `(16000,)`.
- Main post-#37 Windows CI [46352949352](https://github.com/kl4ne/meetingsplit/actions/runs/46352949352) also completed successfully.

## Limits

QA-only, bounded in-memory input/output (64 MiB each), trusted executable only, no user audio, no plaintext temporary files. This is not Faster-Whisper model inference. It does not guarantee RAM/pagefile zeroization or arbitrary descendant cleanup, and it does not implement recovery keys, secure transient workspace, atomic encrypted publication, migration or production integration.

## Next gate

Run full PR #38 Windows regression and dependency audit; merge only if all required checks pass. Then perform one bounded synthetic Faster-Whisper inference proof with a pinned QA model. Keep `qa/release_gate.json` false and the installed 1.0.2 untouched.