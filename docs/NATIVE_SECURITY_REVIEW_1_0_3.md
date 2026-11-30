# Fase 5 — 1.0.3 privada compilada; recibos recuperados y reconciliados

[Run 46340673420](https://github.com/kl4ne/meetingsplit/actions/runs/46340673420), job 141591322381, success; fuente d137540b505a21f1820c6fc369df14b5b1123924, workflow ad6e3a2e58364910a328527e31e5f9399a1e977f. 790 pruebas aprobadas, 2 omitidas; 837 archivos/239 binarios nativos, inventario ZIP coincide con frozen; clean install, self-check, UI EN render/teardown, reinstalación, uninstall y datos externos preservados. No aceptación física GPU, upgrade desde 1.0.2, cancelación interactiva ni firma.

Artefactos cifrados independientes: portable 15342840349, Setup 15342651281, recibos 15342318763. Recibos descargados; SHA-256 exterior f1eea98fb406580498059a6522bfa80cf32c0d67c6975f6de1c33088fdef582e e interior sellado 0f173c7e673ee3e61195a5b8d8a16cd58a7c67935021ce1a35aac11f702f2543 coinciden con Actions. Descifrado autenticado correcto, ZIP CRC correcto, 304 entradas y 169 archivos legales. Independientemente reconciliados 837 archivos, 239 registros nativos (hash/tamaño), 235 coincidencias con inputs, cuatro sin coincidencia: MeetingSplit.exe generado (PE 1.0.3.0) y msvcp140.dll/vcruntime140.dll/vcruntime140_1.dll (PE 14.52.37029.0; origen oficial y redistribución aún por verificar). cuDNN 9.1.0.70, SHA256 c07cc47f2fa4a566593c7af4aa7e57edf09a985a0fddd14cb8d6f456e252af05, coincide exactamente con input CTranslate2 4.6.2. No equivale a derecho de redistribución NVIDIA. Recibo LGPL real incluye FFmpeg shared/version3, x264/x265 deshabilitados, sin flag explícito GPL/nonfree; revisar fuentes/avisos, dependencias y reemplazo. El único aviso identificado específicamente en carpeta PySide6_WebEngine es LicenseRef-Qt-Commercial.txt; no acredita cobertura Chromium. Runtime anterior permanece Python 3.14.10/OpenSSL 3.5.9/SQLite 3.50.4; seguridad y licencias siguen abiertas.

SHA256 del portable declarado por recibo: 479cfcd2c32dd2890fb372306d15304e4874f13f9dc499f8989e98c74c11ce66. Setup: 87797120e0d5b2bcab7d827f15951427315192a0eec9c7350eb0600453345f90. Aún no se descargaron ni cotejaron esos dos binarios fuera del runner. No publicar recibos completos ni claves. El nuevo candidato resuelve la falta de recibos para SU versión, no recupera los originales 1.0.2. Siguiente: preflight MSIX adaptado a 1.0.3 (837/239/4/1), validar portable exacto y preparar ensayo aislado sin publicar ni modificar instalación. Mantener release_allowed=false y actualizador/desarrollo editorial/diarización automática desactivados.

---


## Microsoft Visual C++ runtime — exact source and redistribution gate

The private 1.0.3 receipt identifies these three unmatched files and SHA-256 values:
- `_internal/msvcp140.dll` — 652,136 bytes, `59d325227321d52b9a523ea401ce6787a5d59f78229a0ff3a6f124e5d3445685`
- `_internal/vcruntime140.dll` — 176,488 bytes, `eb1ee979bf02324712346e5bdbfc59c785388bc50d18cc2688aae4b0734915a0`
- `_internal/vcruntime140_1.dll` — 50,544 bytes, `a14b4a42a2c6df04d6d53a8340816023d953406f7f3d94996c7cab30c414ff63`
All have PE file/product version 14.52.37029.0. This version is listed in the Windows 2022 runner image inventory for its Microsoft Visual C++ runtime, which makes the runner's installed redist a plausible source, but version equality is not byte provenance. Exact hash matching to files under the licensed Visual Studio `VC\\Redist\\MSVC\\...\\x64\\Microsoft.VC143.CRT` path is still required.

Microsoft's official redistribution guidance says distribution of individual Visual C++ runtime binaries is limited to licensed Visual Studio users and subject to the applicable license terms. It permits certain files from the Visual Studio `VC\\Redist` tree to be copied unmodified, subject to those terms; this is not blanket permission for arbitrary copies or files from debug/nonredistributable directories. Verify the precise path, file hashes, signer and the applicable licensed toolchain before treating these three files as redistributable.

Sources:
- Microsoft, Redistribute Visual C++ Files: https://learn.microsoft.com/cpp/windows/redistributing-visual-cpp-files
- Microsoft, Visual Studio 2026 redistribution list: https://learn.microsoft.com/en-us/visualstudio/releases/2026/redistribution
- GitHub Actions Windows 2022 image inventory (runtime version only): https://github.com/actions/runner-images/blob/main/images/windows/Windows2022-Readme.md

## NVIDIA / CTranslate2 note

The receipt's cuDNN 9.1.0.70 binary hash matches the CTranslate2 4.6.2 build input recorded by the workflow. That proves a local input match, not that CTranslate2's license grants redistribution of NVIDIA's proprietary library. CTranslate2's installation documentation states that its Windows wheels support GPU execution and describes CUDA/cuDNN prerequisites; the exact included DLL and NVIDIA's applicable redistribution terms must be reviewed independently. Do not remove or replace the DLL on a speculative basis; no production GPU gate is accepted here.

Sources:
- CTranslate2 installation: https://github.com/OpenNMT/CTranslate2/blob/master/docs/installation.md
- CTranslate2 4.6.2 Windows wheel metadata: https://pypi.org/project/ctranslate2/4.6.2/
- NVIDIA cuDNN 9.1.1 acknowledgements: https://docs.nvidia.com/deeplearning/cudnn/backend/v9.1.1/reference/acknowledgements.html

Disposition unchanged: license/security gates remain open; no public distribution or Store submission.


## 2026-11-30 — Qt WebEngine redistribution blocker confirmed against exact wheel fingerprint

The frozen 1.0.3 inventory contains PySide6_WebEngine 6.12.0.140 and reports Qt WebEngine 6.140.0, Chromium 140.0.7339.225, security patch 152.0.7977.83. The installed wheel hash was not captured in the build receipt, so do not claim a byte-for-byte match to PyPI. However, the official PyPI release page and the Qt Forum thread describe the same package version and exact Windows x64 wheel hash f9b61b1d457a591ee590a6b80515f25a3e61e2576a2a0a70566380f9d9de4ab0. The forum topic is marked **Unsolved**. A Qt moderator states that Qt for Python 6.12.0 inadvertently shipped a pre-release version of WebEngine/PDF and that the exact source tag/commit is not known to them. The follow-up requests exact source, Chromium/PDFium source, build configuration and complete third-party notices; no maintainer answer is present in the inspected thread. Treat exact corresponding source and notices as a hard redistribution blocker, not something that can be cured by adding a generic Chromium license list.

Official Qt guidance says Qt WebEngine embeds Chromium in QtWebEngineCore, needs both Qt and Chromium licenses, and its Chromium component set has LGPL 2.1 as the most restrictive license. Qt 6.12 now releases WebEngine separately, with versioning such as 6.140.0. This makes the 6.12.0.140 wheel's pre-release provenance particularly material. Do not replace the pinned wheel with an unverified 6.140.x package or infer compatibility from a version string. Obtain a written Qt maintainer response identifying the exact Windows wheel source revision, third-party attribution bundle and source obligations, or choose a different supported WebEngine build after compatibility QA.

Package notice inventory gaps from the actual 837-file manifest:
- `tokenizers 0.23.3` is shipped as a native `.pyd` but no license file is in the frozen inventory. Its upstream license is Apache-2.0.
- `Cython 3.3.2` code is also present in the frozen package, but no license file is in the frozen inventory. Its upstream license is Apache-2.0.
- CTranslate2 MIT text is present under `docs/third-party-licenses`; PySide6's Qt LGPLv3/GPLv3 texts and Chromium's LGPL2.1 text are present, but the complete build-specific Chromium third-party attribution and matching source are not.
- FFmpeg 8.1.3 receipt shows `--enable-version3`, with GPL/nonfree/x264/x265 disabled. Therefore the FFmpeg LGPLv3 text must be explicitly presented for that binary; the current bundled file is named `Qt-6.12.0-LGPL-3.0.txt` (same license family but misleading label), while `FFmpeg-LGPL-2.1.txt` alone is not the correct FFmpeg version-3 text.

Next legal-documentation action: add the exact Apache-2.0 notices for shipped Tokenizers/Cython, clearly named FFmpeg LGPLv3 text, and the full Chromium attribution/source package only after Qt identifies the exact corresponding release materials. These additions require a new private package build before they can be considered included; they do not retroactively alter the existing 1.0.3 candidate. Keep release gate false.

Sources checked 30 November 2026:
- PyPI exact PySide6-WebEngine 6.12.0.140 release and Windows wheel SHA-256: https://pypi.org/project/PySide6-WebEngine/6.12.0.140/
- Qt Forum, “Corresponding source code and third-party notices for PySide6-WebEngine / Pdf 6.12.0.140 Windows wheels”, topic marked Unsolved; moderator says the wheel inadvertently shipped a prerelease WebEngine/PDF: https://forum.qt.io/topic/165231/corresponding-source-code-and-third-party-notices-for-pyside6-webengine-pdf-6.12.0.140-windows-wheels/4
- Qt WebEngine licensing (Chromium embedded; LGPL 2.1 most restrictive): https://doc.qt.io/qtforpython-6/overviews/qtwebengine-licensing.html
- Qt 6.12 third-party code list and SBOM information: https://doc.qt.io/qt-6/licenses-used-in-qt.html
- Qt WebEngine separate release cadence from Qt 6.12: https://www.qt.io/blog/new-release-cadence-for-qt-webengine-and-qt-pdf
- Tokenizers 0.23.3 Apache-2.0: https://raw.githubusercontent.com/huggingface/tokenizers/v0.23.3/LICENSE
- Cython 3.3.2 Apache-2.0: https://raw.githubusercontent.com/cython/cython/3.3.2/LICENSE.txt
- FFmpeg 8.1.3 LGPLv3 text: https://raw.githubusercontent.com/FFmpeg/FFmpeg/n8.1.3/COPYING.LGPLv3


## Qt WebEngine update — official 6.140.0 is now released; PySide binding still pending (30 Nov 2026)

Qt announced the standalone Qt WebEngine/Qt PDF 6.140.0 release on 13 November. Its release note states it can be built against Qt 6.12.0, 6.11.3, 6.11.2 and 6.8.9; prebuilt binaries are only provided against Qt 6.12.0. The release reports Chromium security patches through 157.0.8103.50. This is a valid future remediation candidate for the current Qt 6.12 base, subject to acquiring the matching extension and PySide binding and testing it.

However, PyPI still lists the installed PySide6-WebEngine 6.12.0.140 wheel as the latest PySide package; the Windows x64 wheel has no PyPI provenance. The Qt for Python development notes on 26 November still say 6.12.1 is being prepared. The official Qt Forum thread remains unsolved, with a moderator confirming that PySide6 6.12.0 inadvertently shipped pre-release WebEngine/PDF binaries and could not identify the exact source tag/commit. Therefore the released Qt C++ extension source does not, by itself, establish the exact source and binding for the existing wheel.

Do not transplant standalone 6.140.0 DLLs into the old wheel or swap to PyQt6: the latter is GPL-3.0-only absent a commercial license, and runtime replacement requires ABI/resource/notice validation. Next candidate is the official PySide6 6.12.1 WebEngine package when released, or a separately built and verified PySide binding against Qt WebEngine 6.140.0. Until then keep the WebGL mitigation, sandbox enabled, and WebEngine restricted to local trusted HTML; distribution remains NO-GO.

Sources:
- Qt WebEngine 6.140.0 release notes, compatibility and Chromium patch level: https://code.qt.io/cgit/qt/qtreleasenotes.git/about/qtwebengine/6.140.0/release-note.md
- Qt announcement of 6.140.0 release: https://lists.qt-project.org/pipermail/announce/2026-November/000691.html
- PyPI PySide6-WebEngine 6.12.0.140, release files/no provenance: https://pypi.org/project/PySide6-WebEngine/
- Qt for Python development notes, 26 Nov 2026, preparing 6.12.1: https://wiki.qt.io/Qt_for_Python_Development_Notes
- Qt forum thread, still unsolved source/notice question: https://forum.qt.io/topic/165231/corresponding-source-code-and-third-party-notices-for-pyside6-webengine-pdf-6.12.0.140-windows-wheels/4
- PyQt6-WebEngine 6.140.1 license expression GPL-3.0-only: https://pypi.org/project/PyQt6-WebEngine/6.140.1/



## 30 Nov 2026 — WebEngine mitigation merged; distribution blocker remains

PR #32 merged after focused Windows QA (3/3) and full PR CI [46349293385](https://github.com/kl4ne/meetingsplit/actions/runs/46349293385) success. The local HTML UI disables unused WebGL before loading, while retaining the Chromium sandbox and transcription GPU configuration. Main Windows CI after merge [46349677576](https://github.com/kl4ne/meetingsplit/actions/runs/46349677576) passed. This is defense in depth only; it does not patch Chromium or resolve the corresponding-source/notice issue for PySide6-WebEngine 6.12.0.140. Qt source, Chromium/PDFium source and complete third-party notices remain mandatory before redistribution.

## 30 Nov 2026 — candidate preflight recheck

The official PyPI project still lists 6.12.0.140 as its latest release (8 Oct 2026); the Windows x64 wheel has no provenance. The Qt CI snapshot directory has a 6.12.1.140 Windows x64 WebEngine/PDF wheel dated 27 Nov 2026, but this is a snapshot, not a verified stable distribution or exact corresponding-source/notice package. The Qt Forum topic remains marked unsolved; the retrieved page does not establish a complete build-specific source and attribution set.

Decision: do not substitute snapshot wheels, transplant DLLs, or change pins solely to make a candidate build. Retain existing mitigation and hard NO-GO for redistribution until exact corresponding source and notices or a properly verified replacement are obtained. This does not block preparation of source-only QA or the separately authorized isolated private test build. No native security clearance is claimed.

Sources checked:
- https://pypi.org/project/PySide6-WebEngine/
- https://pypi.org/project/PySide6-WebEngine/6.12.0.140/
- https://download.qt.io/snapshots/ci/pyside/6.12.1/latest/pyside6/
- https://forum.qt.io/topic/165231/corresponding-source-code-and-third-party-notices-for-pyside6-webengine-pdf-6.12.0.140-windows-wheels/4
