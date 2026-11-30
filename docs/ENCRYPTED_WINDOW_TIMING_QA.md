# Continuidad — reloj de muestras y solapamiento QA aprobado — 30 nov. 2026

[46365367050](https://github.com/kl4ne/meetingsplit/actions/runs/46365367050), commit `a4cadc0c3ffb41043d9215c08f70c19a290fd9bd`: 17 passed in 0.12s. Cobertura exacta de muestras, ventanas de hasta 60 s, silencios, solapamiento y asignación por punto medio equivalente al motor existente con segmentos simulados. No es equivalencia de precisión real ni de ventanas productivas de 600/840 s. PR #44 pendiente de CI; integrar esta rama después de su fusión. Siguiente: adaptar la inferencia de ventanas autenticadas al contrato real de `transcribe_clip` (palabras, idiomas y parámetros existentes), con tests simulados y sin repetir inferencia anterior. Mantener `release_allowed=false` y 1.0.2 intacta.

---

# Encrypted inference window timing parity — QA only

Candidate: exact integer 16 kHz sample clock, existing silence-aware planner, QA core target 36 s and max 40 s with 10 s overlaps (60 s window cap). This is deliberately different from production 600/840 s core settings; do not claim speech accuracy parity. Physical fragments are not logical clips. Test exact coverage including fractional final samples, silence cuts, exact overlap, short reads, midpoint word ownership and comparison with the actual existing transcribe_clip on mocked identical segments. No repeated real-model inference, no production change. Real speech near cut, Spanish/bilingual accuracy, GPU/fallback, extended windows, playback and recovery remain open. Release gate false.

Next: review focused Windows evidence and outstanding PR #43 / real fragment-worker integration. Merge only after required CI, preserving branch dependencies.
