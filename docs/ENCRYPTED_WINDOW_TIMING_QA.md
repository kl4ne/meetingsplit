# Encrypted inference window timing parity — QA only

Candidate: exact integer 16 kHz sample clock, existing silence-aware planner, QA core target 36 s and max 40 s with 10 s overlaps (60 s window cap). This is deliberately different from production 600/840 s core settings; do not claim speech accuracy parity. Physical fragments are not logical clips. Test exact coverage including fractional final samples, silence cuts, exact overlap, short reads, midpoint word ownership and comparison with the actual existing transcribe_clip on mocked identical segments. No repeated real-model inference, no production change. Real speech near cut, Spanish/bilingual accuracy, GPU/fallback, extended windows, playback and recovery remain open. Release gate false.

Next: review focused Windows evidence and outstanding PR #43 / real fragment-worker integration. Merge only after required CI, preserving branch dependencies.
