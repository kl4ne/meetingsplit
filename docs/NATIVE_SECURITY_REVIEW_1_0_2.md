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
