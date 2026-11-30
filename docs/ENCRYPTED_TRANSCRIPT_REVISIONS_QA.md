# Encrypted manual transcript revisions — QA only

The authenticated encrypted meeting generation now supports an optional revisions object while preserving compatibility with older two-object meetings. Each immutable revision binds to the base transcript digest, retains exact segment part ownership and timestamps, has a unique ID and parent revision ID, and is committed with generation compare-and-swap. Original transcription checkpoints remain unchanged. Revisions are authenticated inside the encrypted object store; listing/loading never creates plaintext files. Explicit TXT/SRT/JSON export can select a revision and still requires plaintext consent and a user-chosen destination.

Current limits: 20 revisions and 2 MiB per metadata object; no UI editor dispatch or multi-user collaboration; no concurrent editor beyond stale-generation rejection; no migration of existing plaintext jobs. Focused Windows tests pending. Existing mode remains disabled and release gate false.
