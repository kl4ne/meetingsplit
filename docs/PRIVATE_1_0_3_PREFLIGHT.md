# Private 1.0.3 candidate preflight — 30 November 2026

The existing 1.0.2 installation is untouched. Main still declares 1.0.2; the previous 1.0.3 MSIX was an earlier private QA package and does not contain the latest protected engine. Do not relabel it or claim its receipts apply to current code.

## Source readiness

- PR #66 merged; source CPU synthetic protected cancellation/resume passed, no residual files in dedicated monitored temporary directory. Not forensic or frozen/GPU evidence.
- PR #67 prepares isolated frozen NVIDIA QA, pending standard CI.
- The release validator previously required only ten names, although the checked-in gate contains fifteen. Five additional storage/security/signature names are now mandatory and cannot be omitted. All flags remain false.

## Private candidate, only after explicit build authorization

1. Confirm PR #67 and this gate correction are green and merged. Freeze exact source SHA and use a distinct private QA branch. Synchronize desktop/version.py, UI/locales and preview, installer/resource/build strings and version assertions to 1.0.3 in that branch only.
2. Use the separately authorized private delivery procedure with pinned Windows/Python/dependency/FFmpeg inputs. Do not activate public CI binary packaging, publish an unencrypted artifact, or install over 1.0.2.
3. Verify build runtime, source and package inventory, exact EXE hash, offline self-check, current installer acceptance, and protected QA in source/frozen modes. The ASUS test requires a separate prepared local QA root and verified NVIDIA components/model, never the installed data root. No Ollama in protected QA.
4. Collect only sanitized receipts. Reconcile all fifteen required gates against exact candidate evidence. No release until authorization and qualified review; no Store submission, public tag, signing identity change or automatic updater activation.

## Remaining blockers

Physical NVIDIA/frozen acceptance, long workload and CPU regression for the exact candidate, bilingual UI and installer acceptance, integrated recovery/retention and protected storage activation, secure transient workspace beyond bounded QA, legacy data policy, Qt WebEngine exact corresponding source and notices, native third-party license/security review, publisher signature and privacy policy/Store requirements. Ollama quality/diarization experiments remain paused. No public release or candidate build was initiated by this preflight.
