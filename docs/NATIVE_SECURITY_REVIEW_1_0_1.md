# Native security and third-party evidence matrix — 1.0.1

Date: 2026-11-28 US Eastern (2026-11-29 UTC for later CI).
Scope: review of exact previous owner-use Windows build, not a new frozen build.
Baseline main 9cf5e17db437c48db1ed0d0c04058b3c142fc361. Current stability candidate remains in fix/101-zip-staging-audit.

## Verified historical evidence

Read actual GitHub job log 141165534274, run [46204999395](https://github.com/kl4ne/meetingsplit/actions/runs/46204999395), QA commit ffe5b19a353e41dbd557cfa9a5b612b28b9c99df:
- Python 3.14.10 x64, OpenSSL 3.5.9, SQLite 3.50.4, runtime preflight no blockers.
- PyAV import reported FFmpeg libraries libavutil 60.26.103, libavcodec 62.28.103, libavformat 62.12.103, libavdevice 62.3.103, libavfilter 11.14.103, libswscale 9.5.103, libswresample 6.3.103.
- 359 passed, 2 skipped in prior application regression.
- Package audit reported no blocked unused Qt modules and no detected GPL/native codec indicators. That is a narrow indicator check, not license clearance.
- Native inventory: 700 files, 213 native binaries. Provenance: 213 binaries, 4 unmatched to local build inputs, 1 GPU vendor binary. Extracted ZIP inventory matched frozen inventory, 700 files.
- Neither unmatched paths nor identity of GPU binary are established by these aggregate log lines. Unmatched does not imply malicious or unauthorized; generated application binaries can legitimately lack a matching upstream input. Do not assume the October cuDNN filename is the exact one in 1.0.1 until receipt inspected.
- The detailed native/legal receipts are inside encrypted owner artifact 15287940607 (expires 2026-12-06T00:22:07Z as checked); segmented sealed artifact run 46206299563. Metadata checked; no sealed bytes downloaded, no private keys requested, no decryption. Preserve the existing private owner copy. Do not publish packages or keys.
- Previous PR #9 Python dependency audit succeeded, but scanned an installed Python environment, not the exact frozen native bytes.

## Review matrix

| Area | Evidence available | Remaining evidence / decision |
|---|---|---|
| Python dependencies | Pinned primary packages in requirements.txt, prior pip-audit; fresh source dependency scan #46219723694 | Inspect actual scan report, distinguish toolchain/test dependencies and shipped runtime; no automatic upgrades. |
| Python/OpenSSL/SQLite runtime | Exact previous build preflight log and self-check; runtime security floor code | Map exact shipped versions to current vendor advisories; version floor not vulnerability clearance. |
| FFmpeg CLI + source-built PyAV | Pinned 2026-11-24 LGPL shared archive and verified PyAV 16.0.1 source hashes in scripts/prepare_lgpl_media.ps1; actual build/import and audit logs | Inspect exact receipt and configure flags, linked native inventory, corresponding source/build materials and notices; LGPL version3 obligations remain subject to qualified review. |
| Qt/PySide6 and Qt WebEngine/Chromium | PySide6 6.12.0 pin; exact build passed exclusion check for specified unused Qt DLLs; frozen UI worked | Exact Chromium version, complete third-party credits/notices, corresponding source and relinking/replacement rights; native CVE/advisory mapping. |
| CTranslate2/NVIDIA | CTranslate2 4.6.2 pin; exact package provenance reports one GPU vendor binary | Identify exact path/version/hash/origin, permitted redistribution and notices; optional separately installed GPU runtime is a distinct scope. Review whether to exclude bundled DLL only after actual compatibility evidence. |
| Unmatched native paths | Four unmatched in exact prior build | Review actual path/hash/PE version; distinguish generated app, runtime or wheel input and unexplained binaries. |
| Ollama/Qwen | Optional, off by default; local runtime and fixed model, paused editorial work | Retain exact model/runtime notices and consented setup receipts. No inference or replacement model evaluation in this phase. |
| Public distribution | release_allowed=false, public CI candidate tests-only | Legal and native-security review, signing/SmartScreen and physical hardware/installer acceptance are separate. No gate changes. |

## Next practical audit input (only if authorized/available)

Use already existing native-inventory.json, native-provenance.json, LGPL_MEDIA_BUILD_RECEIPT or lgpl-media-receipt.json, dependency inventory, exact Qt/Chromium notices and self-check/portable receipt from the owner-only package. These are build evidence, not meeting data. Inspect privately; only sanitized aggregate findings and necessary non-sensitive package/version references belong in the public repository. Never request private encryption credentials or a recording. If those receipts cannot be recovered, a future authorized local read-only inventory of an exact installed/portable application can recover file hashes/paths; it cannot recreate build provenance or prove vendor authenticity. Do not recompile just to recreate earlier receipts. Do not claim full native audit or legal clearance on the basis of this matrix.

References: docs/THIRD_PARTY_REVIEW.md, docs/RELEASE_1_0_1.md, qa/native_inventory.py, qa/native_provenance.py, qa/collect_licenses.py, qa/audit_package.py, scripts/prepare_lgpl_media.ps1, qa/check_build_runtime.py, qa/release_gate.json.
