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
