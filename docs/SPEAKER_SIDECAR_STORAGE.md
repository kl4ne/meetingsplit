# Speaker diarization sidecar storage

Status: isolated implementation only. Not integrated into the application UI, result archive, installer or production workflow.

## Purpose

Persist speaker alignment as a separate, immutable result tied to the SHA-256 of the completed original transcript. The source audio, transcript aggregate, per-part transcript checkpoints, manual transcript revisions and existing result ZIP are never modified.

## Storage contract

- One directory per exact sidecar content hash: `DIARIZACION-<24 hex>`.
- Contains only `SPEAKER_ALIGNMENT.json` and `SPEAKER_ALIGNMENT_RECEIPT.json`.
- Receipt binds sidecar SHA-256, source transcript SHA-256, model and model revision.
- Save takes the existing job lock, checks the original transcript snapshot before and immediately before publication, stages in the same job folder and atomically renames.
- Identical sidecar saves are idempotent. A changed result creates a new immutable directory. Existing content is never overwritten.
- Load rechecks the receipt, source transcript checkpoint, segment count, exact original timestamps and part numbers, speaker IDs, statuses and candidate coverage.
- Sidecar stores no transcript text, names, audio, local paths or tokens.
- Uncertain, mixed, overlap and unassigned segments cannot force a speaker ID.
- Existing `engine.job._job_archive_names` allowlist intentionally excludes diarization directories. The new test locks this privacy boundary.

## Validation

Windows 2022 / Python 3.13 CI run 46332945390: 63 tests passed, including existing transcript editor regression tests. Coverage includes round-trip, idempotency, tampering, stale transcript, invalid labels, text omission, original-file preservation, archive exclusion, overlap and mixed cases.

## Remaining gates

This is persistence and alignment plumbing, not proof of speaker-detection accuracy. The owner-side Community-1 CPU inference on the fixed AMI benchmark remains unrun in this environment. No main merge, UI activation, archive inclusion, installer build or public release until DER/performance and native security/licensing gates pass.


## Hardened validation — 30 November 2026

Schema validation now rejects unhashable/malformed speaker IDs and statuses, speaker first-seen times inconsistent with model turns, durations shorter than the source transcript, and inconsistent coverage thresholds. Latest Windows 2022 / Python 3.13 run 46333261130 succeeded: 67 tests passed, including the existing transcript editor regression suite. One initial focused test used an invalid short-duration fixture (speaker turn itself exceeded duration); the fixture was corrected to isolate the transcript-duration guard, then the full suite passed.
