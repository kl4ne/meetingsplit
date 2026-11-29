# Microsoft Store — MSIX feasibility for MeetingSplit 1.0.2

29 November 2026. Owner authorizes exploring distribution only if free. No submission, account creation, purchases, real application package or modification to installed 1.0.2. The speaker evaluation remains blocked by personal model-access acceptance.

## Verified distribution route
Microsoft Learn states that individual developer onboarding is free and requires personal identity verification. The Store signs certified MSIX submissions at no cost; MSI/EXE submissions need publisher-provided trusted signatures. Store MSIX updates are provided by the Store. The existing custom updater must remain disabled; do not combine its independent rollback design with package identity or virtualized registry without a separate review.

References:
- https://learn.microsoft.com/windows/apps/publish/whats-new-individual-developer
- https://learn.microsoft.com/windows/apps/package-and-deploy/code-signing-options
- https://learn.microsoft.com/windows/apps/package-and-deploy/choose-distribution-path
- https://learn.microsoft.com/windows/msix/msix-containerization-overview
- https://learn.microsoft.com/windows/msix/desktop/desktop-to-uwp-behind-the-scenes
- https://learn.microsoft.com/windows/apps/package-and-deploy/app-capability-declarations

## Source compatibility review
| Area | Existing 1.0.2 | MSIX validation needed |
|---|---|---|
| Package identity | Inno Setup per-user install, original app version 1.0.2 | Store-assigned name/publisher, four-field package version, x64. Do not invent production identity. |
| Desktop process | PySide6 Qt/WebEngine, child worker executables | Packaged classic mediumIL/full trust, runFullTrust declaration subject to Store review; actual UI, worker spawn, DLL discovery, Qt sandbox and audio playback under identity. |
| Storage | desktop/storage.py selects internal non-cloud directory, verifies bus type via Win32 IOCTL and PowerShell fallback | Verify chosen external-to-package data roots persist through upgrade/uninstall, internal-vs-USB enforcement stays intact. Do not weaken storage guards. |
| Settings | QSettings registry; component dialog reads configured data root | Determine migration and virtualization effects; never assume existing unpackaged settings automatically transfer. Preserve owner-selected data. |
| Optional CUDA/Ollama | explicit opt-in, vendor terms, downloads to selected root, minimum disk space and real probe | Store certification/policies for external executable downloads, runtime loading and subprocesses, notices and consent; no driver/system modifications. |
| Updates | inactive offline verifier, private installer | Store-delivered updates only in Store edition; retain independent updater disabled. |
| Licensing | native package receipt/notice review remains open | Qualified review and corresponding-source provision plus actual LGPL replaceability under MSIX protected installation; no legal clearance from a manifest. |
| Privacy | local audio/transcription; manual AI export | Document local processing, optional network provisioning, any third-party disclosures and privacy policy; no private meeting content submitted for certification. |

## Synthetic SDK schema check
Branch feature/msix-feasibility, generator 90d8617, workflow e71db50, run 46277889704 in progress. Fixed QA identity, synthetic PNGs and disposable SDK-test executable only; MakeAppx validates manifest/package layout without disabling validation, no signing, install, actual MeetingSplit payload or upload. Temporary fixture deleted after test. Windows 10 build 19041 minimum is a provisional schema fixture constraint, not a production compatibility promise. No app package build authorization inferred. Next inspect exact run result; if green, design isolated runtime compatibility checks without risking owner data. Actual package creation, Store identity, privacy policy, certification and legal review remain separate. release_allowed=false.
