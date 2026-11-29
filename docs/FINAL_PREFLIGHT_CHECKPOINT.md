# Final preflight — current native review and remaining release blockers

Base main d8ded690cdf5c6456ca53186db5e831886cb12df, PR #17 merged and verified. Final PDF run #46235519734: 557 passed, 2 skipped, 16 browser, 10 version checks, no broken Python requirements or known vulnerabilities detected. Provider postmerge #46235276251 succeeded. PDF postmerge #46235891035 completed, success at recording. No new installer or public release.

## Concrete changes in feature/final-preflight
- qa/native_input_review.py 701f673: evidence-only inventory of current installed Windows wheel inputs, PE versions and SHA256, NVIDIA vendor inputs, conflicting FFmpeg DLL basenames, PDF font and notice hash records, metadata only. No absolute machine paths, meeting files, upload or binary execution by inventory. Distinguish PyAV public CI test wheel from future pinned LGPL source-built package. A collision is a review flag, not proof of actual runtime conflict. Native source wheel provenance is not frozen package provenance.
- desktop/self_check.py 4b06d93: future source/frozen readiness now requires QtMultimedia imports and local synthetic searchable PDF creation using bundled fonts/notice; only checks presence/generation, no independent reader claim or physical playback.
- scripts/compilar_windows.bat ea8bc4b, scripts/instalar.bat 5364334: local build tests exclude all browser-only test_ui_* modules; require pinned independent Word/PDF QA readers before running engine tests. No new production dependency. No build script executed. Browser acceptance remains required through CI.
- Tests c4932e6 validate input conflicts/notice hashes, release guard and script wiring. Workflow 843bb75 [46236153027](https://github.com/kl4ne/meetingsplit/actions/runs/46236153027) in_progress, conclusion pending. Tests and installed-wheel input inventory only, no packaging, artifacts, public releases or gate changes.

## Mandatory remaining tasks (not automatic clearance)
1. Confirm terminal input QA, review actual DLL conflict/GPU paths and notices; preserve exact prior owner-only 1.0.1 evidence without decryption or publication. Inspect exact native QtMultimedia/Pillow dependencies and Chromium revision; input-level evidence cannot substitute for frozen package.
2. Resolve actual native dependency origin, license/source notices, corresponding-source delivery and LGPL replacement. Verify cuDNN redistribution or separate optional runtime; prove Qt/FFmpeg stack compatibility. Qualified review required. See docs/NATIVE_SECURITY_REVIEW_1_0_1.md and THIRD_PARTY_REVIEW.md.
3. Source preflight and final full PR CI. User's existing installation unchanged. No installer generated without explicit private candidate authorization; do not reuse version 1.0.1 installer naming for different bytes without version decision. Public CI tests only, release_allowed=false.
4. Private frozen candidate when authorized: inventory/provenance, actual UI/Word/PDF/render/playback, upgrade/cancel/uninstall, source preservation, ASUS CPU/GPU real speech and multi-file ASR, long workloads, filters with human speech, resume and isolated workers, no hidden external AI. PDF only supported Latin text. Automatic diarization and real Ollama editorial quality still paused/no-go. Direct API adapters not implemented.
5. Signed update/release design with verified signatures, version rollback protections and explicit install consent; no update server or code-signing credential assumed. Public distribution requires separate owner authorization and all mandatory gates plus actual qualified review.

Do not mark phases as fully closed or create arbitrary progress percentages. Next inspect evidence and concrete blockers; consolidate tested source changes and prepare a private acceptance checklist without generating binaries.

## Native input evidence and package safeguards

Run #46236153027 job 141262522027 completed success: 17 passed, 1 skipped; 534 native installed-wheel inputs, no different hashes sharing a matching FFmpeg basename in the selected wheels. This excludes the future pinned LGPL source-built media and exact frozen package; no claim of runtime DLL coexistence. Python 3.14.10/OpenSSL 3.5.9/SQLite 3.50.4 floor passed, synthetic PDF and QtMultimedia imports passed. CTranslate2 4.6.2 supplies ctranslate2/cudnn64_9.dll, SHA256 c07cc47f2fa4a566593c7af4aa7e57edf09a985a0fddd14cb8d6f456e252af05, PE version 9.1.0.70, 438840 bytes. Matches historical input evidence but does NOT establish vendor redistribution rights. QtMultimedia 6.12.0 has ffmpegmediaplugin.dll and windowsmediaplugin.dll; both native source and selected backend remain review tasks. ReportLab BSD, Vera license notice and fonts exact hashes, Pillow MIT-CMU and charset-normalizer MIT metadata; unused DarkGarden font GPL notices present, not evidence of its inclusion in a frozen package. New qa/package_assets.py 38d6425 enforces exact two Vera fonts/notice hashes and rejects DarkGarden font binaries (not license notices) and differing FFmpeg basename hashes in actual frozen tree. Audit integration 29afe09, tests e288403. Retry workflow f7a67fb [46236395830](https://github.com/kl4ne/meetingsplit/actions/runs/46236395830) in_progress. No new binary or public release. Need terminal QA and full PR consolidation. Review exact vendor terms and Chromium notices before release; no legal approval inferred from metadata.

## Terminal guard QA

Run #46236395830 job 141263262352 succeeded: 20 passed, 1 skipped in 0.27s; repeated installed-wheel inventory, source synthetic PDF, QtMultimedia import and runtime floor passed. Source candidate integrate/final-preflight on exact main d8ded690; temporary workflow excluded. Full ordinary PR CI required. No actual frozen package reviewed, no legal clearance or installer. Signed update verifier proceeds independently.


## Source preflight integrated

[PR #18](https://github.com/kl4ne/meetingsplit/pull/18) merged at `25ab4442a6c918b9ef1ba48a1493a29ec608617e` after [CI #46236560359](https://github.com/kl4ne/meetingsplit/actions/runs/46236560359), with 563 passed, 2 skipped, 16 browser tests and successful version and dependency checks. [PR #19](https://github.com/kl4ne/meetingsplit/pull/19) subsequently integrated the disabled update readiness UI and protected state. Use [NEXT_ACTION.md](../NEXT_ACTION.md) for the consolidated acceptance work. Keep prior owner-only installer receipts as evidence for their exact build. The wheel inventory and unbundled source checks cannot establish the contents, licensing or runtime behavior of a newer frozen candidate.


## 2026-11-29 — next private Windows candidate acceptance scope (no build)

Native log reconciliation is recorded in [NATIVE_SECURITY_REVIEW_1_0_1.md](NATIVE_SECURITY_REVIEW_1_0_1.md), commit b1fcae4cec18a24902ec698c05e8687ae52b6f37. Current integrated source is e8c1fd89b1febce34266eb114af3abf49cb5f82a; documentation-only changes follow. Version and packaging authorization are explicitly pending owner decision. Freeze the actual authorized source commit AFTER any version-only changes, identify exact build workflow and pinned inputs, preserve prior private 1.0.1, record SHA-256 of installer and portable separately, and keep all package bytes private. Do not equate an Actions artifact digest with either package hash.

| Acceptance block | Required evidence and pass condition |
| --- | --- |
| Package preflight | Exact package manifest, native inventory/provenance, dependency and media receipts, notice/font checks; investigate each unmatched binary and native DLL collision. Qualified legal/security review is separate. |
| Windows isolated | Clean install, launch/close, upgrade from preserved private 1.0.1, cancel, uninstall; document version/paths, external data hashes before/after, no stale partial output. No modification of owner machine. |
| Phase 1 | Cancel interrupted synthetic job, resume, recover ZIP, compare original SHA-256, verify final ZIP and absence of unwanted partial files. |
| Phase 2 | Fixed and pause-based split, optional normalizing/noise removal and manually reviewed listening copy; verify original hash, timestamps and output independence; voice intelligibility assessed separately. Reuse long synthetic evidence only for matching code/scope. |
| Phase 3 | EN/ES five views, transcription editor reopen/history, dictionary, synchronized WAV playback, searchable PDF and Word independent readback, multi-file real ASR and resumable queue; original references and ordering retained. |
| Phase 4 | Manual ChatGPT/Gemini export only, no external transfer; optional Ollama unchecked; no API integration, model inference or diarization testing without explicit owner authorization. |
| ASUS | After isolated acceptance, exercise exact hashes with CPU and NVIDIA, consented local human speech, multi-file and long load, audio playback and filters; record device, fallback, timings and resource/thermal observations. No private audio upload. |
| Signed updates / release | Disabled UI remains disabled; positive trusted Authenticode, installed identity, rollback protection and signing/revocation policy separate. Keep release_allowed=false pending qualified review and owner approval. |

Record each result as passed/failed/not run with commit, package hash, environment, evidence, and limitation; a failure requires targeted reproduction before repeating a large suite. This is an acceptance plan, not test completion. No code, version or packaging change.
