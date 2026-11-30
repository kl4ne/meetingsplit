# Native security review — exact private 1.0.2 log comparison

29 November 2026. Compared complete unique compression path listings in [1.0.1 job 141165534274](https://github.com/kl4ne/meetingsplit/actions/runs/46204999395/job/141165534274) and [1.0.2 job 141350375915](https://github.com/kl4ne/meetingsplit/actions/runs/46264198481/job/141350375915), not a new build. The extraction inventory check passed for 1.0.2. Path comparison is not byte identity or a native vulnerability scan.

| Evidence | 1.0.1 | 1.0.2 |
| --- | ---: | ---: |
| Unique compressed paths | 700 | 830 |
| Native binaries | 213 | 239 |
| Unmatched build-input paths | 4 | 4 |
| GPU vendor binaries | 1 | 1 |

130 paths added, none removed by exact path comparison; 26 new native files. Newly present native families:
- QtMultimedia and QtMultimediaWidgets DLL/PYD; FFmpeg and Windows multimedia plugins; Qt's avcodec-63, avformat-63, avutil-61, swresample-7, swscale-10. Existing CLI/PyAV avcodec-62/avformat-62/avutil-60 and hashed av.libs variants remain. Different major versions are not same-basename collisions. Actual selected playback backend and dynamic linkage/notice/source obligations remain to be reviewed.
- lxml (7 extensions), Pillow (6 extensions), charset-normalizer (2 extensions), supporting document export. VeraBd.ttf is visible; frozen package asset audit passed. Inspect embedded third-party native dependency versions and font license/source as applicable.
- Additional notice directories include cryptography/cffi and independent QA readers pypdf/pypdfium2. Their notice presence alone does not mean the corresponding binaries ship. Distinguish build/test-only dependencies from runtime dependencies in exact receipts. No packaging changes proposed for harmless extra notices without evidence.
- cudnn64_9.dll remains in ctranslate2. Same name/count is not a verified hash match between versions. Owner reports NVIDIA working quickly; no redistribution clearance.
- Both actual frozen self-check logs report WebEngine 6.140.0, Chromium 140.0.7339.225, security patch 152.0.7977.83. These are runtime-reported identities, not a claim that all Chromium vulnerabilities have been patched. Only WebEngine-related notice filename matched by the existing notice-name heuristic is the commercial Qt notice. This does not prove absence of notices under other filenames or inside files. Exact upstream third-party attributions/source review remains open.
- 1.0.2 frozen runtime reports Python 3.14.10, OpenSSL 3.5.9, SQLite 3.50.4. Self-check and native reconciliation succeeded; exact report remains encrypted with package.

## Next actionable evidence
Obtain existing native-inventory.json, native-provenance.json, native-reconciliation.json and the legal receipts/notices privately from the owner's already decrypted 1.0.2 package. Inspect four unmatched paths by exact digest, actual media linkage, notices and native security advisories for reported revisions. No repeat build, request for private keys, public upload or assumption of legal compliance. No access to package receipt contents from this chat due to 512 MiB connector limit on the 827 MB encrypted artifact. This review closes the log comparison only. Public release remains blocked.

## 2026-11-29 — upstream license documentation cross-check

Official references inspected:
- Qt 6.12 third-party inventory: https://doc.qt.io/qt-6/licenses-used-in-qt.html identifies Qt Multimedia's FFmpeg 9.0.1 and additional third-party components.
- Version-specific attribution: https://doc.qt.io/qt-6.12/qtmultimedia-attribution-ffmpeg.html states the Qt Online Installer media binaries omit optional GPL/LGPLv3 components and identifies the Qt build scripts/source location. This is a vendor statement about that delivery route, not a verified configuration of the PySide6 wheel DLLs in MeetingSplit. Treat Qt Multimedia FFmpeg 9.0.1 as a candidate origin, separate from the pinned CLI/PyAV FFmpeg 8.1.x; confirm actual versions, hashes, upstream sources and build settings from the private receipts and matching wheel/build records.
- Qt for Python WebEngine licensing: https://doc.qt.io/qtforpython-6/overviews/qtwebengine-licensing.html explains that the Chromium and Qt portions have separate obligations, including LGPL 2.1 components in Chromium. Full attributions and corresponding source for the exact WebEngine wheel/build are still required.
- Qt LGPL guidance: https://www.qt.io/development/open-source-lgpl-obligations and https://www.qt.io/development/download-open-source identify corresponding library source, notices and the ability to use interface-compatible modified libraries as key obligations. A link to upstream alone does not establish an adequate source delivery route.
- FFmpeg checklist: https://ffmpeg.org/legal.html recommends verifying configuration, dynamic linking, matching source/build instructions, attribution and applicable license terms. Review independently for CLI/PyAV, Qt Multimedia, and the Chromium-embedded media code; the known CLI configuration does not establish the others.

Repository LICENSE section 7 already preserves third-party rights, permits LGPL library replacement/modification and necessary reverse engineering, and states no signature/license check blocks compatible replacement. Sections 1 and 6 distinguish original application materials from third-party components. No license text change warranted by this inspection alone. Verify actual replacement behavior separately and qualified review of the complete license and distribution terms; do not infer compliance from the carve-out. Existing scripts/prepare_lgpl_media.ps1 pins the BtbN 8.1.x build archive and PyAV source hashes; the binary archive URL/digest alone does not deliver corresponding FFmpeg source/build materials. No purchases, downloads of binaries, new package, acceptance-gate changes or legal clearance. This closes the readily available upstream documentation cross-check, not the receipt-dependent review.


## 2026-11-29 — native security advisory triage (phase 5)

Rechecked exact private build 46264198481 job 141350375915: frozen Python 3.14.10, OpenSSL 3.5.9, SQLite 3.50.4. The existing runtime floor passed at build time; it is not a current vulnerability clearance.

- [OpenSSL 3.5 advisories](https://openssl-library.org/news/vulnerabilities-3.5/) list 24 November issues CVE-2026-84785, CVE-2026-107494, CVE-2026-121482 and CVE-2026-84786 as affecting the 3.5 branch before 3.5.10. Their exposure depends on QUIC, CRL checking or DANE configuration. Version-level finding only; no exploitability demonstrated in MeetingSplit. Do not weaken TLS or assume the fixed release is already available as a compatible Windows Python binary.
- [SQLite upstream CVEs](https://www.sqlite.org/cves.html) lists multiple 2026 issues fixed in 3.54.0 (including CVE-2026-119371, -119375, -119376 and -119591); the frozen version precedes these fixes. Exposure depends on untrusted SQL/database inputs and enabled extensions. No application exploitability proven; map actual SQLite use and embedded copies before selecting remediation.
- [Python official release list](https://www.python.org/doc/versions/) shows 3.14.10 dated 25 October 2026 as the latest listed 3.14 release at this check. Do not downgrade, replace individual DLLs blindly, or change the approved runtime until a supported, compatible patched runtime is verified. No claim that a newer Python version necessarily carries both fixed native libraries.
- [Qt WebEngine release information](https://doc.qt.io/qt-6.12/whatsnew611.html) confirms Chromium 140 baseline; security backports must be evaluated separately using actual Qt patch records rather than treating the Chromium base number as complete exposure evidence.

Disposition: native security gate remains open; next concrete work is applicability review and supported runtime remediation feasibility, followed by exact private receipt reconciliation. Searched accessible conversation/library for original receipt filenames; no matches returned. Existing sealed artifact was not downloaded; original receipt access and MSIX real test remain blocked. No rebuild, new version, dependency change, repeat CI, installation change or public release. Community-1 and editorial inference remain NO-GO.


## 2026-11-30 UTC — applicability and Windows runtime remediation decision

Reviewed application source at exact private 1.0.2 commit ab3f9169a245af1d70050d79583104a9d1807aee and the current build guard. The direct SQLite references found by repository code search were runtime/version reporting in desktop/self_check.py and qa/check_build_runtime.py; no direct application SQL execution was identified. This does not exclude indirect use by dependencies or a separate native copy. Review exact native receipts before claiming non-applicability.

The frozen source uses urllib HTTPS downloads for pinned NVIDIA/Ollama components (desktop/components.py, HTTPSHandler, restricted redirects and no proxy), loopback HTTP for Ollama (engine/ollama.py), and a disabled update prototype using http.client HTTPS and TLS >=1.2 (engine/update_transport.py). The Qt WebEngine interceptor blocks HTTP(S), WS(S) and FTP requests from the UI (desktop/main.py); PayPal opens externally. No direct application QUIC, DANE, CRL-checking or CMS-verification path was identified in those inspected sources. The native Qt/third-party runtimes and download dependencies require separate review; this is source-level applicability triage, not proof of absence of exposure.

Official references rechecked:
- https://www.python.org/doc/versions/ : 3.14.10 (25 Oct 2026) remains the latest listed 3.14 release; no supported newer 3.14 Windows runtime containing both fixes has been verified.
- https://raw.githubusercontent.com/python/cpython/v3.14.10/PCbuild/get_externals.bat : exact upstream Windows source-dependency pins include OpenSSL 3.5.9 and SQLite 3.50.4.0.
- https://openssl-library.org/news/vulnerabilities-3.5/ and https://www.sqlite.org/cves.html : target fixes 3.5.10 and 3.54.0 respectively. These are targets for this set of findings, not blanket security clearance.

Decision: preserve the approved Python 3.14.10 runtime in current private 1.0.2; no DLL transplant or unvalidated 3.15 ABI migration. Do not claim a patched runtime or lower the build floor. When a supported candidate exists, verify official Windows provenance and embedded library versions, then targeted import/HTTPS/SQLite and native package compatibility before considering an explicitly authorized new private build. The current runtime checker measures compatibility floors only, not security clearance. No new CI necessary without a code/runtime change. The failed Community-1 gate and editorial pause remain unchanged.

Next separate dependency: recover original private receipts for exact native review and authorized MSIX acceptance. Production signing/update activation and public distribution remain blocked. No new installer, package, code change or publication.
