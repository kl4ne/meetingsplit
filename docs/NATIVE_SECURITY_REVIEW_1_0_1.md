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


## 2026-11-29 — exact private 1.0.1 log reconciliation (phase 5)

Source continuity: main `817ad1e4d59a317add5ea626f1f44998c32b9876`; comparison against merge `e8c1fd89b1febce34266eb114af3abf49cb5f82a` confirms one documentation-only commit. Rechecked PR #19 Windows and dependency-audit jobs (both success) and postmerge run [46239103323](https://github.com/kl4ne/meetingsplit/actions/runs/46239103323), Windows job 141271642502 success, 632 passed/2 skipped; dependency-audit job skipped on that postmerge run. No new tests or packages.

Read the original delivery job [141165534274](https://github.com/kl4ne/meetingsplit/actions/runs/46204999395/job/141165534274), including the actual portable compression listing and the explicit handoff payload list. The following supplements the historical aggregate-only evidence above:

| Area | Exact-package log observation | Still required |
| --- | --- | --- |
| Inventory and provenance | 700 files, 213 native, 4 unmatched, one GPU vendor binary; original payload contains native-inventory.json and native-provenance.json | Read actual JSON; classify each unmatched path and reconcile hashes/origins, not just counts. |
| CTranslate2/cuDNN | Compression list explicitly includes _internal/ctranslate2/cudnn64_9.dll | Exact binary hash, PE version, matching upstream package and redistribution terms. The later wheel-input hash in FINAL_PREFLIGHT_CHECKPOINT.md is not evidence of this older DLL's hash. |
| Qt | Compression includes _internal/PySide6/Qt6WebEngineCore.dll; legal files identify PySide6 6.12.0 and WebEngine wheel 6.12.0.140, with commercial notice filenames | Exact Chromium revision, native vulnerability mapping, applicable Qt licensing route, full third-party notices, corresponding source and replacement/relinking evidence. No Chromium-specific notice filename identified in the inspected compression listing; not proof of absence inside differently named files. |
| FFmpeg/PyAV | LGPL preparation reported success; portable listing includes _internal/bin/ffmpeg.exe, ffprobe.exe, plain avcodec/avformat/avutil DLLs and hash-suffixed av.libs DLLs. _internal/legal/ffmpeg-build.txt, ffprobe-build.txt, LGPL_MEDIA_BUILD_RECEIPT.json and PyAV 16.0.1 notices are listed. | Read the actual receipt, flags, hashes, linkage/source materials; compare duplicated native library instances and verify matching sources and applicable notices. The ordinary source CI's Gyan FFmpeg is not the frozen LGPL binary. |
| Licenses | _internal/legal/DEPENDENCY_INVENTORY.json and numerous original license filenames are visible, including ONNX Runtime ThirdPartyNotices.txt | Inspect contents, distinguish build-only from distributed dependencies and perform qualified review; filenames alone do not establish compliance. |

### Receipt access boundary

Artifact [15287940607](https://github.com/kl4ne/meetingsplit/actions/runs/46204999395/artifacts/15287940607) (MeetingSplit-101-sealed-owner-qa) was confirmed not expired; expires 2026-12-06 00:22:07 UTC. The segmented artifacts in run 46206299563 (15288065633, 15287571845, 15287886082) were also listed as not expired. The original job explicitly seals the handoff as MeetingSplit-101-owner-package.msseal. No download or decryption performed; no keys requested. The outer artifact SHA is not the installer/portable SHA.

Minimum private evidence from the owner's existing decrypted handoff: native-inventory.json, native-provenance.json, portable-receipt.json, installer-qa.json, the two package .sha256 files, and from inside the portable _internal/legal/{DEPENDENCY_INVENTORY.json,LGPL_MEDIA_BUILD_RECEIPT.json,ffmpeg-build.txt,ffprobe-build.txt} plus relevant original notices. Only provide non-meeting build evidence privately; do not publish the private packages, keys or actual receipt contents to this repository. A read-only installed inventory can supplement missing files but cannot reconstruct the build provenance.

Result: log-level reconciliation advanced; exact receipt inspection and qualified native security/licensing review remain blocked on private evidence. No approval of redistribution, no change of release gate, no new binaries, no Ollama or diarization work. Next: prepare frozen-candidate acceptance scope while the existing evidence is preserved; require owner decision on version/build before packaging.

## 2026-11-29 — receipt reconciliation focused QA

QA 46243522667 completed success: 13 passed using synthetic records. Exact script/tests copied into PR #28 head cf85e8c2bca8a5acde968f3c5910ec33a370c628; CI 46243691608 queued. Tool ready for private decrypted receipts after integration; actual receipts remain unavailable, no license/security clearance or build. Next inspect CI and obtain only existing non-meeting receipt evidence privately.

## 2026-11-29 — native reconciliation integrated; notice collector PR

PR #28 merged at 7be3b0e27ae60b0fb071959986937b2ab1c32053 after CI 46243691608: 728 passed, 2 skipped, 17 browser, dependency audit success; postmerge 46243977031 in progress. Notice collector focused QA 46243880281 job 141286534798: 1 passed in 0.09s. Exact collector and test consolidated into [PR #29](https://github.com/kl4ne/meetingsplit/pull/29), head aaa946fe3d50e9d3818c6b170f0cbc89852c0a4b, CI [46244006568](https://github.com/kl4ne/meetingsplit/actions/runs/46244006568) in progress. Search of available conversation/library files by receipt filenames returned no results; original private receipts remain inaccessible, not presumed nonexistent. No private artifact decryption or package build performed. Next verify PR #29 and merge if green, request existing receipt JSON privately or owner decision on version and build authorization for the next private candidate. No more speculative packaging changes without evidence of a concrete gap. Qualified native license/security review and Windows/ASUS acceptance remain open. Release gate false.

## 2026-11-29 — notice collector integrated

PR #29 merged 6faeb3d09c6a76a8620d3f8493876d1ad459f975 after CI 46244006568: 729 passed, 2 skipped, 17 browser and dependency audit success. PR #28 postmerge 46243977031: 728 passed, 2 skipped. Private receipts remain inaccessible. Next candidate build route reviewed in FINAL_PREFLIGHT_CHECKPOINT.md (8b92788); propose private 1.0.2, pending explicit owner version/build authorization. No new package, legal clearance, activation or publication.

## 2026-11-29 — version-specific NVIDIA redistribution evidence

Reviewed NVIDIA's official cuDNN 9.1.0 SDK agreement and supplement: https://docs.nvidia.com/deeplearning/cudnn/backend/v9.1.0/reference/eula.html (v. February 22, 2022). Its distribution grant is conditional; the supplement identifies runtime .dll/.so files as distributable, and the general requirements include material additional application functionality, application-only access to the SDK components, consistent distribution terms and protection of notices/IP. This is a potentially applicable licensing route for the previously observed cudnn64_9.dll, NOT a conclusion that the exact shipped binary or MeetingSplit terms comply. The wheel-input PE version 9.1.0.70 is not proof of the old frozen DLL version. NVIDIA publishes redistribution manifests with platform archive checksums; attempted access to redistrib_9.1.0.70.json was unsuccessful, so no vendor checksum match claimed. Obtain exact private provenance and original license from the actual build input, and qualified review of the combined package and application terms before public distribution. No SDK terms accepted, downloads, code or package changes. Private candidate 1.0.2 still requires explicit owner version/build authorization; release_allowed=false.
