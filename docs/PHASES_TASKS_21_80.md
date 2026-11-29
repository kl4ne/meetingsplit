# Phase plan — continuation batch, tasks 21–80

Owner requested the next 60 tasks, continuing the original five-phase sequence. Base main 0c6c675a4b405876d7296393a58406401e85a816; prior batch ended 25c114d. Speaker trial NO-GO preserved at 7262284; no more model experiments. The 60 tasks below are an engineering breakdown, not a claim that 60 are completed. No public release, package, version bump or main merge.

Status key: DONE = concrete work completed; CODE = implemented in the branch, integration acceptance pending; RUN = actual test executing; OPEN = remaining or blocked. Do not promote CODE to user-installed availability. Tasks with synthetic or mock evidence are not real speech/physical-machine validation.

| # | Task | Status / evidence |
|---:|---|---|
| 21 | Recheck exact previous checkpoint and terminal focused result | DONE 25c114d / 41 pass |
| 22 | Inspect production job validation and original timestamps | DONE |
| 23 | Inspect resume signature and checkpoint rules | DONE |
| 24 | Inspect archive selection and publication | DONE |
| 25 | Inspect native bridge and results allowlist | DONE |
| 26 | Inspect bilingual controls and browser QA contract | DONE |
| 27 | Define explicit audio option validation | CODE b70e2d7 |
| 28 | Preserve legacy signature when options off | CODE b70e2d7 / 85ebb8f |
| 29 | Reject unsupported option types and noise values | CODE b70e2d7 |
| 30 | Integrate fixed cuts into original timeline | CODE 85ebb8f |
| 31 | Skip redundant silence scan for fixed cuts | CODE 85ebb8f |
| 32 | Retain default silence-aware planning | CODE 85ebb8f |
| 33 | Opt-in normalized WAV as separate output | CODE b70e2d7 |
| 34 | Opt-in gentle/moderate noise-reduced WAV | CODE b70e2d7 |
| 35 | Combine both without altering original transcription | CODE b70e2d7 / 85ebb8f |
| 36 | Create non-destructive silence review JSON | CODE b70e2d7 |
| 37 | Record detection threshold and candidate intervals | CODE dac6f8b |
| 38 | Record proposed shortened duration and removed seconds | CODE dac6f8b |
| 39 | Flag review required and quiet-speech risk | CODE dac6f8b |
| 40 | Bind each optional output to original source SHA256 | CODE b70e2d7 |
| 41 | Record exact optional output digest | CODE b70e2d7 |
| 42 | Persist receipt after output creation | CODE b70e2d7 |
| 43 | Verify and reuse recorded copy on resume | CODE b70e2d7 |
| 44 | Preserve unrecorded interrupted files without adopting | CODE b70e2d7 |
| 45 | Refuse unexpected manifest output names | CODE b70e2d7 |
| 46 | Verify optional output before retrying minutes | CODE 85ebb8f / dac6f8b |
| 47 | Include only recorded optional files in ZIP | CODE 85ebb8f |
| 48 | Classify enhanced WAV in ZIP Audio | CODE c2dc292 |
| 49 | Include known receipt hashes in pending archive | CODE 85ebb8f |
| 50 | Guard standard WAV size limit for quality copy | CODE dac6f8b |
| 51 | Guard standard WAV size limit for listening copy | CODE dac6f8b |
| 52 | Add expandable advanced audio settings | CODE c2dc292 |
| 53 | Add bilingual fixed/silence split selector | CODE c2dc292 |
| 54 | Add bilingual noise reduction selector | CODE c2dc292 |
| 55 | Add normalization opt-in checkbox | CODE c2dc292 |
| 56 | Add silence review opt-in checkbox | CODE c2dc292 |
| 57 | Wire new values into native job payload | CODE c2dc292 |
| 58 | Warn about disk size and speech effects | CODE c2dc292 |
| 59 | Translate labels, progress and result labels | CODE c2dc292 |
| 60 | Expose only manifest-recorded optional files in native result index | CODE c2dc292 |
| 61 | Restrict optional file opening to known recorded names | CODE c2dc292 |
| 62 | Fix missing plain-text result button in browser allowlist | CODE c2dc292 |
| 63 | Regenerate standalone preview from exact UI sources | CODE c2dc292 |
| 64 | Add integration regression for default signature, invalid config | DONE test source 0913a34; run pending |
| 65 | Add real FFmpeg optional output and ZIP test | DONE test source 0913a34; run pending |
| 66 | Add mocked transcription original-input test | DONE test source 0913a34; run pending |
| 67 | Add interrupted job recovery and tamper tests | DONE test source 0913a34; run pending |
| 68 | Add low-disk and encoding interruption fault tests | DONE test source 0913a34; run pending |
| 69 | Add bilingual bridge payload and results browser test | DONE test source 4d66fc2; run pending |
| 70 | Add real synthetic timing and anti-phase stereo tests | DONE test source 118d6d8; run pending |
| 71 | Wire browser-specific regression into standard CI | CODE dac6f8b |
| 72 | Execute complete Windows engine and browser regression | RUN #46223889016 at cd3b364 |
| 73 | Inspect terminal logs and repair demonstrated regressions | OPEN |
| 74 | Measure actual human-voice intelligibility/noise reduction against independent reference | OPEN; no private audio |
| 75 | Add reviewed interval selection and actual listening-copy integration | OPEN; JSON proposal only in app |
| 76 | Validate long recording processing, disk/RIFF behavior, measured native filter performance | OPEN |
| 77 | Prepare source-only PR and close phase 2 after final acceptance | OPEN |
| 78 | Continue phase 3 participant/editor/player roadmap without reopening failed diarization automatically | OPEN |
| 79 | Design interchangeable AI providers after earlier phase gates | OPEN; keep Ollama paused |
| 80 | Complete native legal/security, physical installer/signing and public release acceptance | OPEN; separate explicit release authorization |

