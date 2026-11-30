# Windows CNG / DPAPI storage primitive feasibility — QA only

Branch: feature/windows-cng-storage-prototype
Commit: b3e5e1e6b09e20e0cca88c6613e0360d04d7c38b
Focused Windows 2022 Actions run: https://github.com/kl4ne/meetingsplit/actions/runs/46347183724
Result: 4 passed in 0.11 seconds. PR #33: https://github.com/kl4ne/meetingsplit/pull/33 (full PR CI still pending).

The isolated QA probe calls Windows CNG (bcrypt.dll) for AES-256-GCM and DPAPI CurrentUser (crypt32.dll) for wrapping a small project key. It verifies:
- 32-byte AES key and 12-byte nonce constraints;
- AES-GCM round-trip on a payload larger than 1 MiB;
- authentication failure for modified AAD, ciphertext and tag;
- DPAPI CurrentUser protect/unprotect round-trip;
- rejection of wrong DPAPI optional entropy.

This is a cryptographic primitive feasibility result only. It does not define a production file/container format, chunk index/nonce persistence, crash-safe atomic writes, backup/recovery key flow, project migration, secure temporary workspace, cleanup after power loss, or app integration. The probe is under qa/ and is not imported by the application. Do not mark Store privacy or release security as passed.

Microsoft references:
- CNG supports AES-GCM through BCryptEncrypt/BCryptDecrypt and BCRYPT_AUTHENTICATED_CIPHER_MODE_INFO: https://learn.microsoft.com/en-us/windows/win32/api/bcrypt/ns-bcrypt-bcrypt_authenticated_cipher_mode_info
- GCM is selected with BCRYPT_CHAIN_MODE_GCM: https://learn.microsoft.com/en-us/windows/desktop/SecCNG/cng-property-identifiers
- DPAPI CurrentUser generally binds decryption to the same user credentials and usually the same computer; profile deletion/reimage requires a separate recovery plan: https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata

