# Streaming encrypted audio → FFmpeg pipe — QA-only proof

Date: 30 Nov 2026
Branch: feature/streaming-encrypted-audio-pipeline
Focused Windows run: [46350958078](https://github.com/kl4ne/meetingsplit/actions/runs/46350958078), 16 passed.

## What was verified

- Unknown-length v2 container; one fresh DEK per container, wrapped by DPAPI CurrentUser.
- Authenticated 1 MiB-or-smaller chunks with a per-container nonce prefix and monotonically increasing 64-bit chunk index.
- AAD binds the full header, project ID, normalized relative path, chunk index and length.
- Final authenticated manifest binds chunk count, total plaintext length and SHA-256.
- Stream reader handles short reads; writer handles short writes; decoder rejects truncation, reordering, modified header/chunk/footer, wrong project/path and trailing bytes.
- Real pinned LGPL FFmpeg/ffprobe binaries read the decrypted stream from `pipe:0`; FFmpeg decodes to `pipe:1`. The proof does not create an intermediate plaintext file.
- Empty input and unknown total size are supported.

## Important failure contract

Each chunk is authenticated before it is written to the caller's sink, but the final manifest is verified only after all chunks. Therefore a downstream process may have consumed earlier valid chunks before a damaged/truncated footer is discovered. The caller MUST terminate the process, discard all outputs and not commit any result if `decrypt_stream` raises. Never direct this sink to a persistent plaintext file.

## Not production-ready

This is an isolated QA proof. It is not integrated with MeetingSplit's job runner, audio timeline, playback, Faster-Whisper, minutes, ZIP packaging, history, batch queue or exports. It does not provide recovery-key export, cross-device restore, atomic file publication, anti-rollback, key zeroization, or protection for the rest of the app's temporary/checkpoint files. Header metadata (project ID and relative path) is authenticated but visible. External cryptographic review remains required.

The current MeetingSplit application still stores user audio/transcripts and ZIP copies in plaintext. This prototype does not close the Store privacy gate; keep `release_allowed=false`.