## Safety and scope

The enhanced WAV and silence-review JSON are optional outputs, generated separately from the existing original-based split/transcript. No automatic silence removal in GUI; the independent PCM listening-copy function remains a prototype. Normalization is sample-peak, not perceived-loudness or speech-quality certification. Original exporter still uses its original mono settings; the new quality copy preserves stereo. Denoising may harm quiet speech, and measured synthetic onset does not prove human speech accuracy. Default settings, original signature, Whisper, Ollama and version unchanged. Test environment uses Chocolatey FFmpeg, not exact shipped LGPL native build. Full regression in progress; do not merge yet. No changes to main or installed 1.0.1. Native release gate remains false.

Evidence: branch feature/audio-quality-phase2, integration source cd3b36435baf9550119c92da431bb2b7b11c5c8a, [run #46223889016](https://github.com/kl4ne/meetingsplit/actions/runs/46223889016). Next verify logs, repair only concrete failure, then finish actual review/listening and human/long-audio acceptance before claiming phase 2 complete.

## 2026-11-29 — concrete phase closure progress

Previous full regression #46223889016 job 141224474832 succeeded: 436 passed, 2 skipped; synthetic timing test 4 passed, 10 PowerShell checks; browser 12 passed. Filter onset measurements: normalization 0 s, noise reduction 6 dB 0.025 s, combined 0.0249375 s on a synthetic transient. This is why enhanced copies remain separate and original timestamps/transcription input are unchanged. Tasks 72–73 complete; tasks 27–63 and 71 pass the integrated regression scope, not frozen-binary acceptance.

Task 75: implemented reviewed listening-copy creation engine/audio_review.py (8692d09); verifies complete job, plan/source SHA-256, explicit valid unique selection; stages separate WAV+sample-frame map as a directory and publishes independently, no mutation of original manifest/ZIP. Native Qt dialog (3878db6) defaults all unchecked, provides user-initiated opening of original in audio player, warns about quiet speech, takes selected original PCM WAV and submits worker; bilingual results button and preview (0cd4764); cancel supported. Engine tests c10020a, browser contract 8cb3bc5. The output is a new ESCUCHA_REVISADA-<unique id> folder inside original job; not part of already completed ZIP. Scope limited to original mono/stereo PCM WAV; no automatic silence deletion, no MP3/M4A listening-copy conversion, no integrated waveform preview, no claim of native GUI QA until exercised. Task 75 implemented, targeted verification pending.

Task 76: real four-hour 8 kHz mono synthetic PCM normalization and explicitly selected silent-interval copy workload qa/audio_four_hour_workload.py c4607d2; exact sample counts and original/output SHA-256 checked, no human speech, no long denoising, no memory benchmark, no audio uploads. Run #46224328278, source 8e1859a, queued at launch; [review and long-audio QA](https://github.com/kl4ne/meetingsplit/actions/runs/46224328278). Native LGPL build and human speech intelligibility still require separate evidence. No new dependencies in product, packaging, version bump, main merge or Ollama/speaker inference. Task 74, 77–80 remain open. Next: inspect terminal tests and resolve concrete failures; use independent consented/licensed speech for listening acceptance before using filters for transcription (not planned at present); do not imply phase complete until reviewed. Preserve installed 1.0.1 and main.

### Terminal reviewed-copy and long-audio evidence

Run #46224328278 succeeded in both jobs: review 141225854785, 12 passed in .49 s; browser 9 passed in 14.57 s. Long audio job 141225854996 reported 14,400 s mono 8 kHz PCM, original 230400044 bytes, normalized 345600102 bytes, reviewed copy 193920044 bytes, normalization 9.5274729 s, copy .74928 s, 96,960,000 retained / 18,240,000 removed frames = 12,120 s retained / 2,280 s removed; original and both outputs verified by SHA-256. Measured on GitHub Windows runner, no general speed guarantee. This is actual four-hour synthetic audio processing, not long speech transcription, denoising or frozen app acceptance. Task 76 validated in this narrow scope. Task 75 engine/browser passed; native widget contract tests 59c381b and workflow 8c3ae26, run #46224454830 pending at checkpoint. Three native cases use actual Qt widget objects but mock the dialog execution and file selection/worker dispatch; not an actual human or packaged-app interaction. Tasks 74 and 77–80 remain open; no misleading closure. Next: check native result, prepare a consolidated source PR without temporary QA workflows; keep enhanced audio as separate optional copy, no model experiments. Human speech quality remains unvalidated and must be disclosed; no new binary or merge of phase 2 yet.

### Native terminal verification and integration candidate

Windows run #46224454830 job 141226242310 completed success: 3 passed in 3.04s, real Qt widget objects with simulated dialog actions. No physical-machine or packaged GUI acceptance. Task 75 validated within engine/browser/native-widget scope. Consolidation branch integrate/audio-phase2 based on exact main 0c6c675 copies tested files, excludes four temporary QA workflows; final standard PR CI required. Human speech intelligibility, long denoising, exact shipped LGPL filter performance, RF64 support, and native distribution/legal gates remain open. Do not imply all phase 2 scope complete or change installed 1.0.1. Speaker model no-go remains paused.

### Source integration of phase 2

PR #11 exact head 7768db9f4bfe5e8624e72feb8c66e8c2d773c0ec final run #46224826533 completed success: 451 passed, 2 skipped in 26.49s; 12 browser passed in 17.80s; 10 version checks; dependency audit no broken requirements/no known vulnerabilities. Owner directed continuation of integration; PR merged and main verified a9fba7bd8585ad79be245baf868781f1138be27d. Main automatic tests-only run #46225013154 in progress. Task 77 source integration complete, not binary or whole phase acceptance. Task 74 human voice quality still open; optional output only. Task 78 proceeds via manual editor/player; failed diarization remains frozen. Tasks 79–80 open. No model inference or package, no version or release gate changes. Prior installed 1.0.1 unchanged.
