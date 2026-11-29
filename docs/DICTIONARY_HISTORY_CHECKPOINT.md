# Dictionary and local meeting history — concrete closure work

Base main b1be6063bdeff95f3e0f60734182d99f7a8342c8 after PR #12 (df02fb103058bfd5d3dc7839ace4df936d2bae7b). Postmerge CI #46231490307 succeeded: 491 passed, 2 skipped, 10 version checks. Owner requested concrete tasks to finish all phases. Do not reopen speaker NO-GO or Ollama experiments. Installed 1.0.1 unchanged; native/legal and release gate remain open.

## Implemented in feature/dictionary-history

- Local personal correction dictionary engine/custom_dictionary.py 43c2f23, d629778. Bounded validated phrases, exact case-sensitive literal whole-word matching, no recursive replacement, stale-write detection via SHA256 and lock, UTF-8 JSON in configured local data root, serialized size preflight. No automatic Whisper changes, dictionary upload, model use or edits to original transcript.
- Native bilingual dictionary manager and explicit correction preview d1bfb77; editor integration a01f21f applies only the selected and confirmed suggestion to the draft. User must still save a new revision. One selected rule applies all its matching occurrences within current segment only. No silent global replacement.
- Read-only history engine/meeting_history.py 1fd8c1b enumerates direct local MeetingSplit-* folders, rejects links/reparse points, malformed manifests and traversal; source name is display-only. Completed entries can reopen results after revalidation. Failed/cancelled/started visible but not opened as complete; resume remains existing workflow.
- Native bilingual search/selection dialog 2ca4361; bridge 83de6a9 clears previous recording before opening historical result; browser results entry and synchronized preview 71d7f71. No deletion, cloud sync or indexing private text. No automatic open of source audio, no fabricated status. History currently scans synchronous direct children; large history scalability and full native physical acceptance unverified.
- QA tests f87bbaf, e137ec5, a99ab18; focused workflow b2f2256 [46232025431](https://github.com/kl4ne/meetingsplit/actions/runs/46232025431) in_progress. No model download or packaging.

## Remaining concrete closure milestones

1. Confirm dictionary/history QA, fix any demonstrated issue, wire browser regression into standard PR checks; consolidate source without temporary workflow. Merge only tested candidate under owner authorization.
2. Implement Word/PDF exports of verified original or explicitly selected manual revision, preserving content/timestamps; no generation or rewriting by AI. Validate Unicode, pagination, receipt and local destination; new libraries/native dependencies reviewed separately.
3. Batch recordings: explicit queue, independent manifests and output folders, cancellation/resume and per-file failure handling; verify no duplicate or lost completed work. Do not invent a completion percentage.
4. Interchangeable AI: specify local/export providers first, keep existing Ollama disabled by default, no hidden cloud transfer, credentials or automatic calls. Any real generation/quality experiment requires a separate deliberate decision. Diarization remains NO-GO; if required for product acceptance, one bounded alternative on independent consented reference, not tuning prior synthetic data.
5. Native security and third-party legal review including QtMultimedia backend, exact LGPL media and physical playback. Establish frozen release candidate only when authorized, with installer upgrade/cancel/uninstall and real hardware QA. Public signing/update/distribution require separate release gate and qualified approval. Owner's existing app remains functional and untouched.

No claim that all five phases are complete. Next focus on terminal QA and document exports; close concrete deliverables rather than inventing tasks.

## Terminal targeted QA

Run #46232025431 job 141249723670 passed: 49 engine/native in 3.25s and 11 browser in 21.83s. Consolidate on integrate/dictionary-history from exact main b1be6063, exclude the temporary workflow; wire new browser test into ordinary PR QA. No packaging or release; full PR CI required before merge. Next document export core on independent branch.

## Source integration completed

PR #13 merged at 435f8100d6f8c3a664c80786fa6e654404aac933. Final CI #46232218854 exact candidate 86ecce47012fc1344e88191c1b1894847d88e5a6: 512 passed, 2 skipped in 27.99s; 14 browser passed in 20.42s; 10 version checks; no broken requirements or known Python vulnerabilities. Postmerge #46232565332 running. No binary or version change. Document exports branch independent; preserve dictionary/history when consolidating shared files.
