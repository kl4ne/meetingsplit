# Speaker alignment — first offline implementation

Date: 2026-11-28 US Eastern. Base main 0c6c675a4b405876d7296393a58406401e85a816, stability merge 8134ddbfb294c56ddfbffb59c1cf366539950e99. Post-merge Windows CI #46220732588 completed success, 389 passed / 2 skipped and 10 offline version checks; dependency audit skipped by design on main push, already passed in PR #10. Installed 1.0.1 unchanged.

## Implemented scope

Read docs/SPEAKER_DIARIZATION_PROPOSAL.md, HANDOFF.md and engine/transcription.py before implementing. The feature branch adds engine/speaker_alignment.py (commit 1f3309e39bceb20684aa6cd52bef20ca599943d1), independent of production inference and exports. It accepts existing transcript rows with start/end/text/part and supplied global speaker intervals with start/end/speaker. Original-recording seconds, finite nonnegative bounds, strict positive duration. No model, network, audio reading, voiceprints, named-person identification or dependency changes.

Produces separate schema-1 rows with source index, deep copy of original row, recording-local label, status, temporal coverage, overlap fraction and candidate labels. Normalizes supplied opaque labels in chronological first appearance order, ties deterministic by input label order after sort. Assumes provider labels are globally consistent; it does not link independently clustered windows. Union per speaker prevents duplicate fragment durations inflating coverage. Preserves original row order, text and timestamps; does not split a transcript row across speakers because persisted rows lack word-level timings.

Statuses: assigned only if one distinct speaker covers at least 80% (configurable initial engineering threshold, not calibrated confidence); partial for insufficient single-speaker coverage; unknown for no supplied turn; mixed for sequential distinct speakers in one row; overlap for simultaneous distinct speakers. Ambiguous statuses do not choose a speaker. Numerical tolerance 1e-9; not an accuracy claim. No real-person names or aliases implemented yet.

## Evidence

tests/test_speaker_alignment.py commit 93a4fa353c7d72f0c4f3476583a7ea82d5847f0f covers global label continuity across clip boundaries, unsorted/nested rows, exact preservation, bilingual synthetic text, sequential/overlapping speech, duplicate fragments, silence, boundary contact, invalid timestamps/labels/thresholds, and 7200 synthetic rows/turns on a four-hour timeline. This is a timeline calculation workload, not audio or model performance. Focused Windows workflow commit 458de3f76f05c20f35dec142a3e25d94970443c8, run [46220978770](https://github.com/kl4ne/meetingsplit/actions/runs/46220978770), in progress at initial checkpoint, executes only pytest and existing clip planning regressions. No downloads of models, native package, GPU/CPU inference or private data.

## Next step

Confirm exact terminal logs. Then review viable offline diarization models from current upstream documentation, exact weights and licenses, runtime compatibility (including Python 3.14 vs isolated alternative), hardware and consent. Choose no model until these constraints are evaluated. Establish independent reference audio and metrics including speaker continuity, overlap/unknown cases, DER and resource usage before one bounded comparative test. Do not call alignment real diarization; do not add UI/export changes or force a transcription rerun. Preserve main, release gate, Ollama, old installed 1.0.1. 

## Terminal verification

Run #46220978770, job 141215378076, completed success. Exact log: 2026-11-29T03:34:46.3373043Z 31 passed in 0.11s. No inference or new package. Next model feasibility review only. Main unchanged; no merge of prototype. The default 80% is provisional and will require empirical calibration.
