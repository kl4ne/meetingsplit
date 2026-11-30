# Speaker alignment contract — isolated implementation

Status: pure timeline contract only; no model inference and no production UI integration.

## Existing application contract

The current transcription engine persists rows as `start`, `end`, `text`, and `part`, measured in original-recording seconds. Word timestamps are used during clip-core deduplication but are not persisted in the transcript JSON. Existing editor revisions are immutable, hashed and separate from the original transcript. Therefore a speaker-aware sidecar must not attempt to split a transcript row's text by speaker: without stored word timings that would invent alignment.

## Implemented

`engine/speaker_alignment.py` accepts verified transcript rows and overlap-aware speaker intervals, and creates a separate sidecar tied to the exact source transcript SHA-256 and model revision.

- Speaker IDs remain anonymous model labels; no person identification or automatic names.
- Original time offsets and part numbers are preserved.
- One speaker is assigned only when coverage is at least 70% and every other speaker covers no more than 10% of the row.
- Simultaneous speech is marked `overlap`; sequential multiple-speaker rows are marked `mixed`; gaps are `unassigned`; insufficient evidence is `uncertain`.
- Intervals for the same speaker are unioned before coverage calculations, preventing double-counting.
- Original transcript rows are never mutated; the sidecar omits transcript text.

## Explicitly not done

- No pyannote model inference or DER acceptance is claimed by this contract.
- No production dependency, archive allowlist, editor UI, Word/PDF export or package changes.
- No speaker names/aliases; manual aliases can be a later opt-in UI decision.
- No main merge until the owner-side CPU benchmark produces a reviewed result and licensing/security review permits integration.

## Tests

Synthetic unit tests cover single-speaker assignment, sequential mixed turns, simultaneous overlap, gaps, uncertain intervals, duplicated same-speaker turns, invalid timestamps, source hash binding, cross-clip offsets, no mutation and no transcript-text disclosure. This test suite measures alignment behavior only, not diarization accuracy.

## CI result — 30 November 2026

Run 46332297343 succeeded on Windows 2022 / Python 3.13 x64: 27 focused tests passed. This is pure alignment-contract QA with synthetic intervals; it is not a Community-1 inference, DER benchmark or production acceptance. Branch is based on current main dfa6606 and remains isolated pending the owner-side model result.
