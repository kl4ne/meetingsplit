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

## 2026-11-29 — SDK schema passed; packaged-desktop synthetic runtime

Run 46277889704 job 141393188539 completed success; actual MakeAppx validated the synthetic full-trust x64 layout. Not actual MeetingSplit packaging, certification or execution. Next probe qa/msix_runtime_probe.cs (0214079), workflow 6267aed, [46278156751](https://github.com/kl4ne/meetingsplit/actions/runs/46278156751) queued. Compiles only a synthetic C# test executable, packages fixed dummy identity, creates a two-hour self-signed code-signing certificate in disposable Windows runner, trusts only that public certificate locally, signs and registers QA package, uses application activation manager to check packaged identity, write/read synthetic external data, HKCU roundtrip and child process identity; removes synthetic package and checks external file survives uninstall. Finally attempts cleanup of exact certificate and temporary files. No certificate export with private key, signing production app, owner-machine changes, actual MeetingSplit package or upload. Test can fail if Server 2022 runner does not support registration/activation; inspect stage before attributing failure to application. Microsoft references: https://learn.microsoft.com/en-us/windows/msix/package/sign-msix-package-guide ; https://learn.microsoft.com/windows/msix/detect-package-identity . Actual Qt, QSettings migration, storage IOCTL, CUDA, Ollama, LGPL replacement and Store certification remain untested. No costs or accounts incurred; release_allowed=false.

## 2026-11-29 — Appx host correction, targeted retry

Run 46278156751 job 141394014321 failed before fixture generation, certificate creation, registration or activation: Windows Server 2022 PowerShell 7 found Appx but could not load it, error 0x80131539 (Operation is not supported on this platform). No actual application or synthetic runtime behavior evaluated by that run. The SDK-only result remains approved. Corrected only workflow host to Windows PowerShell 5.1 with explicit Desktop edition check and Import-Module Appx, commit b5ff868. Targeted retry [46278269353](https://github.com/kl4ne/meetingsplit/actions/runs/46278269353) active. No change to synthetic probe, signing scope, actual 1.0.2, release gates or owner PC. If native Appx is unavailable even in Windows PowerShell, record runner limitation and use a supported disposable desktop environment later, without repeated blind retries. No purchase, real package or publication.

## 2026-11-29 — Appx host passed; correct compiler source path

Run 46278269353 job 141394370339: Windows PowerShell 5.1.20348.5773 successfully imported Appx, so the previous host limitation was resolved. Fixture generation completed, but csc returned CS1504 resolving qa/msix_runtime_probe.cs incorrectly to the repository root; no synthetic package signing, installation or activation occurred. Corrected only compiler argument to a resolved absolute Windows path, commit d2040d5; targeted retry [46278381617](https://github.com/kl4ne/meetingsplit/actions/runs/46278381617) active. No production change, certificate purchase, actual MeetingSplit packaging or release. SDK schema remains approved; runtime acceptance pending. If another failure appears, inspect exact stage and avoid repeating unchanged checks.

## 2026-11-29 — synthetic runtime passed; upgrade persistence test

Run 46278381617 job 141394730766 success: native Appx in PowerShell 5.1, disposable package signed with temporary local test certificate, registered and activated (PID 3804); actual process and child reported the registered package identity, HKCU roundtrip and external synthetic file survived uninstall. No real MeetingSplit, Store certification or production signature. Next separate upgrade probe fee72e8 seeds registry/external data once, reads existing values before writing any new data after upgrade; workflow ccb1482 [46278547967](https://github.com/kl4ne/meetingsplit/actions/runs/46278547967) queued. Two dummy versions 1.0.2.0/1.0.3.0, same temporary signing certificate and package family, exact external SHA256 retained, no version change to actual app. This tests packaged-to-packaged persistence only, not migration from Inno Setup, QSettings, Qt or CUDA/Ollama. No actual package upload, user-machine change, account, expense or public release. Cleanup remains scoped to disposable runner. Next inspect terminal upgrade result and then actual-app compatibility scope; do not infer it from C# probe.

## 2026-11-29 — synthetic upgrade passed; actual Qt runtime probe

Run 46278547967 job 141395267445 success: both dummy package versions signed, registered and activated with same package family; the second probe read the existing HKCU state and external file before writes, external SHA256 unchanged across update and data survived uninstall. No actual MeetingSplit upgrade. New minimal Qt probe 68af7bc and workflow 2278cff [46278728902](https://github.com/kl4ne/meetingsplit/actions/runs/46278728902) active. Uses isolated Python 3.14.10 and pinned PySide6/PyInstaller top-level versions matching 1.0.2; freezes only synthetic test app, packs/signs/registers dummy identity with temporary local test certificate, exercises local WebEngine DOM and nonempty widget grab, QSettings persistence between two activations and QtMultimedia imports. Interceptor blocks external page requests; not a comprehensive network isolation test. No production payload, actual app migration, GPU, physical audio playback, publication or signing authority. Review exact runtime result before claiming compatibility. No paid service purchased. release_allowed=false.

## 2026-11-29 — storage policy parity probe

Qt probe 46278728902 remains in progress, freezing the synthetic test app. Prepared separate minimal probe 04890f1 and workflow 2e45445 [46278933356](https://github.com/kl4ne/meetingsplit/actions/runs/46278933356) active. Imports unchanged desktop/storage.py from 1.0.2, checks actual Windows drive type/native and effective bus, policy decision on synthetic user-profile directory, cloud-folder rejection, and simulated USB/network/unknown/virtual bus guards. Compares identical frozen probe outside and inside dummy MSIX identity; does not require virtual runner disk to be allowed or override original policy. Only disposable fixture, temporary local test certificate and cleanup; no real app packaging, physical USB/NVMe acceptance, settings migration, production changes, or publication. If parity fails, inspect actual field difference; do not weaken storage restrictions. Next inspect Qt and storage terminal results. release_allowed=false.
