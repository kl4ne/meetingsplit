# Word/PDF transcript export — source implementation checkpoint

Initial branch feature/document-export from main b1be6063. Independent from dictionary/history PR #13, now merged into main 435f8100d6f8c3a664c80786fa6e654404aac933. **Future consolidation must combine the document changes with dictionary/history changes in desktop/main.py and desktop/transcript_dialog.py; never replace those whole files with the older branch.** Re-run full regression on the resulting tree.

## Scope

Engine engine/document_export.py a704f8e, 0bc1313, eaa1d8b. Explicit export of hash-verified original transcript or selected saved manual revision. Word OOXML package via standard library, PDF via existing QtGui QPdfWriter (no new production dependency); plain text only, no AI, no HTML interpretation or external resources. Select Word, PDF or both; optional original timestamps to microseconds; Spanish/English headings only, no translation. Separate DOCUMENTOS-<uuid> folder, staged atomically as a set with output SHA-256 receipt. Reverify source and revision before publishing. Original manifest, transcripts, revisions, ZIP and minutes unchanged. Native options 31f2d2a, editor entry fa54ddb, worker/folder confirmation 548d183. Reject export of unsaved draft corrections. No package or version bump.

## Verification

Tests eb4d0ad and 0955914; initial workflow 35b61fd, run #46232528391 job 141251294735: 40 passed, 2 failed (7.29s). Word passed independent python-docx text roundtrip and structural checks. Both PDF independent pypdf extraction assertions failed; first extracted empty text, second multipage text coverage failed. **Do not claim PDF acceptance.** Corrected renderer from QTextDocument.print_ to explicit QPainter/QTextLayout line pagination, PDF 1.4, fixed margins, eaa1d8b. No weakened text assertions. Retry workflow 945d128, [46232685697](https://github.com/kl4ne/meetingsplit/actions/runs/46232685697) in_progress, conclusion pending. Next inspect terminal logs. If text extraction still fails, stop and diagnose with independent renderer/font information; no repeated guesses or bypassing checks. Native PDF worker-thread, visual layout, physical Word/PDF reader and frozen-app acceptance remain open. QA python-docx and pypdf are test-only. Qt APIs reference https://doc.qt.io/qt-6/qpagedpaintdevice.html and https://doc.qt.io/qt-6/qpdfwriter.html. No model calls, no release gate change, no generated application binary.

## Next

Confirm export retry, test worker and visual/document interoperability, consolidate with new main and retain history/dictionary. Proceed with batch recordings, provider architecture, and final native/security/licensing/installer gates. Paused Ollama/diarization remain unchanged.
