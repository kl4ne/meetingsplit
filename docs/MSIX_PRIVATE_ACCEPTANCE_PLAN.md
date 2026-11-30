# Private full-application MSIX acceptance — proposed, not authorized

Baseline: 1.0.2 private source ab3f9169a245af1d70050d79583104a9d1807aee, build 46264198481. Synthetic schema, activation, upgrades, Qt and storage parity already passed. Do not repeat them. No changes to owner-installed version.

## Preconditions
1. Owner explicitly authorizes a disposable private MSIX trial, not publication or Store submission. No paid services or account changes.
2. Obtain existing private build receipts and exact extracted portable copy locally. No rebuild merely to recover evidence. Artifact 15312005778 is encrypted and exceeds connector size limit; do not upload credentials, decrypted package or meeting data.
3. Independently bind supplied receipts to the authorized private build. Run read-only `python -m qa.msix_private_payload_preflight <portable-copy> <native-inventory.json> <native-provenance.json>` from this branch. It compares exact file set, bytes and hashes, validates consistency and recorded counts 830/239/4/1; rejects unexpected entries and reparse points. Receipt authenticity, rights and security remain separate.
4. Resolve native review issues and privacy requirements before public release. No legal clearance inferred from byte match.

## Proposed execution after authorization and evidence
- Isolated disposable Windows machine, distinct test package identity, temporary local test certificate only. Preserve original source and payload bytes. No production certificate or updater activation. Do not deliver actual package publicly.
- Verify package contents against the private portable receipt before and after install; package metadata is separately tracked.
- Activate installed MeetingSplit with explicit synthetic output location and bounded `--self-check` and `--ui-qa`; compare required checks and five-screen render/teardown with previous exact private installer evidence. Confirm child processes and local output.
- Run short synthetic CPU split/transcription only with independently provisioned approved model; test cancel/recovery, editor export and local data integrity; no real recordings. Optional GPU/Ollama require separate compatible hardware/model acceptance, not inferred from probes.
- Test restart, upgrade from a deliberately prepared test state (do not modify owner data), uninstall and preserve selected external data. Distinguish unpackaged settings migration from packaged upgrade. Record failures and stop rather than weakening controls.
- Remove only test package/certificate/fixture and report results. Store identity, encryption/consent, full native license review, signed public distribution and release authorization still open.

## Current implementation
Read-only preflight 9938b14, tests 5464646 and focused workflow 8d94b85. This is a verification utility, not the full application trial. Owner receipts and explicit authorization remain missing. No actual packaging or deployment. release_allowed=false.

## Preflight guard result and stop condition — 29 November 2026

Run 46279329011, job 141397684945: 6 passed in 0.10 s. This validates the unchanged-file comparison and rejects altered, extra, missing, renamed and linked dummy entries; it does not validate the actual 830-file candidate or receipt authenticity. The planned MSIX trial is ready for the next decision, not for execution without approval and exact payload evidence. No additional synthetic probes or new builds are necessary at this checkpoint. Owner actions: authorize a private full-app MSIX trial on a disposable machine (no publication); locate the existing extracted candidate's native-inventory.json, native-provenance.json, native-reconciliation.json, portable-receipt.json, installer-qa.json and SHA256/associated legal evidence for private review. Keep the portable copy locally; do not send the encrypted package, key, recordings or transcripts. Separately accept the Community-1 model's access conditions for the speaker evaluation. Public distribution remains blocked by native licensing/security, privacy review and eventual Store identity/certification. No account creation, purchase, deployment, release or modification of installed 1.0.2. Generic continuation does not authorize these actions.

## Owner authorization and exact-payload recovery — 29 November 2026

Owner explicitly replied “te autorizo y apruebo todo” to the three decision items: private MSIX test, obtaining original receipts and accepting Community-1 access. Private MSIX trial authorization is now recorded; public publication, purchases and changes to the installed copy remain outside scope. Model access approval in chat does not register acceptance on the gated provider account; user must complete the official page personally. Verified exact owner workflow bcf7fcc and current artifact metadata: original sealed 15312005778, 827096265 bytes, unexpired, SHA256 20dacec93f74be1a2e7fe17d63b81eb0d22f1f048fc3604d318b773f457d191a. Connector limit remains 512 MiB; no repeat download. Original owner assistant extracts Setup and six receipts into Downloads/MeetingSplit 1.0.2 - Instalador/Recibos privados. Exact portable and checksums remain inside the authenticated sealed delivery. Prepared separate private local recovery utility (no credentials in new ZIP) to use existing owner's decrypt helper on their computer, verify outer digest, portable receipt source/QA SHA and exact portable digest/CRC; produce portable and a receipt-only ZIP. Synthetic portable checksum accept/reject tested, Windows GUI and actual encrypted archive not exercised here. User can instead attach existing receipt folder only; no original package, key or meeting data needed for receipt review. No actual trial started pending local evidence and disposable environment. No rebuild, release or production changes. release_allowed=false.


## 2026-11-30 UTC — exact 1.0.3 private payload staged

