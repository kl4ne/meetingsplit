<div align="center">

<img src="assets/meetingsplit.png" width="120" alt="MeetingSplit app icon" />

# MeetingSplit

### Windows v1.0.2 — private candidate source

**A premium, privacy-first Windows application for intelligent audio splitting, local transcription, and structured meeting notes.**

**English · Español · Mixed-language recordings**

[Overview](#overview) · [Preview](#preview) · [Features](#features) · [Getting started](#getting-started) · [Development](#development) · [Español](#español)

</div>

> [!IMPORTANT]
> **Private candidate source: v1.0.2; the previously delivered 1.0.1 remains the verified baseline.** Audio splitting and local transcription are available, including both timestamped and plain-text exports. The Setup and portable packages were validated and delivered privately; public binary distribution and Ollama editorial acceptance remain gated. See the [1.0.1 integration record](docs/RELEASE_1_0_1.md).

---

## Windows storage and NVIDIA runtime

The app accepts folders on **verified internal C: or D:** drives, and deliberately refuses USB/removable/network targets and folders inside OneDrive, Google Drive, Dropbox or iCloud Drive. In Windows, choose a non-synced folder such as `C:\MeetingSplit` (if writable), or a directory under `%LOCALAPPDATA%`. D: is verified using Windows Storage with a CIM fallback for systems where `Get-Disk` reports an unavailable bus type. Unknown physical connections remain blocked for safety.

NVIDIA GPU transcription requires **CUDA 12 cuBLAS and cuDNN 9**, beyond the driver. Optional setup downloads pinned official NVIDIA archives into a validated internal folder, registers them only for this process, and tests lazy inference in an isolated child. CPU fallback remains available. No driver, System32 or global PATH changes occur. The base installer does not contain these archives.

**Optional local minutes.** Meeting Split uses `qwen3.5:9b` through the local Ollama service. The readable minutes omit timecodes and tables. Source timecodes remain in the transcript and evidence JSON. The meeting export opens with one `RESULTADOS_COMPLETOS` folder containing categorized files.

If CUDA is unavailable, the app can fall back to CPU and use the `small` model instead of Medium or Large. Accuracy may be lower. See the [1.0.1 test record](docs/RELEASE_1_0_1.md) for what was and was not verified.

## Overview

MeetingSplit helps turn long recordings into manageable, verifiable information. It is designed for meetings of roughly **one to three hours**, including conversations that switch between English and Spanish.

1. **Import** a recording from your computer or a locally available file synced from iCloud Drive or Google Drive.
2. **Split** it into AI-friendly segments using speech/silence boundaries, safety overlap, and coverage checks.
3. **Transcribe locally** using Faster-Whisper, with optional NVIDIA GPU acceleration and a CPU fallback.
4. **Export** audio parts, timestamped and plain-text transcripts, subtitles, and structured prompts for ChatGPT or Gemini.
5. **Prepare a summary and/or minutes** using an optional locally running language model, or by taking the exported results to your existing AI subscriptions.

MeetingSplit **does not require a cloud account for the audio processing engine**. Models may need to be downloaded on first use. Sending content to ChatGPT or Gemini is a separate, user-initiated action.

## Preview

[English screenshot](assets/screenshots/settings-en.png) · [Captura en español](assets/screenshots/settings-es.png). These are historical screenshots for layout reference, not images of the current Windows build.

**Design direction:** cinematic navy and warm gold, high-density visual assets, crisp typography, five individual screens rather than a long scrolling page. The display language preference persists independently of transcript and report language preferences.

### Five dedicated screens

`Home` · `Import` · `Settings` · `Processing` · `Results`

## Readability

The five screens use enlarged type in both English and Spanish. Each screen adapts without stacking separate pages.

## Features

| Capability | Current source status |
| --- | --- |
| Native Windows interface (PySide6 + Qt WebEngine) | Windows 1.0.1 packaged UI smoke test passed; see integration record |
| English interface by default, switchable to Spanish | Implemented; browser/UI tests completed |
| Independent screens and permanent developer credit | Implemented; browser/UI tests completed |
| Import MP3, M4A, WAV and other FFmpeg-supported formats | Implemented; format-dependent validation pending |
| Silence-aware splitting, bounded overlap and coverage manifest | Implemented; engine tests completed |
| Local transcription with Faster-Whisper | 1.0.1 frozen CPU transcription passed on synthetic speech; exact GPU/long-transcription acceptance pending |
| TXT, JSON, SRT, audio chunks and ZIP export | Implemented; integration tests completed |
| Optional local summary / meeting minutes via Ollama | Integrated; quality validation pending |
| ChatGPT/Gemini preparation and prompts | Implemented; **no direct paid-plan API assumption** |
| Choose a local data folder per computer | Only verified internal drives are accepted as automatic output destinations |
| Windows portable build / installer recipe | 1.0.1 Setup and portable validated for private delivery; public distribution remains closed |

### Bilingual by design

The language switch changes **the application interface**, not the recording language. Audio may contain Spanish, English, or both. Transcript and output-document language are separate settings.

### Privacy and storage

- Meetings are processed locally; no MeetingSplit server receives the recordings.
- The original audio file is left unchanged.
- Users choose where local models, temporary files, transcriptions, and results are stored.
- Removable USB drives and cloud-synced locations are not intended as automatic output destinations; users can still **import** recordings from synced folders.
- Initial model downloads and any explicitly opened external links require Internet access.
- Third-party AI services receive meeting content **only if the user chooses to upload it**.

> Obtain permission from meeting participants where required by applicable law before recording or processing conversations.

## Getting started

### Windows packages

The 1.0.1 Setup and portable are two ways to use the same version, not separate releases. They were delivered privately and are not published on GitHub Releases. The GitHub source ZIP is not the installer.

### For developers and testers

**Requirements:** Windows 11 x64, Python 3.14.10 x64 (required by the Windows scripts), FFmpeg + FFprobe, and the dependencies in [`requirements.txt`](requirements.txt). NVIDIA GPU is optional. Inno Setup is optional for installer packaging.

```powershell
# In the repository root — prepare a local development environment
.\scripts\instalar.bat

# Ensure FFmpeg and FFprobe are available in bin\ or on PATH
.\scripts\diagnostico_windows.bat

# Run the development desktop application
.\scripts\abrir.bat
```

After installing the dependencies, the self-check can also be run without opening any meeting:

```powershell
.\.venv\Scripts\python.exe run.py --self-check diagnostics.json
```

Building a Windows executable: read [`COMPILACION_WINDOWS.md`](COMPILACION_WINDOWS.md) before running `scripts\compilar_windows.bat`.

### GitHub Actions

The [Windows workflow](.github/workflows/windows-build.yml) runs repository tests and dependency-audit reports only. Public CI rejects legacy binary packaging requests; owner-only Windows packages require a separately authorized private delivery procedure. See the [1.0.1 integration record](docs/RELEASE_1_0_1.md) for evidence from the exact private packages and the remaining checks for public distribution.

The extracted portable supports `MeetingSplit.exe --minutes-qa <synthetic QA folder>` for local recovery QA. Supply only `synthetic-transcript.json` (a `segments` array with `start`, `end` and `text`) and `synthetic-part.mp3` in that folder. The command uses an existing verified local Ollama model and writes the report and ZIP in a new test project. It exercises recovery and export. Review the generated minutes separately for factual coverage.

## Development

```text
MeetingSplit/
├── .github/workflows/   # Windows tests and dependency audit
├── assets/              # Application icon and authentic screenshots
├── desktop/             # Qt desktop window, local storage, diagnostics
├── engine/              # Audio, splitting, transcription, exports, reports
├── ui/                  # Luxury bilingual desktop interface
├── scripts/             # Development and Windows packaging helpers
├── tests/               # Engine, interface, limits and packaging checks
├── run.py               # Native app entry point
├── requirements.txt
├── MASTER_STATUS.md     # Latest validated checkpoint
└── COMPILACION_WINDOWS.md
```

For current test evidence and remaining public-distribution checks, see the [1.0.1 integration record](docs/RELEASE_1_0_1.md) and [project status](MASTER_STATUS.md). Older versions and milestones are recorded in the [changelog](CHANGELOG.md).


## Free to use · Voluntary support

MeetingSplit is **free to use**. **No donation is required** to access its features. A discrete **Support Development / Apoyar el desarrollo** button opens the owner's PayPal-hosted support button **in the system browser, only after the user clicks**. The local audio interface never loads the PayPal SDK. Payment requires Internet, but local audio processing does not.

- Support opens the official PayPal contribution URL directly in the external browser, only after a user click. No PayPal SDK or card collection is loaded inside MeetingSplit.
- Contributions are **optional and not charitable tax-deductible donations**. PayPal transaction fees may apply.
- **GitHub Sponsors** may be added later when an official sponsorship link exists; Ko-fi is not required.
- Free personal, educational, church, nonprofit, and internal business use is allowed under the custom [MeetingSplit Freeware License](LICENSE). This is **not an open-source license**; redistribution and resale of the Software require permission.
- [How support works (EN/ES)](docs/VOLUNTARY_SUPPORT.md)

**Designed & Developed by Roberto S. Macfie**  
© 2026 Roberto S. Macfie. All rights reserved.

### Español — Programa gratuito y aportaciones voluntarias

MeetingSplit se distribuye gratis. El botón **Apoyar el desarrollo** abre la página del botón oficial de PayPal en tu navegador habitual, solo si decides pulsarlo. Nunca se exige pagar para usar la aplicación y los audios siguen procesándose localmente. Las aportaciones no son donaciones benéficas deducibles de impuestos.

---

## Español

<details>
<summary><strong>Leer resumen e instrucciones en español</strong></summary>

### ¿Qué es MeetingSplit?

MeetingSplit es una aplicación de escritorio para **Windows 11** que divide grabaciones extensas mediante pausas inteligentes, las transcribe localmente y prepara archivos para crear resúmenes y minutas. Está diseñada para reuniones en español, inglés o ambos idiomas.

**No es una página web ni un servicio de suscripción.** La aplicación trabaja sobre archivos locales y utiliza el disco de cada computadora. Importar una grabación desde una carpeta sincronizada es diferente de subir sus resultados a Internet.

### ¿Qué incluye el código actual?

- Cinco pantallas individuales: Inicio, Importar, Configuración, Procesamiento y Resultados.
- Selector **English / Español** visible en la interfaz, con inglés predeterminado.
- Selección de carpeta de datos por equipo, compatible con computadoras de uno o varios discos internos.
- Cortes inteligentes con solapamiento y verificación de cobertura.
- Transcripción local con Faster-Whisper y aceleración NVIDIA opcional.
- Exportación de audio, transcripción TXT/JSON, subtítulos SRT y ZIP.
- Preparación para ChatGPT/Gemini y generación local opcional de resúmenes/minutas mediante Ollama.

### ¿Ya puedo instalarlo?

**Candidato de código Windows 1.0.2; Setup y portable 1.0.1 fueron entregados en privado.** Para dividir y transcribir sin Ollama, deja desmarcada la minuta automática local. La minuta local usa `qwen3.5:9b` y se presenta sin tablas ni marcas de tiempo. La transcripción completa y el JSON conservan las referencias; el TXT adicional sin marcas conserva los números pronunciados. El ZIP de la reunión agrupa los resultados en una sola carpeta `RESULTADOS_COMPLETOS`.

### Compilación y estado de la minuta

El flujo [Windows build](https://github.com/kl4ne/meetingsplit/actions/workflows/windows-build.yml) ejecuta pruebas automatizadas. El flujo público rechaza las solicitudes antiguas de empaquetado y no sube binarios. Los paquetes privados requieren autorización y un procedimiento de entrega separado.

En 1.0.1, Ollama sigue siendo opcional y la calidad editorial de las minutas no se ha aprobado. El [registro 1.0.1](docs/RELEASE_1_0_1.md) distingue lo verificado en Windows de lo pendiente. El [cierre técnico](docs/MINUTES_FUTURE_HANDOFF.md) conserva las pruebas y decisiones anteriores.

### Privacidad

El motor de audio no necesita subir las grabaciones a servidores de MeetingSplit. Los modelos pueden requerir descarga inicial. Si decides enviar audios o transcripciones a ChatGPT o Gemini, se aplican las condiciones de esos servicios.

</details>

## Licensing and third-party software

**MeetingSplit Freeware License:** See the full terms in [`LICENSE`](LICENSE). The application is free to download and use for personal, educational, church, nonprofit, and internal business purposes. Voluntary PayPal contributions are optional. The custom license restricts republishing, redistribution, resale of MeetingSplit itself, and distribution of modified versions without written permission. Public visibility of source code does **not** make this an OSI-approved open-source project.

**Licencia de uso gratuito (español):** puedes descargar e instalar MeetingSplit gratis y utilizarlo en casa, en la iglesia, en estudios o dentro de una empresa. Las aportaciones son voluntarias. No se autoriza vender el software, redistribuirlo ni publicar versiones modificadas sin permiso escrito. Consulta los términos completos (en inglés) en [`LICENSE`](LICENSE).

This project depends on software with **separate licenses** (including Qt/PySide6, Faster-Whisper, FFmpeg, and any downloaded AI models). A distribution must audit and comply with the exact dependencies, codecs, build variants, and model licenses it ships. No bundled third-party license review has yet been signed off.

---

<div align="center">

**Designed & Developed by Roberto S. Macfie**

<sub>MeetingSplit · Independent Windows desktop software · Windows source v1.0.2 (candidate)</sub>

</div>

### Direct support link

The optional **Support Development** control opens [https://www.paypal.com/ncp/payment/XPUK3HVHJW8KE](https://www.paypal.com/ncp/payment/XPUK3HVHJW8KE) in the user's default browser. Payments are handled by PayPal, not MeetingSplit.
