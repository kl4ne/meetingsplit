# Continuidad — aceptación del ejecutable congelado y worker cifrado — 30 nov. 2026

PR #56 fusionado en main `15d309e52e9284270848b22cc5213788d95e1d69`. CI PR [46383814336](https://github.com/kl4ne/meetingsplit/actions/runs/46383814336): 1026 passed, 17 skipped; browser 17 passed. Post-merge main CI [46384947051](https://github.com/kl4ne/meetingsplit/actions/runs/46384947051): 1026 passed, 17 skipped in 89.58s. QA nativo [46383396381](https://github.com/kl4ne/meetingsplit/actions/runs/46383396381): 6 passed, 6 skipped; no se infiere aceptación de los casos omitidos. UI de historial/editor permanece tras QSettings `experimental/encrypted_storage_qa`, sin toggle público ni dispatcher cifrado.

Rama `feature/encrypted-frozen-qa`, checkpoint `f58bef7`: añade modo `--qa-frozen-only` que ejecuta PyInstaller, auditoría, inventario/proveniencia y self-check sin ZIP, Setup ni artefactos; el harness permite que el controlador de QA use el EXE congelado como worker privado. [Workflow 46386214632](https://github.com/kl4ne/meetingsplit/actions/runs/46386214632) en ejecución: frozen self-check, WebEngine paint/teardown y transcripción Tiny CPU sintética con interrupción/reanudación a través del EXE congelado. Sin GPU NVIDIA real, audio físico, Ollama, instalación/upgrade, backup/migración ni residuos forenses. `release_allowed=false`; 1.0.2 instalada intacta.

---

# Continuidad — aceptación del ejecutable congelado y worker cifrado — 30 nov. 2026

PR #56 fusionado en main `15d309e52e9284270848b22cc5213788d95e1d69`. CI del PR [46383814336](https://github.com/kl4ne/meetingsplit/actions/runs/46383814336): 1026 passed, 17 skipped; browser 17 passed. QA nativo [46383396381](https://github.com/kl4ne/meetingsplit/actions/runs/46383396381): 6 passed, 6 skipped; no se infiere aceptación de los casos omitidos. UI de historial/editor permanece tras QSettings `experimental/encrypted_storage_qa`, sin toggle público ni dispatcher cifrado.

Siguiente: rama `feature/encrypted-frozen-qa`. Añade modo de build `--qa-frozen-only` que ejecuta PyInstaller, auditoría, inventario/proveniencia y self-check, sin ZIP, Setup ni artefactos. El harness acepta un ejecutable worker explícito para probar el proceso privado real desde el EXE congelado. Workflow pendiente: frozen self-check, WebEngine paint/teardown y transcripción Tiny CPU sintética con interrupción/reanudación a través del EXE congelado. No GPU NVIDIA real, audio físico, Ollama, instalación/upgrade, backup/migración ni residuos forenses. Main post-merge CI [46384947051](https://github.com/kl4ne/meetingsplit/actions/runs/46384947051) pendiente. `release_allowed=false`; 1.0.2 instalada intacta.

---

# Continuidad — cola cifrada integrada y editor/historial nativos en QA — 30 nov. 2026

PR #55 fusionado en main `bde4d1f10f5c158d109f8eb05118f5d9bd968785`; CI PR [46380378942](https://github.com/kl4ne/meetingsplit/actions/runs/46380378942): 1020 passed, 17 skipped in 86.08s; browser 17 passed in 24.53s; dependency audit SUCCESS. Post-merge main CI [46380901685](https://github.com/kl4ne/meetingsplit/actions/runs/46380901685): 1020 passed, 17 skipped in 91.08s. Cola cifrada ejecuta secuencialmente, con IDs de proyecto opacos, media idempotente, reanudación desde checkpoint sin repetir ventana completa y lock OS por perfil para impedir workers concurrentes. QA enfocado [46380372361](https://github.com/kl4ne/meetingsplit/actions/runs/46380372361): 20 passed.

Siguiente rama `feature/encrypted-native-ui-qa`: diálogos nativos para historial cifrado, editor de la última revisión, reproducción vía QIODevice autenticado, diccionario cifrado y exportación explícita TXT/SRT/JSON/WAV. Acceso al historial solo detrás de `experimental/encrypted_storage_qa` en QSettings; botón HTML oculto por defecto; no existe toggle público ni dispatch de procesamiento cifrado. QA enfocado [46383396381](https://github.com/kl4ne/meetingsplit/actions/runs/46383396381): 6 passed, 6 skipped in 4.05s. No se probó sonido físico ni frozen app/NVIDIA. Próximo: CI completo del PR; luego Ollama protegido, backup/restore y migración, residuos, frozen/NVIDIA y release gates. `release_allowed=false`; 1.0.2 intacta.

---

# Continuidad — ejecución secuencial y reanudable de cola cifrada — 30 nov. 2026

Rama `feature/encrypted-batch-orchestration`, base main `edf640eb6437b6bc428f3b58f5295b24b5cb34f0`. Ledger de perfil conectado al motor de reuniones cifradas: project IDs opacos preasignados por entrada; admisión multimedia idempotente; ejecución secuencial sin carga paralela de modelos; estados y códigos de error guardados en el perfil cifrado; reanudación de fallos/interrupciones usando medio autenticado y checkpoints previos, sin pedir de nuevo el audio original cuando ya quedó admitido. Pruebas Windows enfocadas [46379522858](https://github.com/kl4ne/meetingsplit/actions/runs/46379522858): 19 passed in 4.44s, incluyendo FFmpeg real con WAV sintético de 65 s, fallo simulado en ventana 2 y recuperación exclusiva de ventana 2; ventana 1 permanece idéntica. Verificación de queue-complete contra estado/checkpoints del meeting incluida. Sin ruta plaintext para queue, transcripción o media del proyecto; fuente original permanece intacta. Corregidos imports de `load_queue`/`JobCancelled`; run anterior 46377687356 falló solo por esos defectos de test/NameError, no se repite. Siguiente: PR y CI completo, luego revisar integración UI/frozen y límites de producción. Todavía no hay dispatcher/UI, migración, GPU/NVIDIA ni activación de modo cifrado. Ollama permanece bloqueado para modo protegido. `release_allowed=false`; 1.0.2 intacta.

---

# Continuidad — vault de perfil, diccionario y queue ledger cifrados — 30 nov. 2026

PR #54 fusionado en main `edf640eb6437b6bc428f3b58f5295b24b5cb34f0`. QA enfocado [46375909458](https://github.com/kl4ne/meetingsplit/actions/runs/46375909458): 16 passed in 1.11s. CI PR [46376060612](https://github.com/kl4ne/meetingsplit/actions/runs/46376060612): 1016 passed, 17 skipped in 80.73s; browser 17 passed in 26.03s; dependency audit SUCCESS. Vault perfil separado con ID opaco, CAS, fail-closed en múltiples perfiles. Diccionario cifrado, sin importación ni escritura del JSON legado. Queue ledger cifra rutas/nombres, hashes, identidad del archivo, settings, estados y project IDs; errores solo códigos seguros; lista IDs/contadores; source verification obligatoria. No se ejecutan todavía trabajos desde esa cola. Próximo: integrar el ledger con `EncryptedMeeting`/`encrypted_transcription` usando project IDs preasignados y reanudación idempotente; conservar cola cifrada y estado tras reinicio. Ollama continúa bloqueado en modo protegido hasta auditar logs/cache/prompt persistence. Post-merge main CI [46376510870](https://github.com/kl4ne/meetingsplit/actions/runs/46376510870) pendiente. Sin UI ni migración; `release_allowed=false`; 1.0.2 intacta.

---

# Continuidad — vault de perfil cifrado, diccionario privado y ledger de cola cifrado — 30 nov. 2026

Base main `3335917cf9b83b1b1e090ccb8992d61eef79cb7c` con sidecar cifrado #53 y CI post-merge [46375138107](https://github.com/kl4ne/meetingsplit/actions/runs/46375138107) SUCCESS. Nueva etapa en `feature/encrypted-profile-data-vault`: vault de perfil separado con ID opaco, sin pointer plaintext; múltiples perfiles o namespaces dañados fallan cerrados. Diccionario cifrado reutiliza validación y sugerencias exactas, requiere hash + generación CAS, no importa ni modifica DICCIONARIO_PERSONAL.json legado. Ledger de batch cifra source paths/nombres, hashes, tamaños, identidad de archivo, settings y estado; lista solo IDs y contadores, errores por código seguro, no texto crudo. Reanuda solo tras revalidar archivo original; cola no ejecuta trabajos aún. QA enfocado [46375909458](https://github.com/kl4ne/meetingsplit/actions/runs/46375909458): 16 passed. Sin UI, migración, batch worker ni integración Ollama. Ollama permanece deshabilitado en modo protegido hasta verificar que servicio/logs/cache no persistan prompts. Próximo: CI completo del PR, luego diseñar integración de cola con EncryptedMeeting; posteriormente aceptación frozen/NVIDIA, editor/historial UI, residuos y gates de release. `release_allowed=false`; 1.0.2 intacta.

---

# Continuidad — sidecar de diarización almacenado dentro del vault cifrado — 30 nov. 2026

PR #53 fusionado en main `3335917cf9b83b1b1e090ccb8992d61eef79cb7c`. QA enfocado [46374605234](https://github.com/kl4ne/meetingsplit/actions/runs/46374605234): 13 passed in 1.76s. CI PR [46374688520](https://github.com/kl4ne/meetingsplit/actions/runs/46374688520): 1004 passed, 17 skipped in 83.05s; browser 17 passed in 26.75s; dependency audit SUCCESS. Sidecar opcional e inmutable dentro del objeto autenticado de la reunión, ligado al hash del transcript original y duración, CAS/parent IDs, idempotencia; convive con revisiones manuales y no escribe transcript, etiquetas de speaker ni sidecar en archivos plaintext. 10 sidecars, límite agregado 2 MiB. Solo persistencia/alineación; no pyannote inference, DER, UI ni activación. Post-merge main CI [46375138107](https://github.com/kl4ne/meetingsplit/actions/runs/46375138107) en curso. Próximo: vault cifrado de perfil para diccionario personal y ledger de colas; paths/errores de cola cifrados; Ollama permanece bloqueado en modo cifrado hasta garantizar que proceso/logs/cache no persistan prompts. 1.0.2 intacta; `release_allowed=false`.

---

# Continuidad — revisiones manuales de transcripción cifradas aprobadas en QA — 30 nov. 2026

PR #51 fusionado en main `f5e9c6544b0768e8608bbcea34778b8a0dcb9b77`; CI [46371861155](https://github.com/kl4ne/meetingsplit/actions/runs/46371861155) SUCCESS. Reproducción y exportación explícita [46371550769](https://github.com/kl4ne/meetingsplit/actions/runs/46371550769): 4 passed. Revisiones cifradas [46372496988](https://github.com/kl4ne/meetingsplit/actions/runs/46372496988): 6 passed in 11.85s. Historial inmutable ligado al hash del transcript base, parent IDs, timestamps/ownership inalterables, compare-and-swap, detección de IDs duplicados y exportación de revisión solo con consentimiento. Original checkpoints permanecen intactos; texto de revisiones nunca aparece en archivos del vault. Límite: 20 revisiones, 2 MiB metadata; no UI ni colaboración multiusuario. Siguiente: sidecar cifrado opcional y privacidad de cola/diccionario/Ollama; después integrar editor/historial y realizar aceptación frozen/NVIDIA, residuos, migración y release gates. Modo cifrado sigue desactivado para usuarios; 1.0.2 intacta; `release_allowed=false`.

---

# Continuidad — revisiones manuales de transcripción cifradas aprobadas en QA — 30 nov. 2026

PR #51 fusionado en main `f5e9c6544b0768e8608bbcea34778b8a0dcb9b77`; CI [46371861155](https://github.com/kl4ne/meetingsplit/actions/runs/46371861155) SUCCESS. Reproducción y exportación explícita [46371550769](https://github.com/kl4ne/meetingsplit/actions/runs/46371550769): 4 passed. Revisiones cifradas [46372496988](https://github.com/kl4ne/meetingsplit/actions/runs/46372496988): 6 passed in 11.85s. Historial inmutable ligado al hash del transcript base, parent IDs, timestamps/ownership inalterables, compare-and-swap, detección de IDs duplicados y exportación de revisión solo con consentimiento. Original checkpoints permanecen intactos; texto de revisiones nunca aparece en archivos del vault. Límite: 20 revisiones, 2 MiB metadata; no UI ni colaboración multiusuario. Siguiente: sidecar cifrado opcional y privacidad de cola/diccionario/Ollama; después integrar editor/historial y realizar aceptación frozen/NVIDIA, residuos, migración y release gates. Modo cifrado sigue desactivado para usuarios; 1.0.2 intacta; `release_allowed=false`.

---

# Continuidad — reproducción cifrada y exportación explícita aprobadas en QA — 30 nov. 2026

PR #50 fusionado en main `b7148f6929646b635ebd33f1dcda11dd53b7ad30`; CI PR [46370645001](https://github.com/kl4ne/meetingsplit/actions/runs/46370645001) SUCCESS. Transcripción interna [46370302118](https://github.com/kl4ne/meetingsplit/actions/runs/46370302118): 3 passed; Tiny CPU real por IPC privado, 65 s TTS sintético, dos ventanas, checkpoint 1 preservado, tras reinicio solo ventana 2 inferida, recuperación idéntica; modelo SHA fijado, fuente intacta, workspace ciphertext-only. Reproducción/exportación [46371550769](https://github.com/kl4ne/meetingsplit/actions/runs/46371550769): 4 passed in 7.58s. Seek/lectura aleatoria de WAV virtual y QIODevice; export WAV y TXT solo con confirmación explícita, sin sobrescribir. No se probó salida física de QMediaPlayer ni reproducción hardware; PCM convertido 16 kHz mono, no codec original. Export staging plaintext en carpeta destino tras consentimiento y puede dejar .partial si el proceso muere. Siguiente: revisiones manuales cifradas, sidecar/diarización y consumidores de cola/Ollama; luego UI/frozen/NVIDIA, residuos y gates de release. Modo cifrado no disponible a usuarios; 1.0.2 intacta; `release_allowed=false`.

---

# Continuidad — reproducción cifrada y exportación explícita aprobadas en QA — 30 nov. 2026

PR #50 fusionado en main `b7148f6929646b635ebd33f1dcda11dd53b7ad30`; CI PR [46370645001](https://github.com/kl4ne/meetingsplit/actions/runs/46370645001) SUCCESS. Transcripción interna [46370302118](https://github.com/kl4ne/meetingsplit/actions/runs/46370302118): 3 passed; Tiny CPU real por IPC privado, 65 s TTS sintético, dos ventanas, checkpoint 1 preservado, tras reinicio solo ventana 2 inferida, recuperación idéntica; modelo SHA fijado, fuente intacta, workspace ciphertext-only. Reproducción/exportación [46371550769](https://github.com/kl4ne/meetingsplit/actions/runs/46371550769): 4 passed in 7.58s. Seek/lectura aleatoria de WAV virtual y QIODevice; export WAV y TXT solo con confirmación explícita, sin sobrescribir. No se probó salida física de QMediaPlayer ni reproducción hardware; PCM convertido 16 kHz mono, no codec original. Export staging plaintext en carpeta destino tras consentimiento y puede dejar .partial si el proceso muere. Siguiente: revisiones manuales cifradas, sidecar/diarización y consumidores de cola/Ollama; luego UI/frozen/NVIDIA, residuos y gates de release. Modo cifrado no disponible a usuarios; 1.0.2 intacta; `release_allowed=false`.

---

# Continuidad — transcripción real integrada al motor cifrado — 30 nov. 2026

PR #49 fusionado en `52bf67f81354461a6df05059120d5412ca8aa22e`; CI post-merge 46370072732 SUCCESS. Etapas internas de metadata/media: metadata 8/8 y FFmpeg media 4/4. Nueva integración [46370302118](https://github.com/kl4ne/meetingsplit/actions/runs/46370302118), commit `ce06ea03c2e4a8414363ef16f8aadea1ffa59670`: Windows tests 3 passed; Tiny CPU real via engine private stdio IPC, 65 s synthetic TTS, 2 windows 40 s core / 10 s overlap; first checkpoint committed, worker closed, reopen and only window 2 inferred, final recovery identical without rerun. Transcript recognized; model SHA `dcb76c6586fc06cbdac6dd21f14cfd129cc4cdd9dce19bf4ffa62e59cbe6e6d1`; source unchanged; project workspace ciphertext-only. JSON artifact [15354441405](https://api.github.com/repos/kl4ne/meetingsplit/actions/artifacts/15354441405), digest `sha256:017258f00ca59e3e16d0ac82784de5aa20e84f66ec48e105598da964d887da63`. This is controlled synthetic CPU QA, not frozen app, NVIDIA, production planner, long-meeting scale, or release acceptance. Next: integrate encrypted playback and explicit export boundaries; then transcript revisions, sidecar, batch/Ollama and full UI/residue acceptance. Encrypted mode remains unavailable; 1.0.2 untouched; `release_allowed=false`.

---

# Continuidad — integración interna etapas 3 y 4A aprobadas — 30 nov. 2026

PR #48 fusionado en `cd489a6f642a91f3ff16f3ad6c4d6bc4034cdaa3`, CI 46368150089 SUCCESS. Metadatos, CAS y catálogo [46368404850](https://github.com/kl4ne/meetingsplit/actions/runs/46368404850): 8 passed. Audio interno [46368720781](https://github.com/kl4ne/meetingsplit/actions/runs/46368720781), `3d2d742165ad39b08b3ac83d93a48c16c0a48c45`: 4 passed in 0.70s con FFmpeg real y fuente sintética. Consolidar ambas etapas en un PR. Próximo: 4B, conectar IPC interno y transcripción al ledger autenticado, con validación de identidad y reanudación; verificar también fuente cifrada retenida al abrir el medio, antes de considerar recuperación completa. No activación de usuario, producción a escala, GPU ni frozen build probados. 1.0.2 intacta; release_allowed=false.

---

# Continuidad — integración interna de almacenamiento cifrado, etapas 1 y 2 — 30 nov. 2026

PR #47 fusionado en `b1a788f52a7ff77e844a0eb0411e140ffcdac932` tras CI 46367517980 SUCCESS. Admisión fail-closed [46367767626](https://github.com/kl4ne/meetingsplit/actions/runs/46367767626): 14 passed. Motor interno [46367980093](https://github.com/kl4ne/meetingsplit/actions/runs/46367980093), commit `2132a3ba8c4856ba17b1b4d1a0aa5081a4e8f0be`: 4 passed in 0.21s. Formato compatible con QA; objetos autenticados y commits acotados, sin fallback ni rutas plaintext. Consolidar etapas 1 y 2 en un PR; cifrado no disponible a usuarios. Próximo: metadatos y checkpoints transaccionales internos, historial protegido, reconciliación de implementaciones duplicadas, después media/IPC y consumidores. Sin migración real ni activación; 1.0.2 intacta, release_allowed=false.

---

# Continuidad — recuperación portable y migración no destructiva aprobadas en QA — 30 nov. 2026

PR #46 fusionado en `a5363527afd7b962be01495761cf1168c8b2b4b6` tras CI 46366738289 SUCCESS. Recuperación portable [46366643822](https://github.com/kl4ne/meetingsplit/actions/runs/46366643822): 14 passed. Prueba cruzada inicial 46366938494 falló por SID idéntico; corregida con cuenta local desechable en [46367157378](https://github.com/kl4ne/meetingsplit/actions/runs/46367157378), SUCCESS, SID distinto, DPAPI origen rechazado, restauración de tres objetos y DPAPI destino verificados. Migración/restauración atómica [46367366840](https://github.com/kl4ne/meetingsplit/actions/runs/46367366840), commit `74f72c6cc5ebb16805edbe9afc6dc9fcdfe1f7fe`: 13 passed in 0.99s, fuente conservada, interrupciones y rechazo de corrupción. Consolidar las tres ramas en un PR. Son prototipos acotados con datos sintéticos, sin migración productiva, sin prueba de apagón físico ni dispositivo del propietario. Siguiente: CI del PR, diseñar integración de almacenamiento productivo y eliminar rutas plaintext por fases; no habilitar hasta completar las puertas de seguridad. 1.0.2 intacta, release_allowed=false.

---

# Continuidad — reanudación real cifrada aprobada — 30 nov. 2026

PR #45 fusionado `7a116fc5667c0a4aa5491d9e3b219de651944d61` tras CI 46366205214 SUCCESS. Run [46366405313](https://github.com/kl4ne/meetingsplit/actions/runs/46366405313), `4535028277d99a9f79fe643fa2a6782ca5eb4b84`: 65 s sintéticos, 1040000 muestras, dos ventanas solapadas, Tiny CPU real mediante IPC P. Primera inferencia [1], segunda sesión [2]; prefijo preservado, recuperación final idéntica sin reinferencia; texto completo de tres repeticiones; 12.615 s totales. Workspace ciphertext excepto lock. Artefacto JSON 15352203470; log y metadatos verificados, ZIP no abierto independientemente. Interrupción controlada, no apagón real ni precisión general/GPU/producción. En paralelo recuperación portable mediante clave aleatoria de 256 bits, rama `feature/portable-recovery-envelope-qa`, `7c1b164bf390b66c1d3c143b35b7201f6afa417f`, run 46366643822 pendiente. Próximo: CI del PR real resume, verificar recuperación portable y prueba en otra cuenta Windows. `release_allowed=false`; instalación 1.0.2 intacta.

---

# Continuidad — reanudación cifrada y contrato de ventanas aprobados — 30 nov. 2026

PR #44 fusionado en main `1ff35b0e67c711cd04f88296bea74fc99726f654` tras CI 46365463194 SUCCESS. Ventanas [46365367050](https://github.com/kl4ne/meetingsplit/actions/runs/46365367050): 17 passed; contrato [46365710381](https://github.com/kl4ne/meetingsplit/actions/runs/46365710381): 19 passed; checkpoints [46365955040](https://github.com/kl4ne/meetingsplit/actions/runs/46365955040), `e8f658fed6e6237dbb95e841dc5bfc143141cf3f`: 13 passed in 0.99s. Pruebas simuladas: ventanas/solapamiento, opciones del motor, recibos PCM, reanudación del prefijo válido, rechazo de cambios/resultados inválidos, cancelación e interrupción antes/después del pointer. Consolidar tres ramas en un PR. Siguiente: prueba real de varias ventanas solapadas, interrupción/reinicio y comparación de resultados recuperados. No producción, no GPU real ni precisión general demostrada. `release_allowed=false`; 1.0.2 instalada intacta.

---

# Continuidad — inferencia real desde fragmentos cifrados por IPC — 30 nov. 2026

PR #43 fusionado en main como `fffc8a983d511ffea39684e884450ae278c38cde` tras CI 46364910131 SUCCESS. Integración QA [46365170112](https://github.com/kl4ne/meetingsplit/actions/runs/46365170112), job 141669087282, commit `824b8a1a57545b5e4911937f355b9239d66f9496`: 10 passed in 0.57s; modelo real Tiny CPU, cuatro fragmentos, 112698 muestras, 7.0436 s, tres segmentos fieles, verificación SHA-256, IPC privado, sin archivos de audio plaintext en workspace de prueba. Artefacto JSON 15352565581 (log y metadatos verificados; ZIP no abierto independientemente). Duración total 10.663 s. No demuestra producción, GPU, calidad general, protección RAM ni recuperación portable. Próximo: PR y CI de integración, luego ventana/solapamiento QA (rama `feature/encrypted-window-timing-qa`, commit `a4cadc0c3ffb41043d9215c08f70c19a290fd9bd`, run 46365367050 en ejecución). Mantener `release_allowed=false` y 1.0.2 instalada.

---

# Continuidad — fragmentos multimedia cifrados aprobados en QA — 30 nov. 2026

PR #42 IPC fusionado como `d7d7bf73db78f1c201dde1708b0e1b958cf667a7` después de Windows CI 46364522059 SUCCESS. Multimedia: [46364765345](https://github.com/kl4ne/meetingsplit/actions/runs/46364765345), job 141667777518, commit `eda1ce40180a9b0f7c1408abcf4418049fa46a49`: 8 passed in 1.35s. FFmpeg real decodificó FLAC sintético 140 s en 60+60+20 s, cobertura y PCM exactos, manifiesto/fragmentos autenticados y rechazo de fuente dañada, truncada, identidad, límite, cancelación previa e inválida. Sin integración de producción, formatos generales, solapamiento, GPU, cierre abrupto ni protección de RAM demostrados por esta prueba. Próximo: PR y CI de multimedia; luego integración QA de fragmentos autenticados al worker y equivalencia de tiempos/solapamiento. Mantener `release_allowed=false` y 1.0.2 instalada intacta.

---

# Continuidad — IPC privado aprobado en QA — 30 nov. 2026

PR #41 fusionado en `main` como `95b46f8b3908898a7d64269d2ade4c33f42322cc` tras Windows CI 46364135678 SUCCESS. Publicación atómica: 16 pruebas aprobadas. IPC privado: [46364376045](https://github.com/kl4ne/meetingsplit/actions/runs/46364376045), commit `d015e4f271071ab0bded8c79e1f097eef4580d68`, 18 passed in 1.45s. Transporte sintético por pipes heredados, frames acotados, persistencia, muerte del hijo, timeout, cancelación, rechazo de errores y sin archivos IPC en temp de prueba. No demuestra protección contra inspección de memoria, apagón físico, ejecución congelada o inferencia productiva. Próximo: PR/CI del IPC y después fragmentación multimedia acotada y paridad de worker. `release_allowed=false`; 1.0.2 intacta.

---

# Continuidad — publicación atómica cifrada aprobada en QA — 30 nov. 2026

Windows [46364027523](https://github.com/kl4ne/meetingsplit/actions/runs/46364027523), job 141665418871, commit `f707bd3b1fa69893f1000a800fcbcba331193b2e`: 16 passed in 1.26s. Roundtrip y sentinel sintético, inyección de errores antes/después del reemplazo, os._exit y reinicio, corrupción/ausencia de pointer y objetos, identidad incorrecta, inicialización exclusiva, lock cooperativo, hardlink y límites validados. Sin afirmación de resistencia a apagón físico, disco lleno real, ataques concurrentes o rollback, ni recuperación portable. Prototipo acotado, QA-only. Próximo: PR y CI requerido; después IPC privado con frames acotados, cancelación y muerte del worker, sin request/response plaintext. Mantener 1.0.2 instalada y `release_allowed=false`.

---

# Continuidad — inventario de almacenamiento y publicación atómica — 30 nov. 2026

PR #40 fusionado en `main` como `ad9fdd1a184c79ca4cd6e734117e6efdee1d02cd`; Windows CI PR [46363454295](https://github.com/kl4ne/meetingsplit/actions/runs/46363454295) SUCCESS. Inferencia real sintética ya aprobada en 46363164378; no repetirla. Inventario de rutas/checkpoints/IPC/playback/exportación en [docs/ENCRYPTED_STORAGE_PATH_INVENTORY_1_0_3.md](https://github.com/kl4ne/meetingsplit/blob/main/docs/ENCRYPTED_STORAGE_PATH_INVENTORY_1_0_3.md), auditoría estática (no exhaustive runtime trace). Siguiente: QA-only publicación atómica de ciphertext y recuperación mediante generaciones autenticadas, con pruebas de fallos y reinicio. Después IPC y adaptadores de media. Sin migración real ni integración productiva. Mantener 1.0.2 instalada y `release_allowed=false`.

---

# Continuidad — inferencia real cifrada aprobada — 30 nov. 2026

Run [46363164378](https://github.com/kl4ne/meetingsplit/actions/runs/46363164378) SUCCESS, commit `b7a05597385369c1a55685cca7ea4eafc06981a8`. Log JSON verificado: TTS sintético Microsoft David 7.044 s, 112698 muestras mono float32 16 kHz, pipe 0.064 s, Faster-Whisper 1.2.1 tiny CPU int8, inferencia 0.549 s, 3 segmentos, texto correcto (ten→10). SHA-256 del modelo coincide con el fijado. Artefacto JSON 15351027832, digest SHA-256 exterior fb8a37582ab04bcccc100d115f0fce0d0ca816eb398302206299ab6a93d558d1, disponible; evidencia del log y metadatos, ZIP no abierto independientemente. No audio del propietario ni archivo WAV plaintext creado por el harness; no prueba de pagefile/crash, GPU, reuniones largas o integración productiva.

El fallo anterior fue `ModuleNotFoundError: No module named 'qa'`, no HTTP 429; FFmpeg pasó. Corrección mediante `python -m` y preflight. Siguiente: PR de la corrección, CI requerido y fusionar solo si pasa, sin marcador de inferencia para no repetirla. Después inventario de rutas/checkpoints y diseño de recuperación/workspace seguro. `release_allowed=false`; versión instalada 1.0.2 intacta; 1.0.3 solo QA privada.

---

# Continuidad — corrección de diagnóstico y entrada QA — 30 nov. 2026

El log de [46362103011](https://github.com/kl4ne/meetingsplit/actions/runs/46362103011), job 141659357657, confirma FFmpeg LGPL listo con SHA-256 dbed3e64d68de76472bf2cd0b0f3250384fb96bac14b635a708e998f6e1d6996. El fallo real es `ModuleNotFoundError: No module named 'qa'` al ejecutar el script por ruta; el diagnóstico HTTP 429 anterior es incorrecto. No hubo TTS, descarga de modelo, inferencia ni JSON. No modificar el descargador ni repetir las pruebas aprobadas del PR #38/#39.

Corrección en `fix/encrypted-inference-module-entry`: invocar `python -m qa.run_encrypted_faster_whisper_inference` desde la raíz y comprobar `--help` antes de preparar FFmpeg. Una sola ejecución focalizada en esta rama. Validar el resultado y el modelo fijado; no fusionar ni activar otro ensayo hasta revisar la evidencia. Sigue siendo QA-only, sin datos reales; `release_allowed=false`; 1.0.2 instalada intacta.

---

# Continuidad — prueba real Faster-Whisper pendiente — 30 nov. 2026

PR #38 está integrado en `main` como `2dde27a6183fae3b594b1b45aae26ffbb223e6d5`; su CI post-merge [#46360152967](https://github.com/kl4ne/meetingsplit/actions/runs/46360152967) terminó SUCCESS (**832 passed / 17 skipped**). El supervisor cifrado continúa siendo QA-only.

PR [#39](https://github.com/kl4ne/meetingsplit/pull/39), rama `feature/faster-whisper-inference-qa`, está abierto en borrador. Añade una prueba real y acotada: Windows System.Speech genera TTS en memoria → contenedor autenticado → FFmpeg por pipes → PCM/float32 NumPy → Faster-Whisper 1.2.1 tiny CPU/int8. El modelo está fijado por revisión y SHA-256; solo se publica un informe JSON, nunca el audio.

CI completo del PR [#46361334550](https://github.com/kl4ne/meetingsplit/actions/runs/46361334550) está en curso. Tras fusionar PR #39, el workflow de inferencia se activa únicamente si el CI Windows de `main` termina SUCCESS y el mensaje del commit de fusión incluye `[encrypted-inference-qa]`.

**Estado de entrega:** 1.0.3 sigue candidato privado de QA; la instalación 1.0.2 permanece intacta. `qa/release_gate.json` sigue `release_allowed=false`. No integrar almacenamiento cifrado en producción, migrar datos, instalar ni distribuir.

**Siguiente:** esperar CI/revisión de PR #39; fusionar solo con checks verdes y el marcador indicado; revisar el artefacto de inferencia real. Después continuar con inventario de rutas/checkpoints, workspace transitorio seguro, recuperación y publicación atómica.

---

# Continuidad — MeetingSplit 1.0.3: supervisor QA fusionado — 30 nov. 2026

PR #38 se fusionó en `main` como `2dde27a6183fae3b594b1b45aae26ffbb223e6d5`. CI completo del PR [#46359483740](https://github.com/kl4ne/meetingsplit/actions/runs/46359483740): **832 passed / 17 skipped**, regresión UI **17 passed**, auditoría de dependencias **0 vulnerabilidades conocidas**. La prueba focalizada del supervisor [#46353063954](https://github.com/kl4ne/meetingsplit/actions/runs/46353063954): **5/5 passed**. CI post-merge de `main` [#46360152967](https://github.com/kl4ne/meetingsplit/actions/runs/46360152967) terminó SUCCESS: **832 passed / 17 skipped**.

El supervisor en `qa/verified_audio_pipe.py` es QA-only y bounded-memory (64 MiB entrada/salida); valida el footer antes de devolver PCM, drena stdout/stderr, limita timeout y observa cancelación. La prueba usa WAV sintético y FFmpeg/ffprobe LGPL fijados; el adapter produce float32 `(16000,)`, pero todavía **no** ejecuta inferencia real Faster-Whisper.

**Estado de entrega:** MeetingSplit 1.0.3 sigue siendo candidato privado de QA; la instalación 1.0.2 permanece intacta. `qa/release_gate.json` sigue `release_allowed=false`. No hay integración de cifrado en el job runner, migración, workspace transitorio seguro, recuperación ni publicación atómica. No instalar ni distribuir 1.0.3.

**Siguiente:** confirmar el CI post-merge #46360152967. Después ejecutar una sola inferencia real y acotada de Faster-Whisper con fixture sintético y modelo QA fijado, sin grabaciones del propietario. Luego inventariar todas las rutas/checkpoints del pipeline y diseñar workspace transitorio seguro, recuperación y publicación atómica antes de cualquier integración.

---

# Continuidad — supervisor de pipe de audio cifrado — 30 nov. 2026

PR #37 está integrado en main (`78b72c8`); su CI post-merge [#46352949352](https://github.com/kl4ne/meetingsplit/actions/runs/46352949352) terminó SUCCESS. Esa integración valida la conversión PCM 16 kHz mono → NumPy float32 y la interfaz Faster-Whisper 1.2.1, pero no ejecuta inferencia real.

El supervisor QA está en `feature/encrypted-pipe-failure-safety`, commit `ffa5a64213f605a6069a330de969220622be0728`. Su ejecución Windows [#46353063954](https://github.com/kl4ne/meetingsplit/actions/runs/46353063954) terminó SUCCESS: **5 passed en 1.08 s**, Python 3.14.10 y FFmpeg/ffprobe LGPL fijados por SHA-256. Cubre drenaje concurrente stdout/stderr, footer alterado sin devolver PCM parcial, límites de salida, exit code no cero, timeout/cancelación y decodificación WAV sintética real por pipes.

PR [#38](https://github.com/kl4ne/meetingsplit/pull/38) abierto en borrador hacia `main`; pendiente CI completo de PR y auditoría de dependencias. El código es QA-only: 64 MiB máximos para entrada/salida en memoria; no se probó inferencia real del modelo, audio del propietario, memoria/pagefile zeroization ni procesos descendientes arbitrarios.

**Estado de entrega:** MeetingSplit 1.0.3 sigue siendo candidato privado de QA; 1.0.2 instalada por el propietario permanece intacta. `qa/release_gate.json` sigue `release_allowed=false`. No integrar cifrado de producción, migrar datos, instalar ni distribuir este candidato.

**Siguiente:** completar CI/revisión del PR #38 y fusionar solo si todos los checks requeridos pasan. Después ejecutar una sola prueba acotada de inferencia Faster-Whisper con fixture sintético y modelo QA fijado; no usar grabaciones del propietario. Luego inventariar rutas de archivos/checkpoints y resolver workspace transitorio seguro, recuperación, publicación atómica y migración antes de cualquier integración.

---

# ESTADO VIGENTE — 30 nov. 2026 — MeetingSplit 1.0.3 private QA

**Instalación del propietario:** 1.0.2 intacta. 1.0.3 solo candidato de QA privado; no instalar ni distribuir. MSIX real pasó MakeAppx, firma temporal QA, registro/activación, self-check, UI QA cinco pantallas y desinstalación. MSIX y recibos cifrados recuperados y cotejados; firma self-signed no es publisher signature.

**PRs fusionados:** #32 WebGL off (sandbox/GPU intactos); #33 CNG AES-256-GCM + DPAPI; #34 contenedor chunked memory-only v1; #35 detección read-only BitLocker; #36 contenedor streaming v2 y prueba real FFmpeg/ffprobe stdin/stdout sin plaintext temp file.

**CI principal:** [46350452592](https://github.com/kl4ne/meetingsplit/actions/runs/46350452592) SUCCESS, 810 passed / 17 skipped. PR #36 full CI [46351090668](https://github.com/kl4ne/meetingsplit/actions/runs/46351090668) SUCCESS; focused stream/FFmpeg [46351072480](https://github.com/kl4ne/meetingsplit/actions/runs/46351072480): 16 passed.

**Seguridad almacenamiento:** CNG/DPAPI primitives validadas; container memory-only y streaming a pipes validados. WMI BitLocker probe confirmó runner C: sin cifrar; requiere privilegios administrativos y unknown no equivale a protected. No existe integración de cifrado en MeetingSplit, migración, recovery key export, atomic publication ni workspace temporal seguro. El stream puede entregar chunks válidos antes de autenticar footer; si hay error, caller debe matar proceso y descartar resultados.

**Bloqueos distribución:** Qt WebEngine 6.12.0.140 source/Chromium/PDFium exactos y notices; revisión de FFmpeg/nativos/cuDNN/VC++; privacidad; publisher signature; datos personales actuales siguen plaintext. `qa/release_gate.json` conserva `release_allowed=false`.

**Siguiente:** probar salida PCM del pipe como NumPy float32 16 kHz para Faster-Whisper 1.2.1; después prototipar cancelación/fallo seguro en pipeline real y enumerar todos los archivos/checkpoints. No integrar ni migrar hasta resolver recovery y workspace temporal. Ver HANDOFF.md, NEXT_ACTION.md y docs/ENCRYPTED_STORAGE_DESIGN_1_0_3.md.

---


---

# ESTADO VIGENTE — 30 nov. 2026 — MeetingSplit 1.0.3 private QA

**Instalación del propietario:** 1.0.2 intacta. 1.0.3 es solo candidato de QA privado; no instalar ni distribuir. El MSIX real pasó MakeAppx, firma temporal de QA, registro/activación, self-check, UI QA de cinco pantallas y desinstalación. Los artefactos MSIX y recibos cifrados fueron recuperados y cotejados; hash del MSIX descifrado coincide con el recibo. La firma self-signed temporal no es publisher signature.

**PRs fusionados:**
- #32 WebGL innecesario desactivado; sandbox y GPU de transcripción conservados. Full CI passed.
- #33 CNG AES-256-GCM + DPAPI CurrentUser, 4 pruebas focalizadas.
- #34 contenedor chunked autenticado v1, memory-only, 20 pruebas focalizadas.
- #35 detección read-only BitLocker, 11 pruebas; C: del runner estaba sin cifrar/protección apagada. WMI exige privilegios administrativos.

**CI:** main tras #34 [46350072267](https://github.com/kl4ne/meetingsplit/actions/runs/46350072267) SUCCESS, 810 passed / 17 skipped. Main tras #35 [46350452592](https://github.com/kl4ne/meetingsplit/actions/runs/46350452592) SUCCESS; su job principal finalizó sin errores.

**En curso:** rama `feature/streaming-encrypted-audio-pipeline`, run [46350730840](https://github.com/kl4ne/meetingsplit/actions/runs/46350730840), prototipo de contenedor de longitud desconocida que descifra chunks autenticados directamente a FFmpeg stdin y captura salida por pipe. Debe aprobar pruebas y luego evaluarse con Faster-Whisper; aún no integrado.

**Bloqueos de distribución:** Qt WebEngine 6.12.0.140 source/Chromium/PDFium exactos y notices siguen sin resolverse; revisión de FFmpeg/nativos/cuDNN/VC++ runtime sigue abierta; política de privacidad no publicada; datos personales en la app actual siguen plaintext. Los prototipos de cifrado no son implementación de producción, no migran datos ni resuelven workspace temporal/recovery. `qa/release_gate.json` conserva `release_allowed=false`.

**Siguiente:** terminar streaming FFmpeg QA; probar entrada a Faster-Whisper desde memoria/arrays; inventariar salidas y checkpoints del pipeline antes de cualquier integración. Después diseñar workspace transitorio seguro, recovery key y migración verificable. No generar otro instalador hasta cerrar esos gates. Ver HANDOFF.md, NEXT_ACTION.md y docs/ENCRYPTED_STORAGE_DESIGN_1_0_3.md.

---

# ESTADO VIGENTE — 30 nov. 2026

# Fase 5 — MSIX 1.0.3 privado validado y entregado cifrado

[Run 46346779810](https://github.com/kl4ne/meetingsplit/actions/runs/46346779810) SUCCESS. Build/native receipts SUCCESS; MakeAppx, firma temporal, SignTool verify (0 warnings/errors), registro Appx 1.0.3.0, activación real, self-check requerido, UI QA 5 pantallas y uninstall SUCCESS. El runner retiró paquete/certificado temporal y cifró ambos artefactos antes de subirlos.

Artefactos Actions (retención hasta 14 dic. 2026):
- MSIX sellado: artifact 15345291138, ZIP SHA-256 ed8944654c198b88a5b6e54c0bea4da2ba028ba2e4a1440b0d2b1e2516da419d.
- Recibos sellados: artifact 15344688083, ZIP SHA-256 91b84bdfc39ab3de977cc6e4df6e750891f2bf7def882a15985a09d2deefe808.

Ambos artefactos se descargaron, se verificaron sus hashes externos, se descifraron autenticadamente con la clave de recuperación y se cotejaron. MSIX descifrado: 501,984,679 bytes, SHA-256 4e320c5f547d9271b335a93fe087bcde8600eb2c2caf5b0ae29d4aa93f733f2e; CRC limpio, 845 entradas, AppxManifest 1.0.3.0 y firma incluida. El hash/bytes coinciden exactamente con msix-103-receipt.json. Recibo reporta self-check version 1.0.3, packaged=true, offline=true, cero checks requeridos fallidos; UI report ok=true, teardown_complete=true, dom_ok=true, 5 pantallas. La prueba de UI en ese recibo es English; no equivale a aceptación bilingüe EN/ES.

Importante: firma es efímera self-signed de QA en runner desechable, NO publisher signature ni firma válida para distribución. Este MSIX es evidencia de aceptación privada, no instalador que el propietario deba instalar. No publicar ni entregar como release. Seguridad/licencias/Store continúan NO-GO; Qt WebEngine exact source/notice sigue sin resolver, y almacenamiento personal no está cifrado. release_allowed=false; instalación 1.0.2 del propietario intacta.


---

# ESTADO VIGENTE — 30 nov. 2026

# Fase 5 — actualización de seguridad y pruebas (30 nov. 2026)

- MSIX retry [46346779810](https://github.com/kl4ne/meetingsplit/actions/runs/46346779810): build y recibos SUCCESS; prueba real de empaquetado/registro/activación en Windows en curso; aún sin sellado ni artefactos.
- PR #32 [46347399958](https://github.com/kl4ne/meetingsplit/actions/runs/46347399958): WebGL desactivado de forma defensiva, CI completo en curso. QA focalizada 3/3 pasó en 46346122551. No fusionar hasta verde.
- PR #33 [46347256775](https://github.com/kl4ne/meetingsplit/actions/runs/46347256775): prototipo aislado CNG AES-256-GCM + DPAPI; prueba focalizada 4/4 pasó en 46347183724; CI completo en curso. No es cifrado integrado ni autorización de migración.
- SBOM Python: 66 componentes, 0 vulnerabilidades reportadas por pip-audit; no cubre DLL/Chromium.
- Qt WebEngine: la versión oficial C++ 6.140.0 ya fue publicada y declara compatibilidad con Qt 6.12.0 y parches Chromium hasta 157.0.8103.50. PySide6 6.12.1 sigue en preparación y PyPI mantiene 6.12.0.140 sin provenance. No cambiar binarios hasta tener el wheel/bindings oficiales y source/notices exactos.
- Almacenamiento cifrado: diseño y prototipo de primitivas documentados; transient workspace, recuperación y migración aún sin resolver.
- Main CI usa helper de herramientas FFmpeg LGPL con hash fijado, sin Chocolatey ni empaquetado público. Run 46347382705 en curso.

Gate remains false; 1.0.2 installed by owner untouched; 1.0.3 private candidate only. No public tag/release or installer distribution.

---

# ESTADO VIGENTE — 30 nov. 2026 — candidato privado 1.0.3

La instalación del propietario 1.0.2 sigue intacta. El candidato 1.0.3 existe solo en ramas privadas de QA; no está autorizado para distribución. El MSIX real ya superó empaquetado, firma temporal, registro, activación, autodiagnóstico, UI de cinco pantallas y desinstalación en Windows CI; la entrega cifrada falló por normalización de la clave y se está reintentando. Run actual: [46346779810](https://github.com/kl4ne/meetingsplit/actions/runs/46346779810). No declarar artefacto entregado hasta verificar los dos archivos cifrados.

PR #32: mitigación WebGL desactivado antes de cargar UI; QA focalizada 3/3 aprobada. El primer CI completo falló por Chocolatey 504; se cambió a preparación LGPL FFmpeg/PyAV con hashes fijados. Nuevo CI [46346796472](https://github.com/kl4ne/meetingsplit/actions/runs/46346796472) en curso. No fusionar hasta CI completo verde.

Seguridad/licencias: fuente/atribuciones exactas de PySide6-WebEngine 6.12.0.140/Chromium siguen sin resolverse; faltan revisión de runtime nativo y licencia de cuDNN/VC++ redist. Tokenizers/Cython Apache-2.0 y FFmpeg LGPLv3 añadidos a fuente, no incluidos en candidato 1.0.3 existente. Microsoft Store NO-GO por almacenamiento plaintext de audio/transcripciones y ausencia de cifrado de datos de usuario. Diseño cifrado en docs/ENCRYPTED_STORAGE_DESIGN_1_0_3.md; DPAPI/EFS/BitLocker/Home constraints investigadas, sin código ni migración implementados.

Community-1 sigue NO-GO (2/4 criterios); editoriales Ollama NO-GO; Ollama sigue opcional. qa/release_gate.json conserva release_allowed=false. No generar instalador público, tag ni release. Ver HANDOFF.md y NEXT_ACTION.md para el próximo paso.

---

# ESTADO VIGENTE — MeetingSplit 1.0.2 privada consolidada (29 nov. 2026)

La referencia funcional es **1.0.2**, fuente congelada ab3f9169a245af1d70050d79583104a9d1807aee, integrada mediante PR #30 en 8ec20a2a2b7aec38e7cda4bf9517b2da36045501. La comparación con main confirma únicamente documentación posterior, sin cambios del código entregado.

- Compilación privada 46264198481: 729 pruebas aprobadas, 2 omitidas, inventario de 830 archivos/239 nativos, igualdad del portable extraído e instalación limpia/reinstalación/desinstalación aisladas aprobadas.
- PR #30 CI 46267898291: 729 motor, 17 interfaz, 10 comprobaciones de versión, auditoría de dependencias aprobada. Postmerge 46268210779: 729 aprobadas, 2 omitidas, 10 comprobaciones de versión, Windows success. Auditoría postmerge omitida por diseño.
- Propietario confirma funcionamiento satisfactorio y NVIDIA rápido. No hay mediciones de rendimiento ni aceptación formal individual de todos los casos.
- Fases 1–3: estabilidad, audio avanzado y herramientas de reuniones integradas y entregadas. Fase 4: exportación manual y Ollama opcional; API directa y calidad editorial de Ollama siguen pausadas/NO-GO. Diarización: evaluación local Community-1 reactivada de forma acotada; contrato, sidecar y visor de solo lectura están integrados, pero la precisión aún no está aceptada y falta una única prueba CPU en ASUS. Fase 5: candidato privado 1.0.2 entregado; ensayo MSIX pendiente de recibos originales, actualizador deshabilitado y controles de producción/distribución pública abiertos.
- Guía de usuario: [USER_GUIDE_1_0_2_ES.md](docs/USER_GUIDE_1_0_2_ES.md). Evidencia: [RELEASE_1_0_2_PRIVATE.md](docs/RELEASE_1_0_2_PRIVATE.md), [PRIVATE_1_0_2_COMPLETION.md](docs/PRIVATE_1_0_2_COMPLETION.md), [NATIVE_SECURITY_REVIEW_1_0_2.md](docs/NATIVE_SECURITY_REVIEW_1_0_2.md).

Preservar candidato y respaldo 1.0.1. No recompilar para recuperar recibos ni repetir pruebas fuente sin cambio. El alcance privado funcional está entregado; no equivale a proyecto completo bajo todos los criterios originales ni a autorización pública. Mantener release_allowed=false. Ver NEXT_ACTION.md para dependencias reales restantes.

---

# ESTADO VIGENTE — diccionario e historial integrados; exportación documental

El [PR #13](https://github.com/kl4ne/meetingsplit/pull/13) se fusionó en main 435f8100d6f8c3a664c80786fa6e654404aac933 tras [CI 46232218854](https://github.com/kl4ne/meetingsplit/actions/runs/46232218854): 512 motor, 2 omitidas, 14 navegador, 10 comprobaciones de versión, auditoría Python sin vulnerabilidades conocidas detectadas. CI posterior [46232565332](https://github.com/kl4ne/meetingsplit/actions/runs/46232565332) en curso al registrar. Diccionario e historial integrados en fuentes; no nueva instalación. Exportación Word/PDF en rama independiente `feature/document-export`, checkpoint 3a9a660c4d2a1f604902dfc6ea418bfbab1bc062: Word pasó, PDF falló extracción independiente; corrección en prueba [46232685697](https://github.com/kl4ne/meetingsplit/actions/runs/46232685697). No fusionar documentos hasta aprobar y conservar cambios de diccionario/historial al consolidar los archivos desktop compartidos. Siguientes: procesamiento múltiple, IA intercambiable y seguridad/licencias/instalador. Diarización y Ollama pausados. 1.0.1 instalada intacta, release_allowed=false, no publicar binarios.

---

# ESTADO VIGENTE — editor y reproductor integrados; siguientes herramientas

El [PR #12](https://github.com/kl4ne/meetingsplit/pull/12) fue fusionado en main df02fb103058bfd5d3dc7839ace4df936d2bae7b con autorización del propietario. [CI 46231044304](https://github.com/kl4ne/meetingsplit/actions/runs/46231044304) aprobada: 491 pruebas motor, 2 omitidas, 13 navegador, 10 comprobaciones de versión y auditoría Python sin vulnerabilidades conocidas detectadas. CI posterior [46231490307](https://github.com/kl4ne/meetingsplit/actions/runs/46231490307) in_progress al registrar. Fase 1 estabilidad y fase 2 audio integradas en fuentes; fase 3 editor manual, revisión y reproductor WAV PCM integrados. Falta diccionario, historial, exportación Word/PDF, otras funciones y diarización automática (NO-GO conservado, pausado). Fases 4 IA intercambiable y 5 distribución pública pendientes. Calidad de voz humana tras filtros, revisión nativa QtMultimedia/FFmpeg y aceptación física pendientes. Ver [checkpoint del editor](docs/TRANSCRIPT_EDITOR_CHECKPOINT.md). No generar binario o publicar ahora; 1.0.1 instalada intacta y release_allowed=false. Siguiente: verificar CI posterior y comenzar diccionario manual en rama independiente. Ollama y diarización en pausa.

---

# ESTADO VIGENTE — Candidato de editor manual y reproductor WAV

Candidato `integrate/transcript-editor` basado en main 461bb918. Editor manual con revisiones independientes TXT/SRT/JSON, reapertura y búsqueda; reproductor WAV PCM local con identidad SHA-256 y salto por marca temporal. [Evidencia](docs/TRANSCRIPT_EDITOR_CHECKPOINT.md): integración 30 pruebas de motor/Qt y 10 de navegador; reproductor 40 pruebas aprobadas, sin salida física de audio. PR final pendiente. El propietario autorizó fusionar y desplegar si procede; no corresponde generar binarios ahora. QtMultimedia requiere revisión de bibliotecas nativas y licencias antes de un nuevo paquete. Mantener 1.0.1 instalada, release gate cerrado, Ollama y diarización en pausa. Siguiente: diccionario personalizado, historial y exportaciones documentales.

---

# ESTADO VIGENTE — Fase 2 integrada; herramientas de reunión

El [PR #11](https://github.com/kl4ne/meetingsplit/pull/11) fue fusionado en main a9fba7bd8585ad79be245baf868781f1138be27d después de [CI 46224826533](https://github.com/kl4ne/meetingsplit/actions/runs/46224826533): 451 pruebas aprobadas, 2 omitidas, 12 navegador, 10 comprobaciones de versión y auditoría Python sin vulnerabilidades conocidas detectadas. CI posterior [46225013154](https://github.com/kl4ne/meetingsplit/actions/runs/46225013154) en curso al registrar. Funciones de audio opcionales y copia de escucha revisada integradas en fuentes; la instalación 1.0.1 anterior no contiene esos cambios. Calidad de voz humana, exacto paquete LGPL y aceptación física permanecen pendientes. Ver [registro de fases](docs/PHASES_TASKS_21_80.md). No generar binarios, no publicar, `release_allowed=false`. Mantener pausados Ollama y diarización (NO-GO). Siguiente fase: editor manual de transcripciones con revisiones separadas, después reproductor y diccionario, sin alterar originales ni ZIP. Los bloques inferiores son históricos.

---

# Fase 2 — procesamiento de audio, candidato de fuentes

`integrate/audio-phase2`: nuevas opciones explícitas, copias separadas, selección de silencios revisados y mapa temporal. Pruebas de audio, navegador, widgets Qt y cuatro horas sintéticas aprobadas en rama de investigación. [Evidencias y límites](docs/PHASES_TASKS_21_80.md). PR final requerido. No hay nueva entrega; 1.0.1 instalada intacta. Fases 3–5 y revisión nativa/licencias pendientes. No reactivar experimentos de Ollama ni diarización sin decisión específica.

---

# ESTADO VIGENTE — estabilidad integrada en main

El [PR #10](https://github.com/kl4ne/meetingsplit/pull/10) fue fusionado tras la regresión final [46220521736](https://github.com/kl4ne/meetingsplit/actions/runs/46220521736) aprobada: 389 motor, 2 omitidas, 11 interfaz, 10 comprobaciones de versión y auditoría Python sin vulnerabilidades conocidas detectadas. Merge `8134ddbfb294c56ddfbffb59c1cf366539950e99`. La CI automática posterior [46220732588](https://github.com/kl4ne/meetingsplit/actions/runs/46220732588) está en curso al registrar este checkpoint. Código fuente 1.0.1 mejorado; los paquetes 1.0.1 ya instalados NO contienen estas correcciones y permanecen intactos. No se generó ejecutable, no hay release, `release_allowed=false`. La seguridad nativa, licencias y aceptación física siguen abiertas. No reiniciar Ollama. Leer [auditoría de estabilidad](docs/STABILITY_AUDIT_1_0_1.md), [seguridad nativa](docs/NATIVE_SECURITY_REVIEW_1_0_1.md) y [propuesta de hablantes](docs/SPEAKER_DIARIZATION_PROPOSAL.md). Siguiente: verificar CI de main y abrir rama independiente de diarización, comenzar por alineación sintética y evaluación de viabilidad sin descargar modelos ni alterar el motor actual. Las entradas inferiores son históricas.

---

# Candidato de estabilidad — integración pendiente

Rama `integrate/101-stability` desde main 9cf5e17; consolida las correcciones verificadas en la rama histórica `fix/101-zip-staging-audit` sin trasladar sus siete workflows focalizados. Ver [auditoría](docs/STABILITY_AUDIT_1_0_1.md) y [seguridad nativa](docs/NATIVE_SECURITY_REVIEW_1_0_1.md). No cambia la versión 1.0.1 ni los ejecutables entregados. El PR final debe aprobar pruebas Windows y auditoría Python; la revisión nativa/licencias y distribución pública permanecen pendientes. Ollama opcional, no reabrir la investigación editorial.

---

# ESTADO VIGENTE — 1.0.1

Ver [código, entrega y pruebas de 1.0.1](docs/RELEASE_1_0_1.md) y [punto de continuidad](HANDOFF.md). La integración en `main` es de fuentes; los paquetes Windows de esta versión no se publican. Se conserva Ollama opcional sin aceptación de calidad editorial. Las entradas de versiones anteriores son históricas.

---

# HISTÓRICO — 2026-11-28 — PAUSA EDITORIAL

Decisión del propietario: conservar Ollama opcional y el trabajo realizado, no continuar experimentos hasta nueva autorización. Portable de revisión 0.8.19 intacto; audio/Whisper/NVIDIA/exportación disponibles con la minuta automática desmarcada. Main 0.8.18, PR #7 abierto en borrador, release_allowed=false. Ver [cierre técnico](docs/MINUTES_FUTURE_HANDOFF.md), [HANDOFF](HANDOFF.md) e [índice de evidencias](docs/MINUTES_EVIDENCE_INDEX.json). Las entradas inferiores son históricas, no tareas activas.

---

## Estado vigente — comparación real contextual en ASUS (2026-11-28 UTC)

El propietario completó QA contextual local sobre transcripción existente 0.8.19; 21 llamadas/275.44 s, ninguna CPU forzada, 642/642 referencias verificadas, 4197→2376 palabras, 100→16 temas, 87→72 gaps, 26 review intactos, dos avisos idénticos, cero uncited. Tres rechazos operativos y errores semánticos/omisiones impiden aceptación profesional. Ver HANDOFF.md y último checkpoint. Próximo diagnóstico y recuperación acotada, no repetir audio ni promover default. Main 0.8.18, 0.8.19 portable de revisión intacto, release_allowed=false. Todo lo siguiente es histórico.

## Estado vigente — 2026-11-27 — primera prueba real 0.8.19

El propietario confirma excelente funcionamiento NVIDIA en su ASUS; manifest 0.8.19 registra NVIDIA GPU / Whisper medium, trabajo completo, 273 segmentos y ZIP íntegro; 5 MP3 y 5 checkpoints verificados. La grabación exportada termina con silencio digital, no se detecta fallo de GPU en las partes vacías. Calidad editorial aún NO-GO (100 temas, 87 pasajes sin síntesis, 26 review, 2 sin cita y 8 avisos compuestos), evidencia técnica anonimizada en checkpoint. Siguiente reparación: contextualizar fragmentos ASR manteniendo citas originales, sin tocar GPU/audio ni repetir reunión. Main 0.8.18, release_allowed=false, sin nueva versión/build. Leer [HANDOFF.md](HANDOFF.md). Todo lo siguiente es histórico.

## Estado vigente — 2026-11-27 — portable 0.8.19 verificado para revisión

El portable autorizado está disponible: [artefacto QA 15236425376](https://github.com/kl4ne/meetingsplit/actions/runs/46078575131/artifacts/15236425376). Fuente 448a8502521192034e939145d43cc6b18b90898e, CI #46078498354 verde (359 motor, 2 omitidas, 11 navegador, auditoría). Build #46078575131 verde, SHA-256 del ZIP interior d93c2334a1a2a81d26ef02a89d92952f268cb7695c3dd587fc1d80ba08ba05e5; 696 archivos y self-check Windows verificados. Pendientes ASUS y aceptación editorial. Leer [HANDOFF.md](HANDOFF.md) y [guía de prueba](docs/PORTABLE_0819_QA.md). Main 0.8.18, release_allowed=false, sin Setup/tag/release. Todo lo que sigue es histórico.

## Estado vigente — 2026-11-27 — candidato 0.8.19 de revisión

El propietario autorizó explícitamente preparar el portable privado 0.8.19 para pruebas, aceptando las limitaciones editoriales documentadas, sin publicación pública. Numeración QA, no aceptación editorial. Código funcional previo validado en `a85cd3e502e55f48b7bf8e7815e44fe2e9733c47`, #46077071845 (358 motor, 2 omitidas, 11 navegador y auditoría). Fuente versionada `448a8502521192034e939145d43cc6b18b90898e`, CI #46078498354 en progreso. Rama QA aislada `qa/portable-0819-review-448a850`, SHA `d50567c222c91fab13faacef44431eda83a526f3`, [run #46078575131](https://github.com/kl4ne/meetingsplit/actions/runs/46078575131) en progreso, exige CI correcto antes de compilar portable-only. ZIP y self-check pendientes. Main permanece 0.8.18; no merge/tag/release/Setup; release_allowed=false. Leer [HANDOFF.md](HANDOFF.md) y [evaluación editorial](docs/MINUTES_EDITORIAL_ACCEPTANCE.md). Todo lo que sigue es histórico.

## Estado vigente — 2026-11-27 — reparación 0.8.19 en PR #7

**Leer [HANDOFF.md](HANDOFF.md) primero.** Es el punto de continuidad canónico para el próximo chat, junto con el [plan de terminación](docs/MEETINGSPLIT_FINISH_PLAN.md) y [registro de evidencias](docs/MINUTES_QA_LEDGER.md). Último código validado: `6b92c8f25ee9314065e3085cc6341d6005bfc30f`; 291 pruebas motor +11 interfaz, 2 omitidas, replay completo 9/9. Prueba temática variada #46025742614 finalizada: fallo de aceptación (16/17 hechos, 8/9 temas, dos traducciones rechazadas); artefacto 15214500646 inspeccionado. Ver último checkpoint. Main sigue en 0.8.18; objetivo 0.8.19 no numerado ni empaquetado. Release gate cerrado. Los checkpoints históricos siguientes no representan el estado vigente de esta rama.

Reparación variada aislada: 107 regresiones aprobadas (#46030916887). Recuperación #46031770427 aprobada (17/17 hechos, 9/9 temas, 54/54 filas citadas). Cambios integrados, CI pendiente. Lectura manual detectó dos falsas propuestas y detalles de accesibilidad omitidos; calidad editorial aún no aprobada. Consultar HANDOFF.md.

CI de recuperación variada #46033392154: 316 pruebas aprobadas, 2 omitidas. Replay de modalidad #46033519061: 55 pruebas, exactamente dos falsos temas detectados. Guarda integrada; CI combinada pendiente. Próximo: recuperación focalizada y revisión editorial de omisiones dentro de citas.

CI #46034100640: 324 pruebas aprobadas, 2 omitidas. Prueba puntual #46034184111 falló por omitir una fuente. Nuevo experimento de arquitectura source-first #46036960062 en curso, aislado. Consultar HANDOFF.md y último registro técnico.

Source-first #46036960062: 55 unidades, 26 traducciones aceptadas; falló agrupación por siete conflictos. Reparación aislada en curso; leer HANDOFF.md y último checkpoint. Sin integración ni paquete.

Agrupación source-first #46038580739 aprobada: 55 unidades, nueve grupos, 26 traducciones reutilizadas. Calidad de prosa/resumen aún no aprobada. Nuevo experimento ejecutivo aislado; leer HANDOFF.md.

Resumen ejecutivo libre #46046370941 falló por omitir grupo; nueva comparación de frases por grupo #46047669072 en QA. No integrado; leer HANDOFF.md.

Serie de resumen ejecutivo cerrada: #46047669072 pasó formalmente pero no justifica costo/redacción. Opción source_first acotada en rama QA, prueba bilingüe fresca #46049354590 en cola. Leer HANDOFF.md. Desktop y main intactos.

Prueba bilingüe #46049354590: timeout de primera extracción (900 s), 34 pruebas aprobadas; nueva extracción metadata-only acotada en QA #46055337219. Consultar HANDOFF.md. No integración ni paquete.

Extracción bilingüe metadata-only #46055337219 completó 8/8 hechos, preservó 18 filas descriptivas en ambos idiomas; falló aceptación por traducciones. Reparación aislada focalizada #46057746118 en curso, leer HANDOFF.md. No integración ni paquete.

Replay bilingüe #46057746118 aprobado: 7/7 traducciones, 8/8 hechos; continúa evaluación de calidad. Nuevo caso de capacidad y densidad #46059887920, fuente acotada y modos distintos, aislado. Leer HANDOFF.md. No integración ni paquete.

Caso denso #46059887920: 50 preflight, 111 frases contabilizadas, diez hechos presentes, dos falsas propuestas y un review. Corrección por frase aislada y replay sin inferencia. Advertencia de escalabilidad: 24 llamadas/1899 palabras. Leer HANDOFF.md; no integración ni paquete.

---

## Continuity checkpoint — timeout recovery / main integration 2026-10-21

- **Main HEAD:** `c3af16d` before this documentation-only checkpoint.
- Isolated pinned LGPL stack successfully merged to `main`, without a
  public Release or installer for users. This includes source-built
  PyAV 16.0.1, BtbN FFmpeg 8.1.3 LGPL/shared (pinned SHA-256),
  manual-QA-only workflow, audio exports, legal receipts, and
  fail-closed native codec checks.
- Windows tests-only CI **#39602465892 PASSED: 84 passed, 2 skipped**.
  This run skipped executable packaging and installer uploads as intended.
- Latest full pinned Windows package QA #39599798144 PASS:
  82 tests passed, 2 skipped, frozen app, MP3/M4A/WAV,
  installation/reinstall/uninstall; no known GPL codec DLLs.
- Authentic 0.8.5 to 0.8.6 isolated upgrade #39598790616 PASS.
- Pinned QA evidence archive saved to Library:
  `/Proyectos/MeetingSplit/MeetingSplit-pinned-LGPL-QA-reports-2026-10-21.zip`.
- Exact frozen Windows package contains Qt WebEngine/Chromium and a
  bundled CTranslate2 `cudnn64_9.dll`. Their redistribution provenance
  and the complete third-party source/notices must be reviewed. These
  material findings are documented in `docs/THIRD_PARTY_REVIEW.md`.
- Remaining blocker flags in `qa/release_gate.json`: complete
  interactive install/cancel/optional component acceptance and
  third-party license/security review. Final pinned package on the ASUS
  with GPU + Ollama still requires confirmation.
- VERSION REMAINS 0.8.6; `release_allowed=false`. Do not offer a
  definitive installer or public release. Integrity untouched.

## 2026-10-21 — pinned LGPL media integrated into main (DEVELOPMENT, NO RELEASE)

- Verified packaged code from isolated branch `qa/consolidated-20261021`
  Windows Actions #39599798144: **82 passed, 2 skipped**; PyInstaller,
  installer/portable, frozen self-check, Qt WebEngine, MP3/M4A/WAV
  export-and-PyAV decode, silent install/reinstall/uninstall all passed.
- Pinned FFmpeg 8.1.3 LGPL shared asset SHA-256:
  `453a30a5019676e805a85d4845e3aad31234dfed4ae0ea2b1d4e97254dc44b0a`.
  PyAV 16.0.1 is built from pinned official source and repaired against
  that exact FFmpeg runtime. Native QA inventory: **680 files / 211 native**,
  no libx264/libx265 detected and no --enable-gpl or --enable-nonfree.
- Authentic **0.8.5 -> 0.8.6 upgrade** passed on throwaway Windows
  Actions #39598790616 (install old 22 s, upgrade new 22 s,
  uninstall 2 s, external data preserved).
- Main workflow retains **manual-only** installer packaging; new
  LGPL media preparation is conditional on manual QA packaging.
  Temporary QA branch workflows have NOT been merged into main.
- Work remaining before distribution: native LGPL/Qt/Chromium legal
  compliance evidence, interactive cancel/retry and optional component
  acceptance, ASUS check of exact consolidated build, signing decisions.
- **release_allowed=false**, version remains 0.8.6. No new user
  installer or GitHub Release produced by this code integration.

## Verified LGPL-native QA checkpoint — 2026-10-21

- The GPL-enabled old media stack was replaced **on QA branch only** by
  source-built PyAV and LGPL-shared FFmpeg 8.1, Windows QA **PASSED**.
- Frozen Windows native inventory: 679 total files / 211 native files;
  no x264/x265 or FFmpeg GPL/nonfree flags. See
  `docs/QA_LGPL_2026-10-21.md`, run #39595255314 and artifact #12343733718.
- Vendor digest now pinned to immutable dated release for a *future QA run*;
  that exact archive is not yet tested in a consolidated installer.
- Authentic previous-version upgrade run #39596746344 still executing.
- **Main executable dependencies are not switched yet**; no user Release,
  no version bump and `release_allowed=false`.

## LGPL-native rebuild checkpoint — 2026-10-21 — RELEASE STILL BLOCKED

- Isolated branch: `qa/consolidated-20261021`. Do not merge untested
  binary/dependency changes or publish a new user installer.
- QA Windows run #39594879663 **FAILED SAFELY**: PyAV 16.0.1 compiled
  against BtbN n9.0 LGPL FFmpeg headers failed on removed
  `AVCodec.supported_*`/pixel-format fields. No package was published.
- Next QA Windows run #39595255314 successfully completed the
  **LGPL FFmpeg 8.1 / source-built PyAV 16.0.1 preparation** and proceeded
  to PyInstaller. Its packaged self-check and artifact review are still
  PENDING until the workflow completes.
- Experimental code under `qa/consolidated-20261021`:
  `scripts/prepare_lgpl_media.ps1`,
  `qa/validate_lgpl_media.py`, `tests/test_validate_lgpl_media.py`,
  `docs/QA_LGPL_PLAN.md`, and stricter package audit.
  Local negative-gate tests: 5/5 passed.
- The GPL-enabled Gyan/Chocolatey FFmpeg and official PyAV wheel are NOT
  replaced in `main` yet. An authentic v0.8.5->0.8.6 isolated upgrade
  script is staged as `qa/windows_upgrade_from_v085.ps1` but unexecuted.
- The BtbN `latest` URL is mutable; freeze an exact source and SHA-256
  before promoting the LGPL build. Full third-party license review,
  upgrades/cancellation and ASUS acceptance remain open.
- Version stays 0.8.6; `qa/release_gate.json` remains
  `release_allowed=false`. Integrity Business Filings untouched.

## Consolidated Windows QA execution — 2026-10-21

- Isolated QA run #39592132218 **SUCCESS** (development only):
  https://github.com/kl4ne/meetingsplit/actions/runs/39592132218
- Actual Windows disposable install/reinstall/uninstall and frozen UI checks passed.
- SHA-256 manifest: 670 package files / 205 native binaries / 950,475,677 bytes.
- **New confirmed redistribution blocker:** shipped FFmpeg 9.0.2 has
  `--enable-gpl --enable-version3 --enable-static`; PyAV separately bundles
  native x264/x265 codec DLLs. Resolve corresponding source/build/notice duties
  or replace with compliant packages before distribution.
- Details: `docs/QA_CONSOLIDATED_2026-10-21.md`.
- User's actual v0.8.5 upgrade, interactive cancellation, optional download
  failure matrix and final ASUS acceptance remain untested for this package.
- Main version stays 0.8.6; release_allowed is false. QA artifacts were
  uploaded to Actions, not published as a GitHub Release.

# Pre-installer QA checkpoint — 2026-10-21 — RELEASE HOLD

- Latest code checkpoint: `fba16d8`; the application remains **0.8.6**.
- Tests-only Windows CI #39590281003: **72 passed, 2 skipped**, no installer.
- Tests-only Windows CI #39590849581: **75 passed, 2 skipped**, no installer.
- Added `qa/native_inventory.py` (SHA-256 manifest of actual frozen native files and
  conservative FFmpeg GPL/nonfree flag detection), included in future manual QA package reports.
- Added failure-injection tests for vendor downloads, cancellation, disk exhaustion,
  occupied Ollama port and reuse of an existing service.
- Ollama setup receipts now distinguish `complete`, `cancelled`, `failed`;
  the interrupted state is no longer misleadingly reported as `testing`.
- Native manifest **cannot be populated or legally approved until a consolidated
  Windows QA package exists**. Full Qt/Chromium, FFmpeg/PyAV, CTranslate2, NVIDIA
  and Ollama notices/source compliance, installer matrix and natural-meeting
  accuracy still require validation.
- `qa/release_gate.json` remains false. No production Release or new installer delivered.

## Pre-installer development checkpoint — 2026-10-21

- Added a frozen-package SHA-256 inventory and conservative FFmpeg build-flag review.
- Added offline regression tests for interrupted vendor downloads, timeouts,
  low disk space, an occupied managed Ollama port and existing Ollama reuse.
- `qa/native_inventory.py` passed 5 local synthetic Python tests. Optional
  component fault-injection tests require Windows CI validation.
- Only a future manually authorized **QA build** can collect a report from
  actual frozen Windows binaries; NO new installer or public Release has been created.
- The release gate stays BLOCKED and the application version remains 0.8.6.

# CURRENT checkpoint — 2026-10-21 — RELEASE HOLD

Latest observed updates:
- Local frozen EXE tested on the actual ASUS RTX 4070: CUDA/medium synthetic
  speech passed EN (0.78 s) and ES (0.62 s); Ollama qwen3:4b completed synthetic
  minutes EN (100.31 s) and ES (87.48 s). Both retained Ana/Friday and Luis/Monday.
  These are short synthetic checks, not general accuracy or sustained-speed claims.
  EXE SHA-256: 8c6616ca02b7c54983d3841e650915153d187125dee0500e0754f4479e9e1831.
  Frozen Qt/FFmpeg/Whisper self-check and hidden five-screen WebEngine load passed.
  This tested binary predates the subsequent general prompt/legal-text changes;
  the final consolidated installer still requires acceptance before any delivery.
- Fixed local packaging contamination: unrelated host Poppler ICU was shadowing
  Windows ICU and breaking frozen QtCore. Build PATH is process-scoped. Custom
  Qt hooks exclude unused QML/debugger/virtual-keyboard modules; native package
  audit passed with no blocked unused Qt modules. This does not close native licensing.
- Real generated English minutes used "None" for an unspecified pending section.
  Generalized production instructions now request "Not specified" for absent
  section information and no longer mention example draft tasks. Separate source
  evaluation passed in 128.42 s with Priya/reserve room/Tuesday, Marco/confirm
  capacity/Wednesday and $200; no Ana/Luis/draft tasks appeared, absent sections
  used "No especificado". Minor generated wording still warrants human review.
- Original MIT/LGPL/GPL texts missing from exact installed wheel notices are now
  retained with upstream URLs/hash receipts. License explicitly preserves LGPL
  library modification/replacement and debugging rights. Full corresponding-source,
  Chromium/native notice and security review remains OPEN.
- Local full regression before packaging: 71 passed, zero skips (126.23 s).
  Latest targeted component/storage/build regression: 32 passed (4.32 s).
- Previous development runs 39541919344, 39542617600, 39543320166 and 39543467751
  completed successfully. Disposable CI installer clean/reinstall/uninstall smoke
  passed on the earlier source; it does not test a real 0.8.5 upgrade or cancellation.
- User explicitly requested conserving Actions minutes. No Actions run started
  during this continuation. Installer builds now require manual QA dispatch; commit
  markers no longer trigger packaging. Superseded runs cancel automatically,
  optional Inno tooling only installs for packaging, duplicate tests are removed,
  job timeout reduced to 40 min and frozen startup check bounded to 60 s.
  Save this checkpoint with [skip ci]; do not dispatch another build speculatively.
- One-hour synthetic repeated EN/ES workload completed on ASUS CUDA/medium in
  339.3 seconds: 7 exported clips, 622 transcript segments, subtitles and ZIP.
  This is workload evidence, not natural-meeting accuracy or a three-hour test.
- Actual missing-library CPU recovery passed in a fresh process without application
  CUDA folders: cublasLt64_12.dll absent, CPU transcribed both EN/ES test samples.
- Finished English and Spanish synthetic minutes reviewed: Ana/send/Friday and
  Luis/review/Monday preserved; unknown meeting date not invented, attendance not
  assumed, headings/statuses localized. Spanish succeeded alone in ~96 s after a
  concurrent GPU stress run had caused a bounded timeout. Production unloads Whisper
  before starting Ollama; generated text always still requires human review.
- Optional minutes failure now preserves completed transcript/audio/SRT/ZIP and
  exposes MINUTA_NO_GENERADA.txt in Results; integration regression passed.
- Existing Ollama weights must also have an API-reported source path validated as
  internal and unsynced before reuse. Unknown/USB/cloud paths and remote aliases
  are not reused; a separate managed installation remains available.
- Original NVIDIA license texts and Ollama MIT notice included for review before
  optional download. Exact Qt/FFmpeg source and native licensing/security obligations
  remain open.
- First development build 01343bb: Windows compilation, frozen self-check, Setup
  and portable archive passed (run 39541919344). c415e18 disposable installer
  smoke QA also passed (run 39542617600). No new version or Release.
  Artifact downloads have a 512 MiB connector limit; future portable/setup/reports
  are uploaded separately for internal inspection.

Continue `kl4ne/meetingsplit` main from `434651f`. Keep app version **0.8.6**.
NO Release, new version number, user delivery or installation request until CUDA,
optional Ollama, installer QA, regressions, security and licenses are evaluated.
Commits/development CI are allowed. Do not touch `kl4ne/integrity-business-filings`.
All older next-step/delivery instructions below are historical and superseded.

Implemented in this checkpoint:
- Pinned Faster-Whisper 1.2.1 / CT2 4.6.2 / PyAV 16.0.1, patched setuptools and
  tested Qt/build versions. Testing found real dependency breaks: CT2 4.6.0 needed
  removed pkg_resources; PyAV 19 removed metadata_errors required by Faster-Whisper.
- Optional NVIDIA cuBLAS 12.4.5.8, CUDA runtime/NVRTC 12.4.127 and cuDNN 9.1.1.17:
  official SHA-256/size pinned archives, safe extraction, internal storage validation,
  retained licenses and cancellation. No driver/admin/global PATH/System32 changes.
- Complete split cuDNN preflight and isolated bounded lazy-inference probe; existing
  small/int8 CPU fallback retained. Whisper released before Ollama to free VRAM.
- Unchecked optional component wizard from Inno Setup and Settings; base package
  has no NVIDIA/Ollama archives or model weights.
- SHA-pinned Ollama 0.40.6 standalone; reuse ready existing qwen3:4b on 127.0.0.1:11434,
  otherwise own temporary server on 127.0.0.1:11435 with models in selected internal
  folder. Never pull into an existing server with unknown storage location. No
  system service/startup/global environment changes. Loopback only, no proxies or
  redirects, fixed model, progress/cancellation, bounded reads, cold-load handling,
  license/digest receipt and synthetic minutes test. Reject empty/truncated output.
- Existing five EN/ES pages, enlarged fonts, direct PayPal and plain credit retained.
  Custom/corporate OneDrive roots additionally blocked; USB security retained.
- Explicit fail-closed qa/release_gate.json and license inventory collection.
  Normal pushes test only; installer builds require explicit manual workflow input.
  CI has no Release permission. Use [skip ci] for locally validated checkpoints
  when no new runner evidence is needed.

Observed here on the actual ASUS (source environment; no private meeting audio):
- Hardware: ROG Strix G614JI, RTX 4070 Laptop 8188 MiB, driver 617.42.
- Official NVIDIA archives downloaded/hash verified under ignored work/hardware.
  CUDA inference passed with silence and Windows TTS EN/ES samples (~10 s each),
  small and medium. Final CT2 4.6.2 medium CUDA int8_float16: ~0.72 s EN / ~0.61 s ES
  after preparation. These short warm tests do not establish long-recording or
  frozen-installer acceptance. Medium preserved Ana/Luis and stated $5000 budget;
  small confused some names, reinforcing manual review.
- CPU small/int8 also transcribed both synthetic speech samples. User's previous
  six-clip CPU/~11 min success remains the real-meeting baseline.
- Read-only actual drive checks: internal C:/D: accepted, J: rejected as USB.
- Regression batch: 55 passed, 1 skipped before final added tests; browser/optional
  security batch: 26 passed. Final counts/CI recorded in NEXT_ACTION when available.
- Python dependency audit after CT2/setuptools/pip correction: no known advisories
  from pip-audit. Native licensing/security review remains pending.
- Ollama runtime/model downloaded; endpoint, model and license validated. Initial
  minutes tests exposed cold-load timeout and a model declaring thinking.values=[true].
  Disabling thinking was not supported. The corrected client enables its separate
  thinking channel, discards that field, reserves adequate context/output budget,
  and rejects truncation. A finished English synthetic minute was generated and
  reviewed; explicit locale/task rules corrected mixed-language headings and an
  omitted task. Corrected English output includes both Ana/Friday and Luis/Monday,
  no invented date and no claim of confirmed attendance. Spanish QA also passed;
  see latest updates above.
- Full local regression with final pinned dependencies: 68 passed (no skips),
  including browser EN/ES navigation. Subsequent small fixes require targeted checks.

Remaining: corrected EN/ES minutes assessment, frozen EXE/installer end-to-end GPU
and Ollama, clean/upgrade/cancel/uninstall, long-recording/resource tests, complete
native dependency and GPL/LGPL redistribution evaluation. Keep release gate closed.
See docs/OPTIONAL_COMPONENTS.md and docs/THIRD_PARTY_REVIEW.md.

---
## Historical checkpoints (superseded next steps)

## MeetingSplit v0.8.6 — Windows CI SUCCESS
- Github Actions run #39537216562: https://github.com/kl4ne/meetingsplit/actions/runs/39537216562
- **37 tests PASSED, 1 skipped** in Windows (job ran tests twice); PyInstaller EXE self-check passed; portable ZIP and Setup EXE verified; upload-artifact completed.
- Artifact ID **12317478170**: `MeetingSplit-v0.8.6-Windows-build-unvalidated-on-user-hardware` (~654 MB, retention 14 days).
- Large readable typography (+2 scale steps) across all five EN/ES pages published. Acceptance on ASUS Windows hardware remains pending; this is still a development build, not a production Release.
- User confirmed v0.8.5: internal D: accepted, CPU fallback transcribed six clips correctly in ~11 minutes, GPU CUDA 12 library missing. No changes to working audio engine in v0.8.6.

## VERIFIED USER ACCEPTANCE — MeetingSplit v0.8.5 (2026-10-20)
- User confirmed internal D: was ACCEPTED.
- User confirmed all six audio segments were successfully transcribed on CPU, taking approximately 11 minutes.
- Windows CUDA acceleration is still unavailable because cublas64_12.dll cannot load; CPU fallback works. No GPU fix claimed.
- User requested that all UI fonts be TWO STEPS LARGER, on every screen. v0.8.6 implements only layout/typography and version metadata, preserving working audio functions and storage security.
- Chromium QA visually checked five EN/ES screens at 1366x768, 1440x900, 1920x1080, 2560x1440. Windows CI and ASUS approval pending.

## v0.8.6 typography checkpoint
- User confirmed v0.8.5 accepted internal D: and transcribed 6 audio segments on CPU successfully in approximately 11 minutes.
- CUDA 12 is still missing cublas64_12.dll; fallback is functional but GPU acceleration is not fixed.
- User requested ALL UI letters two typographic steps larger, implemented in CSS for v0.8.6. Pending Windows CI and visual acceptance.

# MeetingSplit v0.8.5 — Checkpoint

User-reported v0.8.4 behavior: D: rejected after slow check; GPU DLL failure recovered to CPU but stayed on transcription 1/6 for a long period; Start Processing gave inadequate immediate feedback. Split-only mode succeeds.

The v0.8.5 source modifies storage querying, CPU performance mode and visual feedback. Actual acceptance on user ASUS is NOT yet confirmed. CUDA acceleration is not repaired; it is deliberately avoided when missing libraries.

Next: GitHub Windows CI, inspect build artifact, then verify C: and D: drives on ASUS, CPU transcript (2–5 min) and spinner/timer. Do not allow USB J: or synced folders; no Integrity modifications.

# MeetingSplit — MASTER_STATUS

**Version in development:** 0.8.5. **Repository:** public `kl4ne/meetingsplit`, `main`.

## Verified from previous run
- GitHub Actions run #39522806473 built v0.8.3 Windows portable and installer successfully. GitHub self-check/CI passed, but ASUS testing exposed two runtime issues.
- On ASUS Windows 11, internal D: selection was rejected; C: selection inside a cloud sync folder was rejected; C: root subfolder worked. The original drive verifier relied too heavily on `Get-Partition | Get-Disk`.
- ASUS CUDA transcription failed with `Library cublas64_12.dll is not found or cannot be loaded` after processing began.

## New v0.8.5 corrections awaiting hardware confirmation
- Use Windows CIM to classify drive D: if Storage module lacks BusType, with USB/PNP override and no network/USB exceptions.
- LocalAppData is starting folder for chooser; OneDrive/Google Drive remain intentionally excluded.
- GPU DLL preflight and lazy CUDA runtime failure retry via CPU, preserving transcript integrity.
- Unit and integration regressions added. Check GitHub CI before claiming Windows acceptance.

## Gates
- Build and verify v0.8.5 GitHub Actions.
- Validate D: selection and C: non-synced folder on actual ASUS; confirm removable J: is rejected.
- Validate GPU preflight CPU fallback without missing cublas error, then evaluate legitimate CUDA 12/cuDNN 9 installation for GPU.
- Validate actual transcriptions, model download, installer, 1–3h runs, license notices. No public Release until then.
- Do not touch Integrity Business Filings; do not upload audio or credentials to GitHub.
