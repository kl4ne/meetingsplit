# Windows volume-encryption detection — QA-only probe

Date: 30 Nov 2026
Branch: feature/windows-volume-encryption-probe
Focused Windows run: [46349908085](https://github.com/kl4ne/meetingsplit/actions/runs/46349908085), 11 passed.

## Result

The probe reads the volume containing the selected path using Microsoft's `Win32_EncryptableVolume` WMI provider. It never enables, disables, suspends or changes encryption.

The Windows Server 2022 CI runner's C: volume was reported as:
- conversion status 0 — fully decrypted;
- protection status 0 — protection off;
- encryption method 0 — none.

The probe correctly classifies this as `unprotected`. It does not infer protection from a 100% percentage; it requires the provider's explicit `FullyEncrypted` state and `Protection ON`.

## Conservative QA policy

- Accept only fully encrypted volumes with key protection on and an AES software encryption method (AES/XTS-AES).
- Reject partial, paused, decrypted, suspended/unprotected, unknown, and hardware-encryption-only states.
- If WMI is unavailable, permission is denied, or the response is incomplete, report `unknown`; never silently treat unknown as protected.
- The WMI methods require administrator privileges according to Microsoft. A normal desktop app may therefore receive `unknown` unless elevated; do not silently prompt for elevation or change volume settings.

## What this does not prove

This is only a read-only status detector. It does not encrypt MeetingSplit data, guarantee every user's system volume is protected, protect files copied to other volumes/cloud folders, prevent access while Windows is unlocked, or satisfy Store privacy requirements. It is not a replacement for application-level authenticated encryption, backup/recovery, or a secure transient workspace.

## Microsoft references

- `Win32_EncryptableVolume`: supported local NTFS volumes, live status methods, status values, and admin requirement: https://learn.microsoft.com/en-us/windows/win32/secprov/win32-encryptablevolume
- `GetConversionStatus`: values 0–5; use the status value, not rounded percentage: https://learn.microsoft.com/en-us/windows/win32/secprov/getconversionstatus-win32-encryptablevolume
- `GetProtectionStatus`: protection off/on/unknown and what each means: https://learn.microsoft.com/en-us/windows/win32/secprov/getprotectionstatus-win32-encryptablevolume

