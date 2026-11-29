# Stability and security audit — MeetingSplit 1.0.1

Date: 2026-11-28 (US Eastern). Baseline: main 9cf5e17db437c48db1ed0d0c04058b3c142fc361. Owner authorized beginning the stability phase. Preserve installed 1.0.1, its private portable/Setup, transcription with and without timestamps, NVIDIA/CPU, and optional Ollama (editorial experiments remain paused). No new version, model inference, package, release or merge authorized by this audit.

## Reuse verified baseline

Read HANDOFF.md, MASTER_STATUS.md, docs/RELEASE_1_0_1.md, docs/MINUTES_FUTURE_HANDOFF.md and docs/THIRD_PARTY_REVIEW.md. The 1.0.1 owner build #46204999395 succeeded (359 tests / 2 skipped, installer smoke, frozen UI and matching payload). PR #9 #46216294471 passed Windows/browser and Python dependency-audit jobs; main merge #46216499270 passed Windows (dependency audit PR-only). These are historical results, not a fresh CVE or frozen native audit. Owner-use package evidence includes synthetic ~1 h and ~4 h splits and short CPU speech transcription, not full 1.0.1 ASUS hardware acceptance. Do not repeat these tests just to reproduce counts.

## First repair — ZIP staging

Confirmed against exact baseline blob engine/output.py cc799d1d281eb1f4a32b123094f0d3d4bc1e9c6c. The fixed temporary archive name could overwrite an existing linked file. Reproduced with temporary synthetic files only, without a meeting or model. Before repair: 2 link-case regression failures, 2 cancellation/replacement checks passed. Fix uses an exclusive unique temporary file opened through its descriptor, same directory as target, closed before atomic replacement; preserves existing output layout, ZIP64, cancellation and previous target on failure. No change to files selected for archive membership or to transcription.

Local Linux Python 3.13.5: 6 passed (existing test_output.py and new test_zip_staging.py, both hardlink/symlink cases supported here, plus cancellation and replacement failure). Exact tested code and test blobs verified in GitHub: f8bb8bbb21400d0fb329eaa8dd8a721481e4d9e1 and 0a126b0b65f7a2c6d75bf6095e8210776bb22703. Repair commit 6f80623aac38ac9df97485606e731e3d0bde141b; tests 95d0967bdcc4f0c49e3536d06f26ec8cf4474c9f. Windows-focused run [46218541130](https://github.com/kl4ne/meetingsplit/actions/runs/46218541130), exact source 19dad4d30835f6554b50b3ab2bea3034b2effd74, in progress at this checkpoint. Only pytest and ZIP tests, no native builds/model downloads, no private data. Symlink case may skip on Windows lacking privileges; report skips honestly. Not a comprehensive defense against concurrent hostile local modifications or an audit of every file writer. Do not merge without review; the isolated workflow is QA-only and need not enter main.

## Remaining review priorities (not accepted as resolved)

1. Packaging workflow: main .github/workflows/windows-build.yml manual installer QA branch still expects and uploads 0.8.6 filenames, although current metadata is 1.0.1. It also contains manual unencrypted binary upload paths on a public repository, contrary to current owner-only delivery policy if used. These manual steps were skipped in PR/main CI. Do not execute that packaging path; design a separate version-aware, fail-closed fix with distribution-policy checks and tests, no build needed to prove the filename/policy logic.
2. Audit audio staging (engine/audio.py), worker IPC (engine/inference_worker.py), manifests, archive member selection and resume: source review shows other predictable temporary names and archive inclusion of ordinary extra files. Some paths have existing guards. These are review candidates, not confirmed vulnerabilities until reproduced. Protect against unwanted overwrites and accidental inclusion of unrelated files; do not silently change documented export behavior or remove legitimate outputs. Work one focused regression at a time.
3. Native dependencies: existing docs/THIRD_PARTY_REVIEW.md identifies Qt WebEngine/Chromium notices, bundled cuDNN, LGPL FFmpeg/PyAV exact sources/build configuration and redistribution rights. Python audit success is not native security or legal clearance. Need inventory from exact 1.0.1 package and qualified review; do not retrieve/decrypt owner-only packages or publish private keys without authorization. release_allowed remains false.
4. UI and documented capacity: reconcile older three-hour copy with the engine's four-hour cap and exact synthetic split evidence; a four-hour split does not certify four-hour transcription. Review stereo-to-mono cancellation risk and actual hardware limits before changing behavior. No automatic audio normalization/noise reduction or silence removal during stability phase.
5. Windows-specific recovery and hardware: only new targeted tests for a reproduced defect; full physical ASUS validation, interactive installer cancellation, optional component interruptions and legal/security review remain open. No need for owner to repeat current trials during source audit.
6. Feature phase later: speaker diarization only after stability checks; user has not selected a model or authorized a download, cloud transfer or new dependencies. Keep manual names separate from speaker labels and preserve source audio/text.

## Next checkpoint

Read Windows focused run result and logs, record exact passed/skipped counts; review the isolated patch before any integration. Keep main unchanged and Ollama paused. No claims of full project security, no release gate changes. Then prioritize manual packaging safety and remaining file-integrity review. Stop if there is no demonstrated defect or if evidence requires user decision. No new installer or portable requested.

## Windows focused run terminal verification

Run #46218541130, job 141207984609, exact head 19dad4d30835f6554b50b3ab2bea3034b2effd74, completed success. 6 passed. No package, release or model calls. Main remains unchanged; candidate is ready for patch review, not a new installed build.
