# Protected AI boundary — 1.0.3, 30 November 2026

Decision for the current completion path: do not make an unverified Ollama service a dependency of protected transcription. Existing optional legacy Ollama is retained unchanged. Protected storage must not accept AI settings or fall back to legacy minutes generation. No direct cloud AI, model changes, editorial experiments, or new user-facing options.

The existing encrypted queue only accepts transcription settings. This change validates those settings before accessing its vault; unsupported keys, including local_summary even when false, ollama_model, provider, retry_minutes_folder and storage_mode, are refused. Legacy minutes retry must refuse a protected location even when its name resembles a legacy project. Seven focused regression cases added; CI pending at this checkpoint. The tests check admission and routing, not Ollama process persistence or production encryption. Actual protected AI remains unavailable; do not interpret the exclusion as a privacy certification for Ollama.

Independent next critical work: production encrypted dispatcher, bounded recovery/restore and non-destructive migration using the existing prototypes; then synthetic residue checks, packaged Windows/NVIDIA acceptance and license/privacy/signature gates. Keep release_allowed=false and installed 1.0.2 intact. No version bump or package.
