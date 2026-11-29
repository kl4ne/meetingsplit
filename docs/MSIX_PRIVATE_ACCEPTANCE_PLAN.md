# Private full-application MSIX acceptance — proposed, not authorized

Baseline: 1.0.2 private source ab3f9169a245af1d70050d79583104a9d1807aee, build 46264198481. Synthetic schema, activation, upgrades, Qt and storage parity already passed. Do not repeat them. No changes to owner-installed version.

## Preconditions
1. Owner explicitly authorizes a disposable private MSIX trial, not publication or Store submission. No paid services or account changes.
2. Obtain existing private build receipts and exact extracted portable copy locally. No rebuild merely to recover evidence. Artifact 15312005778 is encrypted and exceeds connector size limit; do not upload credentials, decrypted package or meeting data.
3. Independently bind supplied receipts to the authorized private build. Run read-only `python -m qa.msix_private_payload_preflight <portable-copy> <native-inventory.json> <native-provenance.json>` from this branch. It compares exact file set, bytes and hashes, validates consistency and recorded counts 830/239/4/1; rejects unexpected entries and reparse points. Receipt authenticity, rights and security remain separate.
4. Resolve native review issues and privacy requirements before public release. No legal clearance inferred from byte match.

## Proposed execution after authorization and evidence
- Isolated disposable Windows machine, distinct test package identity, temporary local test certificate only. Preserve original source and payload bytes. No production certificate or updater activation. Do not deliver actual package publicly.
- Verify package contents against the private portable receipt before and after install; package metadata is separately tracked.
- Activate installed MeetingSplit with explicit synthetic output location and bounded `--self-check` and `--ui-qa`; compare required checks and five-screen render/teardown with previous exact private installer evidence. Confirm child processes and local output.
- Run short synthetic CPU split/transcription only with independently provisioned approved model; test cancel/recovery, editor export and local data integrity; no real recordings. Optional GPU/Ollama require separate compatible hardware/model acceptance, not inferred from probes.
- Test restart, upgrade from a deliberately prepared test state (do not modify owner data), uninstall and preserve selected external data. Distinguish unpackaged settings migration from packaged upgrade. Record failures and stop rather than weakening controls.
- Remove only test package/certificate/fixture and report results. Store identity, encryption/consent, full native license review, signed public distribution and release authorization still open.

## Current implementation
Read-only preflight 9938b14, tests 5464646 and focused workflow 8d94b85. This is a verification utility, not the full application trial. Owner receipts and explicit authorization remain missing. No actual packaging or deployment. release_allowed=false.
