# Frozen encrypted worker acceptance — QA only

This workflow builds the existing Windows one-directory executable on an ephemeral GitHub runner using the pinned Python/Qt/Faster-Whisper/FFmpeg toolchain. The new --qa-frozen-only build mode stops after PyInstaller, native-package audit, inventory/provenance and self-check; it deliberately creates neither a ZIP nor an installer. No binary artifact is uploaded. Runner cleanup removes dist, build and the downloaded Tiny model.

The harness launches the actual frozen MeetingSplit.exe --encrypted-inference-worker as the private IPC child while the test controller remains source Python. It uses pinned Tiny CPU inference and synthetic TTS only, commits window 1, closes the worker, resumes window 2, verifies checkpoint preservation and identical repeated recovery, and scans the project vault for ciphertext-only files. It also runs frozen self-check and the headless five-screen WebEngine paint/teardown probe.

This is not the owner's ASUS GPU/NVIDIA, physical audio output, Ollama, clean installer/upgrade/uninstall, SmartScreen/signing, backup/migration, forensic residue, or release acceptance. It does not alter the user's installed 1.0.2 and does not change release_allowed=false. A successful hosted runner cannot substitute for the final owner-device GPU test.
