# Phase 2 — 20-task execution ledger

Date: 2026-11-28 Eastern. Owner requested continuing next 20 tasks in original plan order. Main base 0c6c675a4b405876d7296393a58406401e85a816; installed 1.0.1 untouched. Prior stability CI passed. Speaker research frozen in feature/speaker-alignment-offline at 72622848ca7c8011e8917018cb5e8bd3808772de; exact CPU result failed DER acceptance (47.44%, 53.35%, 2/4 speakers). No further Ollama or diarization inference. These 20 work items are operational subdivisions chosen for this batch, not a claim all original phases have been completed.

| # | Work item | Initial status / evidence |
|---:|---|---|
| 1 | Record speaker model no-go and preserve history | Done, 7262284 |
| 2 | Start audio phase on isolated verified main base | Done, feature/audio-quality-phase2 |
| 3 | Audit current audio pipeline, clip/core plan, source offsets and resume entry points | Done; engine/audio.py, planning.py and job.py inspected; existing defaults unchanged |
| 4 | Inspect duration, sampling rate, channels and layout | Implemented engine/audio_quality.py |
| 5 | Measure sample peak of source audio | Implemented FFmpeg volumedetect; not LUFS or true peak |
| 6 | Calculate bounded gain and protect digital silence | Implemented provisional -3 dBFS target and +12 dB max gain; configurable |
| 7 | Create normalized separate WAV | Implemented |
| 8 | Create optional noise-reduced separate WAV | Implemented afftdn, 0–24 dB selected reduction, fixed initial noise floor -50 dB; no speech-quality acceptance |
| 9 | Combine noise reduction then global normalization | Implemented, intermediate local temporary WAV |
| 10 | Verify channel count, sampling rate, duration and output peak | Implemented; duration tolerance 50 ms, no sample-level filter latency claim |
| 11 | Protect source and avoid overwriting destination | Implemented SHA256 before/after, exclusive staging and no-clobber publication |
| 12 | Preflight disk capacity and honor cancellation | Implemented; tests for cancellation; disk-full fault injection pending |
| 13 | Fixed-duration split mode with maximum exported duration | Implemented engine/audio_timeline.py |
| 14 | Silence-aware split mode with full core coverage and overlap cap | Implemented using existing planner, no default change |
| 15 | Normalize detected silence intervals and build retained-time map | Implemented |
| 16 | Map edited copy intervals back to separate original spans | Implemented |
| 17 | Actual sample-preserving derived PCM listening copy | Implemented engine/audio_listening.py; mono/stereo PCM WAV only; explicitly provided silence ranges; not original transcript source |
| 18 | Focused synthetic + real FFmpeg Windows regression | Run #46223292626, in progress at checkpoint |
| 19 | Record scope, code commits, acceptance and continuity | Done in this ledger |
| 20 | Production opt-in integration, bilingual controls, resume/manifest/archive and final full regression | Pending; do not merge or claim user-visible feature until validated |

Code commits: audio quality 607cc768ea2aa5baa3df3be2fb0092caae76e94d and 8aa0f88f6a2ced4c69385f79e3c19564ebcfb4c2; timeline 0023a933156ff6d1bf49cb3dae67eef192486cd4; listening copy ac5aff11c2508b2cda88505dced60380dacecc69 and e074b08c2e62667c2d623c237b1a91f93379a29e. Tests 4dbc194f393229971de454db291fbb91d6f7a695. Workflow 05ba1a71e4cb61fd93bd2a0a813c683742f2d6c0, [run #46223292626](https://github.com/kl4ne/meetingsplit/actions/runs/46223292626). No app build, packaging, private audio, inference, dependency changes, model experiments or release changes.

## Important limits and next integration design

The modules are independently callable Python prototypes; the existing GUI/job never calls them yet. Do not label features as shipped. Current input duration check for filters does not guarantee zero sample delay or speech intelligibility; measure impulse/onset lag and voice preservation before transcribing processed copies. Denoising can suppress speech and normalization can raise background noise; use explicit opt-in and preview. Current source split engine converts to mono; preserving stereo in the new quality copy does not change that existing behavior. No automatic silence deletion; listening-copy ranges must be reviewed/selected, with padding, frame mapping and separate provenance. Never feed time-shortened audio into existing original timeline without a validated map. For actual integration, extend resume signatures only for explicitly enabled settings; preserve legacy/default signature matching. Keep preprocessing source vs original source hashes and offsets distinct, record applied settings and output hash, use only generated explicit ZIP members, preserve originals on cancellation/failure. Validate disk-full, interrupted processing, source change, long audio, actual intelligibility and filter timing, bilingual UI and full regression before merging. Native legal/security and installer/physical acceptance remain open. No new executable until authorized. 

## Terminal focused result

Windows job 141222584004, run #46223292626, exact log: 2026-11-29T04:06:52.5464608Z 41 passed, 4 deselected in 5.44s. The focused test step passed. Validates real FFmpeg treatments on short synthetic stereo/silent/loud WAV, original bytes and sample-peak checks; flexible 4-hour planning (not 4-hour audio processing), derived PCM sample preservation and existing audio/staging contracts selected by workflow. Excluded IPC cases are not rerun. Does not establish filter delay, human voice intelligibility or GUI integration. Task 20 remains open. Keep branch separate; main and installed 1.0.1 unchanged.
