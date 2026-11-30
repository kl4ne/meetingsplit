# Chunked encrypted container — QA-only prototype

Date: 30 Nov 2026
Branch: `feature/chunked-encrypted-container`
Focused Windows QA: [run 46349312206](https://github.com/kl4ne/meetingsplit/actions/runs/46349312206), 20 passed.

## Format v1 proof

- One fresh 256-bit DEK per container, wrapped with DPAPI CurrentUser and project-specific optional entropy.
- 1 MiB AES-256-GCM chunks. Nonce is a random 32-bit per-container prefix plus a monotonically increasing 64-bit chunk index. The footer uses the next index after the last chunk; indices are never reused within the DEK.
- AAD includes the complete fixed/variable header (including wrapped key, project ID, relative path, size, chunk size, nonce prefix and file ID), plus each chunk's index and length.
- An authenticated final manifest binds chunk count, total plaintext length and SHA-256 of the full plaintext.
- Decoder rejects wrong project/path, path traversal, malformed lengths, reordered chunks, truncation, modified header/chunk/footer, and trailing bytes.
- Empty files are authenticated by the final manifest.

## Test coverage

Round trips: empty, short, exact 1 MiB boundary, multi-chunk. Tampering: header, chunk ciphertext, footer tag; plus truncation, reordering, trailing bytes, wrong project/path, traversal and oversize rejection.

## Explicit limitations — do not ship

This implementation is a bounded in-memory proof (64 MiB maximum). It writes no files and is not connected to MeetingSplit. It does not establish:
- safe streaming to disk or recovery after a crash/power loss;
- secure transient plaintext workspace for FFmpeg/CTranslate2 paths;
- backup/recovery key export and clean-device restore;
- migration, atomic file replacement, ACLs, concurrency or rollback;
- key zeroization in Python process memory;
- external cryptographic review or legal/privacy compliance.

The current app continues to store meeting data and ZIP copies as plaintext. This proof does not close Microsoft Store privacy requirements. Keep `release_allowed=false`; do not use it for user data.
