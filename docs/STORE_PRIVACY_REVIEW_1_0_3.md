# MeetingSplit 1.0.3 — Microsoft Store privacy/security gate (30 Nov 2026)

Status: **NO-GO for Store submission**. This is a requirements assessment, not legal advice or a certification decision.

## Source policy

Microsoft Store Policies v7.20, published 15 Sep 2026 and effective 22 Oct 2026:
https://learn.microsoft.com/en-us/windows/apps/publish/store-policies

Section 10.5.1: products that inherently access personal information, including Win32 products, must maintain a privacy policy and provide its HTTPS URL in Partner Center. The policy must identify data accessed/collected/transmitted, purpose, storage/security, disclosure recipients, user controls and access, and remain current.

Section 10.5.4: if a product collects, stores or transmits personal information, it must do so securely using modern cryptography.

Section 10.5.2 requires express in-product opt-in and later withdrawal where customer personal information is published to an outside service through the product. Section 10.5.3 requires express written consent and withdrawal for personal information of a non-customer shared through the product. These requirements become directly material if MeetingSplit adds direct AI/cloud upload; the current manual export only prepares files for the user and does not itself upload them.

## Actual 1.0.3 implementation compared with policy

- MeetingSplit handles audio, voices, transcripts, names, minutes, revisions and exports. These are personal information or may be associated with identifiable participants.
- The privacy draft explicitly says ordinary output files are not encrypted and uninstall does not remove the selected data folder. This is transparent disclosure, but it does not satisfy 10.5.4 by itself.
- There is no verified at-rest encryption implementation for recordings/transcripts/results or documented key management/recovery path in the candidate.
- The bilingual privacy draft still has publisher legal identity and privacy contact placeholders; no public HTTPS privacy URL exists.
- The app has no participant-consent/withdrawal workflow. The owner must determine lawful recording basis and participant notices for all supported jurisdictions; for direct external sharing, the 10.5.2/10.5.3 UI and written-consent requirements must be addressed.
- Optional component/model downloads and PayPal open external providers; disclose request metadata and provider handling. Local Ollama remains a loopback service; manual AI exports are user-controlled. Do not claim no network activity at all.
- No Store identity, Partner Center submission, certification, or public release is authorized.

## Required before Store consideration

1. Design and implement modern encryption for stored personal information, including data-folder migration, backup/recovery, key protection, export behavior, and failure recovery. Do not silently break existing user data.
2. Complete legal review of recording/participant consent, privacy controls and any external disclosure path.
3. Owner supplies publisher legal identity, verified privacy contact and public HTTPS privacy-policy URL; publish the bilingual policy only after review.
4. Re-test actual application storage, encryption, recovery, exports and uninstall/retention behavior; update the policy to match actual behavior.
5. Revisit direct AI/API integration separately; no upload or telemetry may be implied by the manual export path.

The private MSIX feasibility test is separate and can validate packaging/runtime only. It does not clear Store privacy requirements. `release_allowed=false` remains mandatory.


## 30 Nov 2026 — QA prototypes do not close the storage requirement

Merged QA-only work now verifies Windows CNG AES-256-GCM/DPAPI primitives, a bounded in-memory chunked container, and read-only BitLocker status detection. No production file storage, migration, recovery-key export or secure transient workspace has been implemented. The Windows Server 2022 runner reported C: fully decrypted and unprotected. The volume-status WMI methods require administrator privileges, so a normal app may receive unknown; unknown is not proof of protection.

A second QA branch is testing an unknown-length encrypted stream into FFmpeg stdin, avoiding plaintext temp paths for that isolated media operation. It is not yet accepted, not integrated with Faster-Whisper or the app, and cannot be treated as Store compliance. The actual 1.0.3 candidate continues to store personal data in plaintext. Store NO-GO remains unchanged.


## Streaming-media proof update (30 Nov 2026)

PR #36 adds a QA-only unknown-length encrypted stream container and confirms real FFmpeg/ffprobe can consume authenticated plaintext chunks from stdin and emit PCM through stdout without a plaintext intermediate file (16 focused tests; full PR CI passed). The decoder can emit earlier authenticated chunks before the final manifest is checked, so any authentication failure requires killing the downstream process and discarding all output. This has not been integrated with Faster-Whisper or MeetingSplit's full job/audio pipeline. The app's current personal-data files and ZIPs remain plaintext; Store NO-GO remains.

## 30 Nov 2026 — current source versus private package

PRs #57–66 integrate protected queue admission, separate dictionary/profile/meeting/root recovery, copy-only legacy preservation, native QA dispatch, and source CPU cancellation/recovery. The focused run 46467560101 confirmed a two-window synthetic job resumed only the missing window and reported no remaining files in its dedicated temporary directory. This evidence does not cover pagefile/crash dumps, forensic deletion, general filesystem tracing, frozen NVIDIA, or public activation. PR #67 is merged (CI 46468699671 successful) but supplies a frozen-only acceptance entry point, not an executed GPU test.

The old private 1.0.3 package predates these changes. Ordinary installed 1.0.2 output is still unencrypted. Historical source files intentionally remain untouched; unadmitted recordings are not inside portable protected-root backup. Protected mode remains QA-only, and Ollama is excluded from that mode. The Store privacy, exact Qt source/notice, publisher identity/contact, HTTPS policy and signature requirements remain open. Do not promote any release gate solely on the basis of source-only tests.
