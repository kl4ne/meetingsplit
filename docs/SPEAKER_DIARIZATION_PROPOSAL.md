# Next feature proposal — local speaker diarization

Status: design only, 2026-11-28 Eastern. Stability PR #10 has now been merged; implement only on an isolated feature branch after verifying main CI. No model/provider chosen, no dependency or downloads, no version bump or application build. Preserve existing 1.0.1 private installation and optional Ollama; minutes investigation remains paused.

## Current source contract

Reviewed exact consolidated source 836203e7305d2bc8455667e85ee2424c0ae92292. engine/transcription.py transcribe_clip obtains Whisper word timestamps and uses midpoint of original recording time to assign words to clip cores, avoiding overlap duplication. Persisted segment rows contain start/end in original-recording seconds, text and part number, NOT per-word timestamp arrays. engine/job.py sorts segment rows, exports complete and plain TXT, SRT and timestamp JSON; checkpoints are hashed. engine/planning.py defines core/export overlap. Diarization must not invalidate these existing outputs.

## Product behavior proposal

- Optional local speaker separation, disabled by default, independent of Ollama. Labels such as Speaker 1 / Hablante 1 distinguish speakers; they are not identity recognition. Names are user-entered aliases only. No voiceprint registry or automatic identification of named individuals.
- Prefer one globally consistent timeline for the original recording (or validated cross-window linking), not assigning speaker 1 anew to each cut. Time alignment with the original source offsets must be verified.
- Separate speaker-aware JSON/TXT exports; preserve original plain and timestamped transcripts, SRT, audio and hashes. Explicitly mark ambiguous, overlapping and unknown speaker intervals rather than guess. A segment spanning multiple speakers cannot be reliably split into words using the currently persisted row alone. A later explicitly designed word-level sidecar may be needed; no forced transcription rerun for existing files. Do not alter plain-text export contract.
- Local-only inference, offline after explicit optional component provisioning, CPU fallback and isolated worker. Do not use cloud audio transfer, require credentials in source, download model automatically, or embed new runtimes without review. Failure/cancellation must preserve existing exports and completed work. Add optional output membership to explicit archive allowlist and UI index only once supported.

## Acceptance before choosing or shipping a model

1. Research current offline-compatible candidates and verify exact model weights/license, redistribution, Windows Python 3.14 compatibility or isolated runtime feasibility, CPU/GPU dependencies and consent requirements. Do not pick solely from marketing or install without authorization.
2. Define independent annotated synthetic or consented public fixture: at least two distinct speakers across clip boundaries, same speaker returning after silence, overlapping speech, ES/EN code-switch, short turns, and uncertain intervals. No private church audio on CI.
3. First implement pure timeline alignment and tests using supplied synthetic speaker intervals; measure assignment, uncertainty, gap handling, overlapping labels, and exact transcript preservation. This is not yet automatic speaker detection.
4. Evaluate one bounded local model comparison with predeclared diarization error metric and speaker-count/label continuity, measured time and peak RAM/VRAM on representative input. No endless model experiments. Stop if compatibility/privacy/license or material accuracy fails; no forced owner testing.
5. Integrate optionally only after meaningful evidence. Run regression, then separately authorize private build/hardware QA. Native licensing and public distribution remain separate gates.

This plan is a proposal, not completed diarization or an approved dependency/model selection.

## Reactivation authorized — 2026-11-29

Owner explicitly requests resuming diarization, preserving optional Ollama and private 1.0.2. Previous Sherpa/CAM++ run 46222076719 failed fixed DER gate (47.44% and 53.35%, 2/4 speakers); do not rerun unchanged or tune against those fixtures. Candidate for materially different bounded evaluation: official pyannote/speaker-diarization-community-1, CC BY 4.0, local offline mode, exclusive and overlap-aware diarization, reported improved clustering. Official weights gated; owner must personally accept model conditions and obtain access, no bypass or request to send token in chat. Source https://huggingface.co/pyannote/speaker-diarization-community-1 . Separate optional runtime, compatibility and native notices not yet verified. NVIDIA Sortformer v1 is not preferred for intended free business-capable app because CC BY-NC 4.0 and four-speaker cap (https://huggingface.co/nvidia/diar_sortformer_4spk-v1). No model selection for production, downloads, inference, or package. Start isolated offline adapter and synthetic contract QA, then pinned environment and independent real/public consented annotated evaluation. Keep speaker labels anonymous, aliases manually assigned; preserve original transcript. Keep public release gate false.


## Bounded Community-1 evaluation package prepared — 30 November 2026

The owner-side model access and fixed five-file manifest were verified. A standalone Windows CPU trial bundle was assembled on `feature/speaker-community1-evaluation`; workflow [46331678851](https://github.com/kl4ne/meetingsplit/actions/runs/46331678851) uploaded artifact 15338620780. Its inner ZIP SHA-256 is `74a4a7e9935a5438708e0403c77671dfa6112d184c5bb1c367a20006dede00be`. Independent verification confirmed clean CRC, all 16 embedded file hashes, six Python modules compiling, and the local `qa` package marker preventing imports from an older external package. Windows PowerShell 5.1 parsing and focused CI passed.

This package is strictly evaluation-only. It performs one offline CPU inference on a fixed 120-second public AMI fixture, then computes DER, real-time factor and peak working set. No actual inference result exists yet. The sole next evidence is the owner's ASUS output `resultado-community1.json`; review it against the predeclared thresholds before considering any optional integration. Do not request another synthetic run, audio, model weights or credentials. The viewer/sidecar plumbing already in main remains inert without a valid sidecar. Preserve 1.0.2, Ollama and the release gate.
