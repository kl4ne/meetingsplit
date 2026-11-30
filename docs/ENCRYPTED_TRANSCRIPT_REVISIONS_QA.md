# Continuidad — revisiones manuales de transcripción cifradas aprobadas en QA — 30 nov. 2026

PR #51 fusionado en main `f5e9c6544b0768e8608bbcea34778b8a0dcb9b77`; CI [46371861155](https://github.com/kl4ne/meetingsplit/actions/runs/46371861155) SUCCESS. Reproducción y exportación explícita [46371550769](https://github.com/kl4ne/meetingsplit/actions/runs/46371550769): 4 passed. Revisiones cifradas [46372496988](https://github.com/kl4ne/meetingsplit/actions/runs/46372496988): 6 passed in 11.85s. Historial inmutable ligado al hash del transcript base, parent IDs, timestamps/ownership inalterables, compare-and-swap, detección de IDs duplicados y exportación de revisión solo con consentimiento. Original checkpoints permanecen intactos; texto de revisiones nunca aparece en archivos del vault. Límite: 20 revisiones, 2 MiB metadata; no UI ni colaboración multiusuario. Siguiente: sidecar cifrado opcional y privacidad de cola/diccionario/Ollama; después integrar editor/historial y realizar aceptación frozen/NVIDIA, residuos, migración y release gates. Modo cifrado sigue desactivado para usuarios; 1.0.2 intacta; `release_allowed=false`.

---

# Continuidad — revisiones manuales de transcripción cifradas aprobadas en QA — 30 nov. 2026

PR #51 fusionado en main `f5e9c6544b0768e8608bbcea34778b8a0dcb9b77`; CI [46371861155](https://github.com/kl4ne/meetingsplit/actions/runs/46371861155) SUCCESS. Reproducción y exportación explícita [46371550769](https://github.com/kl4ne/meetingsplit/actions/runs/46371550769): 4 passed. Revisiones cifradas [46372496988](https://github.com/kl4ne/meetingsplit/actions/runs/46372496988): 6 passed in 11.85s. Historial inmutable ligado al hash del transcript base, parent IDs, timestamps/ownership inalterables, compare-and-swap, detección de IDs duplicados y exportación de revisión solo con consentimiento. Original checkpoints permanecen intactos; texto de revisiones nunca aparece en archivos del vault. Límite: 20 revisiones, 2 MiB metadata; no UI ni colaboración multiusuario. Siguiente: sidecar cifrado opcional y privacidad de cola/diccionario/Ollama; después integrar editor/historial y realizar aceptación frozen/NVIDIA, residuos, migración y release gates. Modo cifrado sigue desactivado para usuarios; 1.0.2 intacta; `release_allowed=false`.

---

# Encrypted manual transcript revisions — QA only

The authenticated encrypted meeting generation now supports an optional revisions object while preserving compatibility with older two-object meetings. Each immutable revision binds to the base transcript digest, retains exact segment part ownership and timestamps, has a unique ID and parent revision ID, and is committed with generation compare-and-swap. Original transcription checkpoints remain unchanged. Revisions are authenticated inside the encrypted object store; listing/loading never creates plaintext files. Explicit TXT/SRT/JSON export can select a revision and still requires plaintext consent and a user-chosen destination.

Current limits: 20 revisions and 2 MiB per metadata object; no UI editor dispatch or multi-user collaboration; no concurrent editor beyond stale-generation rejection; no migration of existing plaintext jobs. Focused Windows tests pending. Existing mode remains disabled and release gate false.