The owner deleted local 1.0.2 receipts and authorized a new private candidate. Build 46340673420 succeeded; source d137540b505a21f1820c6fc369df14b5b1123924 and QA ad6e3a2e58364910a328527e31e5f9399a1e977f. Authenticated private receipts and portable were recovered. Outer artifact SHA-256 36f02c287173232a857754d0b4de2169307cb03c8f6d7607b34ac5272b5486cb, sealed payload SHA-256 9d1ddb57801e2676bf15cac1d94232e3776a6a198a7d058d8d1fa13b1f9f9a01; decrypted portable SHA-256 479cfcd2c32dd2890fb372306d15304e4874f13f9dc499f8989e98c74c11ce66 (486942628 bytes). All 837 file hashes and CRCs verified directly; 239 native files, four unmatched, one GPU vendor DLL. Archive uses Windows backslash separators; verifier normalizes safely before comparison. QA-only staging helper qa/msix_private_payload_103.py (a7d4a53) exercised locally with the actual archive and receipts and locally reproduced receipt/manifest helpers. Staging rehash verified 837 unchanged files (1223097601 bytes), plus four QA-only files (manifest 1.0.3.0, existing dummy identity and three synthetic PNGs). No private payload, receipts or decryption key committed or uploaded to public CI. No Microsoft SDK packaging, signing, registration or application execution occurred: current environment is Linux. Next: authorized disposable Windows machine with exact private staged payload and SDK; validate package, runtime, data and cleanup. No rebuilding merely to obtain identical evidence, no public CI transfer of unencrypted bytes or private key. Existing legal/security findings remain unresolved; release_allowed=false. Existing 1.0.2 installation unchanged.


## 2026-11-30 — actual 1.0.3 MSIX runtime passed; sealed handoff corrected

Run [46344276355](https://github.com/kl4ne/meetingsplit/actions/runs/46344276355), job 141602838172. The exact frozen source build and native receipts succeeded. MakeAppx packaged the real MeetingSplit 1.0.3 on Windows Server 2022; ephemeral QA certificate signed and SignTool verified the package with zero warnings/errors; Appx registration reported version 1.0.3.0; package activation succeeded twice (self-check and UI QA); required self-checks passed and the five-screen UI render/teardown report passed. The runner printed: “PASS: actual MeetingSplit MSIX signed, registered, activated, self-check and five-screen UI QA passed, then uninstalled.” Package removal succeeded.

The only failure was sealed delivery: the workflow checked out the MSIX helper branch but not the separate owner-key branch, so key SHA verification failed before any encryption or upload. The ephemeral runner cleanup removed the unencrypted MSIX; no artifact/receipt was uploaded and no private key was exposed. The package hash and receipt were not preserved, so this run is runtime-acceptance evidence only, not a deliverable.

Corrected workflow is on branch `qa/msix-1.0.3-retry`, commit `91a5a47db76b2ebefd590223f5e3b6a4aecf64c5`, with a separate checkout of `qa/owner-1.0.3` for the key and seal helper. Retry [46345508880](https://github.com/kl4ne/meetingsplit/actions/runs/46345508880) is in progress. The retry must pass both package/runtime tests and authenticated encrypted upload before a handoff is declared complete. Test certificate is ephemeral only; not a publisher signature or Store certificate.

Legal/security gates remain independent and open: exact Qt WebEngine 6.12.0.140 source/Chromium notices unresolved, FFmpeg LGPLv3 and missing Apache notices need package review, Store privacy encryption requirement unresolved. `release_allowed=false`.


## 2026-11-30 — successful sealed 1.0.3 MSIX acceptance

Run [46346779810](https://github.com/kl4ne/meetingsplit/actions/runs/46346779810) completed successfully. Actual MeetingSplit 1.0.3 was packaged with MakeAppx, signed with an ephemeral self-signed QA certificate, verified by SignTool with zero warnings/errors, registered as Appx 1.0.3.0, activated for self-check and five-screen UI QA, and uninstalled. The runner removed the temporary certificate and unencrypted package.

Encrypted owner-only artifacts:
- MSIX artifact 15345291138, SHA-256 of outer Actions ZIP: `ed8944654c198b88a5b6e54c0bea4da2ba028ba2e4a1440b0d2b1e2516da419d`.
- Receipts artifact 15344688083, SHA-256 of outer Actions ZIP: `91b84bdfc39ab3de977cc6e4df6e750891f2bf7def882a15985a09d2deefe808`.
- Authenticated decryption and independent checks succeeded. MSIX inner SHA-256 `4e320c5f547d9271b335a93fe087bcde8600eb2c2caf5b0ae29d4aa93f733f2e`, size 501,984,679 bytes, matches the receipt exactly. ZIP CRC clean, 845 entries, Appx manifest identity/version 1.0.3.0, signature and block map present.
- Receipt: 837 files / 239 native, 4 unmatched, 1 GPU vendor binary; self-check packaged/offline true, no required check failures; UI QA 5 screens, teardown and DOM pass. The UI report is English only.

Limitations: ephemeral QA signature is not a publisher signature, Store signature or certificate trusted by customer machines. The test does not cover ASUS GPU inference, Ollama, full EN/ES UI acceptance, upgrade from installed 1.0.2, interactive cancellation, privacy encryption, or unresolved Qt WebEngine source/notice and native redistribution rights. This is private acceptance evidence only; `release_allowed=false`.
