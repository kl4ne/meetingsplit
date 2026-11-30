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

# Continuidad — QA de publicación atómica cifrada — 30 nov. 2026

Rama `feature/encrypted-atomic-publication-qa`: prototipo Windows QA-only, objetos acotados y pointer cifrado, lock cooperativo, staging ciphertext, verificación y recuperación fail-closed. Pruebas sintéticas de interrupción y reinicio pendientes de resultado. Ver `docs/ENCRYPTED_ATOMIC_PUBLICATION_QA.md`. No integrar ni migrar datos, no repetir inferencia aprobada. `release_allowed=false`.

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


---

# Estado inmediato — 30 nov. 2026

MSIX privado 1.0.3: [run 46346779810](https://github.com/kl4ne/meetingsplit/actions/runs/46346779810) SUCCESS; MSIX y recibos cifrados se descargaron y verificaron con la clave privada; hash y tamaño coinciden con recibo; temporales descifrados eliminados. Artefactos cifrados retenidos hasta 14 dic. No usar para instalar: certificado self-signed temporal de QA, no publisher signature.

Main Windows CI [46347804467](https://github.com/kl4ne/meetingsplit/actions/runs/46347804467): SUCCESS, 776 passed / 17 skipped; FFmpeg LGPL pinned test helper validado.

PR #32 [46348386152](https://github.com/kl4ne/meetingsplit/actions/runs/46348386152): tests de engine/version y dependency audit SUCCESS; browser UI QA aún in_progress.
PR #33 [46348396997](https://github.com/kl4ne/meetingsplit/actions/runs/46348396997): tests de engine/version y dependency audit SUCCESS; browser UI QA aún in_progress. CNG focused 4/4 ya SUCCESS.

Próximo: esperar browser UI QA de ambos PRs; si ambos verdes, fusionar #32 y #33 y crear el siguiente prototipo de formato de archivo cifrado por chunks. No integrar cifrado en producción ni migrar datos hasta resolver workspace temporal/recovery. Qt WebEngine source/notices y Store privacy siguen NO-GO; release_allowed=false. 1.0.2 instalada intacta.

---

# Última verificación CI — 30 nov. 2026

Main Windows CI [46347804467](https://github.com/kl4ne/meetingsplit/actions/runs/46347804467) SUCCESS: 776 pruebas aprobadas, 17 omitidas; helper QA de FFmpeg LGPL descargó el asset fijado (SHA-256 dbed3e64d68de76472bf2cd0b0f3250384fb96bac14b635a708e998f6e1d6996) sin Chocolatey ni empaquetar binarios. PR #32, nuevo full run 46348386152 aún en instalación de dependencias; focused WebEngine 3/3 y tests generales de engine/version/browser preliminares pasan, auditoría de dependencias en curso. PR #33, focused CNG/DPAPI 4/4 pasa en 46348390706; full PR CI aún pendiente. No fusionar hasta los dos full checks verdes.
MSIX privado 1.0.3 ya SUCCESS y ambos artefactos cifrados descargados/verificados: el MSIX se descifró autenticadamente, hash/tamaño coinciden exactamente con el recibo, ZIP CRC limpio, 845 entradas, identidad 1.0.3.0. Los archivos descifrados temporales se eliminaron tras cotejo; se conservan solo los artefactos cifrados y la clave de recuperación local. Firma temporal QA no es publisher signature. Store/license/security gate sigue false.

---

# Fase 5 — MSIX 1.0.3 privado validado y entregado cifrado

[Run 46346779810](https://github.com/kl4ne/meetingsplit/actions/runs/46346779810) SUCCESS. Build/native receipts SUCCESS; MakeAppx, firma temporal, SignTool verify (0 warnings/errors), registro Appx 1.0.3.0, activación real, self-check requerido, UI QA 5 pantallas y uninstall SUCCESS. El runner retiró paquete/certificado temporal y cifró ambos artefactos antes de subirlos.

Artefactos Actions (retención hasta 14 dic. 2026):
- MSIX sellado: artifact 15345291138, ZIP SHA-256 ed8944654c198b88a5b6e54c0bea4da2ba028ba2e4a1440b0d2b1e2516da419d.
- Recibos sellados: artifact 15344688083, ZIP SHA-256 91b84bdfc39ab3de977cc6e4df6e750891f2bf7def882a15985a09d2deefe808.

Ambos artefactos se descargaron, se verificaron sus hashes externos, se descifraron autenticadamente con la clave de recuperación y se cotejaron. MSIX descifrado: 501,984,679 bytes, SHA-256 4e320c5f547d9271b335a93fe087bcde8600eb2c2caf5b0ae29d4aa93f733f2e; CRC limpio, 845 entradas, AppxManifest 1.0.3.0 y firma incluida. El hash/bytes coinciden exactamente con msix-103-receipt.json. Recibo reporta self-check version 1.0.3, packaged=true, offline=true, cero checks requeridos fallidos; UI report ok=true, teardown_complete=true, dom_ok=true, 5 pantallas. La prueba de UI en ese recibo es English; no equivale a aceptación bilingüe EN/ES.

Importante: firma es efímera self-signed de QA en runner desechable, NO publisher signature ni firma válida para distribución. Este MSIX es evidencia de aceptación privada, no instalador que el propietario deba instalar. No publicar ni entregar como release. Seguridad/licencias/Store continúan NO-GO; Qt WebEngine exact source/notice sigue sin resolver, y almacenamiento personal no está cifrado. release_allowed=false; instalación 1.0.2 del propietario intacta.


---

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

# Continuidad — pruebas de cifrado y corrección CI (30 nov. 2026)

Prototipo QA aislado Windows CNG AES-256-GCM + DPAPI CurrentUser: [run 46347183724](https://github.com/kl4ne/meetingsplit/actions/runs/46347183724), 4/4 aprobadas. PR #33, no fusionado; solo valida primitives/tamper, no formato de archivos, recuperación, workspace temporal ni integración. Diseño ampliado en docs/ENCRYPTED_STORAGE_DESIGN_1_0_3.md y docs/WINDOWS_CNG_PROTOTYPE_1_0_3.md.

PR #32 WebGL: CI nuevo cancelado por actualización de rama; el reintento usa helper QA de FFmpeg LGPL fijado por hash, sin compilar ni empaquetar. Run [46347256775](https://github.com/kl4ne/meetingsplit/actions/runs/46347256775) (PR #33) en progreso, run [46347363812](https://github.com/kl4ne/meetingsplit/actions/runs/46347363812) cancelado al actualizar PR #32, nuevo run posterior pendiente. Main Windows CI anterior falló por Chocolatey 503; el workflow main ahora usa qa/prepare_lgpl_ffmpeg_tools.ps1, descarga pinned LGPL FFmpeg y no empaqueta binarios. Run [46347382705](https://github.com/kl4ne/meetingsplit/actions/runs/46347382705) en progreso. MSIX retry [46346779810](https://github.com/kl4ne/meetingsplit/actions/runs/46346779810) en build exact source; ya pasó autocrlf=false, aún no ha llegado al sellado. No declarar entrega hasta verificar artefactos.

SBOM de Python: 66 componentes, cero advisories reportados por pip-audit; alcance no incluye nativos/Chromium, detalle docs/DEPENDENCY_AUDIT_1_0_3.md. release_allowed=false. Instalación 1.0.2 intacta. Próximo: esperar estado terminal de MSIX, main CI y PR #32/#33; fusionar únicamente tras CI verde, mantener prototipo CNG aislado y no migrar datos.

---

# Fase 5 — fallos de CI diagnosticados; reintentos corregidos

Run 46345508880 completó build y prueba real MSIX (MakeAppx, firma temporal, registro, activación, self-check y UI QA 5 pantallas, uninstall SUCCESS) pero falló sellado dos veces por el hash de clave PEM en Windows. Causa probable confirmada por configuración: checkout de Windows normalizó LF a CRLF; el workflow privado owner ya evitaba esto con core.autocrlf=false. Nuevo workflow en qa/msix-1.0.3-retry commit 66f8c43392d7eec889f896aabe86f572af82467f añade esa configuración antes de los tres checkouts y elimina la instalación redundante de Chocolatey. Run 46346779810 en progreso; pasos de checkout y setup correctos, build en curso. Debe verificarse que el sellado/upload termine y se recuperen ambos artefactos.

PR #32: run 46346236427 falló al instalar FFmpeg desde Chocolatey por HTTP 504. Nuevo commit f9739a01958acbfa19286d370541c09bcc4eb89f reemplaza Chocolatey por el script existente scripts/prepare_lgpl_media.ps1, que descarga archivo LGPL fijado por URL, tamaño y SHA-256 y construye PyAV desde fuente. Run 46346796472 en progreso; dependency audit success; Windows job en preparación de build. No fusionar hasta CI verde.

Diseño de almacenamiento cifrado ampliado con restricciones Microsoft verificadas: EFS no funciona en Windows Home; DPAPI CurrentUser protege claves pero depende del perfil/credenciales y requiere recuperación independiente; page-file-backed memory no es un filesystem path para FFmpeg/CTranslate2. Ver docs/ENCRYPTED_STORAGE_DESIGN_1_0_3.md, commit 1a712ed79b08ed78b2d01204176a9ee2d806a9e0. No se implementó cifrado aún.

MASTER_STATUS y qa/release_gate actualizados; gate false. 1.0.2 del propietario intacta; 1.0.3 sigue candidata privada, no release. Próximo: verificar ambos runs; si MSIX cifra y publica artefactos, validar autenticación/digest/recibos. Si PR #32 CI verde, fusionar mitigación acotada. Luego preparar prototipo de cifrado solo tras decidir workspace temporal seguro y recuperación.

---

# Continuidad — diseño de cifrado y CI en curso (30 nov. 2026 UTC)

Documento nuevo `docs/ENCRYPTED_STORAGE_DESIGN_1_0_3.md`, commit `57ff7b02ccb54200b001b575cd16ccb0cf4190c2`. Basado en inspección de fuente: audio/transcripciones/minutas/checkpoints/ZIP, revisiones manuales, sidecars, cola batch y diccionario se guardan actualmente como archivos plaintext; `engine.output.pack_result` crea además copia ZIP plaintext. `desktop.storage` solo valida unidad local, no cifra. El diseño define AES-256-GCM por proyecto, DEK protegido con DPAPI, recuperación, migración atómica y pruebas. Bloqueo técnico que requiere prototipo: la aplicación y FFmpeg/CTranslate2 esperan paths, por lo que un workspace temporal descifrado puede dejar residuos tras crash; no implementar ni declarar compliance hasta resolver esto en Windows Home/Pro con prueba de restos y recuperación. Diseño solamente; no cambió código ni datos.

PR #32: 3 pruebas focalizadas WebGL pasan y dependency-audit verde; job Windows completo sigue en instalación de dependencias, por tanto no fusionar aún. Run 46346236427. MSIX retry 46345508880: build exact source y recibos SUCCESS; empaquetado/registro/activación de app real en curso; aún sin artefactos cifrados. No repetir build ni ejecutar reintentos paralelos. Qt WebEngine source/notices siguen sin resolverse; textos Tokenizers/Cython/FFmpeg incorporados solo en fuente, no en candidato 1.0.3 ya compilado. release_allowed=false; instalación 1.0.2 intacta.

Siguiente: esperar estado terminal de los dos workflows; si MSIX pasa, verificar artefactos sellados; si falla, corregir únicamente la causa observada. Si PR #32 CI completo verde, revisar y fusionar solo el cambio acotado WebGL. Después abordar prototipo de workspace cifrado en rama aislada.

---

# Fase 5 — mitigación WebEngine aprobada en QA focalizada

Run 46346122551, job 141608698099, success: 3 pruebas aprobadas en Windows/Python 3.14.10 (2.78 s). Desactivar WebGL antes de cargar HTML, sin deshabilitar sandbox ni modificar aceleración de transcripción. PR [#32](https://github.com/kl4ne/meetingsplit/pull/32), head 78bf7a82f1eacd7e140f0ca90769437729e1e8cb; CI completo 46346236427 en cola. No fusionar hasta validar CI. No se afirma corrección de CVE ni cumplimiento de licencias. Reintento MSIX 46345508880 sigue activo, sin artefactos. Próximos pasos: verificar resultados terminales de ambos runs, fusionar solo si CI verde y revisar recibos MSIX si disponibles. Qt source/notices, privacidad y seguridad nativa siguen abiertos. release_allowed=false; instalación 1.0.2 intacta.

---

# Fase 5 — textos de licencias faltantes incorporados

Commit 06c3179fdc4bfa33e87898c28062ab842eeb7b8b en main: textos íntegros de Tokenizers 0.23.3 (Apache-2.0), Cython 3.3.2 (Apache-2.0) y FFmpeg LGPLv3 del commit exacto a8029b6528fecbcb5d99b331cfc76e6467b9bc77. Versiones cotejadas con los recibos 1.0.3; sources.json contiene hashes SHA-256 y URLs fijadas por commit. Lectura posterior confirmó igualdad con los textos upstream 3/3. NOTICE raíz de Tokenizers/Cython no localizado en esos commits; atribuciones transitivas, Qt WebEngine/Chromium y revisión legal siguen pendientes. Los textos nuevos están en fuente y no en los candidatos ya compilados; no recompilar solo para este cambio mientras MSIX siga activo. Run 46345508880 continúa en etapa build, sin artefactos. Siguiente: revisar resultado MSIX y resolver provenance/privacidad; release_allowed=false.

---

# Fase 5 — reintento MSIX 1.0.3 con clave de entrega correcta

Nuevo run [46345508880](https://github.com/kl4ne/meetingsplit/actions/runs/46345508880), rama `qa/msix-1.0.3-retry`, commit `91a5a47db76b2ebefd590223f5e3b6a4aecf64c5`. Añadido checkout independiente de `qa/owner-1.0.3`, que contiene la clave pública y el helper de cifrado ya usados en la entrega privada 1.0.3. Checkouts y setup Python completados; build exact source candidate/native receipts en curso. La primera prueba MSIX real ya pasó en run 46344276355; solo falló la localización de la clave en el sellado. No hay nuevo resultado todavía. Mantener release_allowed=false.

---

# Fase 5 — MSIX real 1.0.3: prueba de aplicación aprobada; entrega cifrada pendiente

Run 46344276355, etapa build/recibos SUCCESS; etapa MSIX también SUCCESS: MakeAppx creó el paquete real, certificado temporal de QA firmado y verificado, Appx registrado, activado con identidad de paquete; self-check de la aplicación y UI QA de cinco pantallas pasaron; el paquete se desinstaló. Evidencia literal del runner: “PASS: actual MeetingSplit MSIX signed, registered, activated, self-check and five-screen UI QA passed, then uninstalled.” Esto es aceptación técnica privada en Windows Server 2022, no certificación Store, firma publisher, prueba GPU física ni aceptación legal.

El único fallo fue el paso de sellado: el checkout de la rama de prueba no incluía `qa/owner-103/recipient-public.pem`; el script terminó con “Unexpected owner recipient key”. No se subió MSIX ni recibos y no se publicó ningún binario. La limpieza del runner se completó.

Corregido: la nueva rama `qa/msix-1.0.3-retry` incorpora checkout separado de `qa/owner-1.0.3` para la clave pública y helper de cifrado, commit `91a5a47db76b2ebefd590223f5e3b6a4aecf64c5`. Nuevo run [46345508880](https://github.com/kl4ne/meetingsplit/actions/runs/46345508880) en cola. Es necesario reconstruir el paquete porque el MSIX sin cifrar solo existió en el runner efímero y fue limpiado; el run anterior no conservó el archivo. Revisar nuevo run y validar ambos artefactos cifrados antes de declarar entrega.

Persisten bloqueos independientes: Qt WebEngine 6.12.0.140 carece de source/notice exactos identificados; Store privacy requiere cifrado de datos personales y política URL; licencias y seguridad nativa sin aprobar. `release_allowed=false`; instalación 1.0.2 intacta.

---

# Fase 5 — privacidad Microsoft Store: NO-GO confirmado

Microsoft Store Policies 7.20 (vigente desde 22 oct. 2026), sección 10.5.1/10.5.4, exige política pública para Win32 y cifrado moderno cuando se almacena información personal. MeetingSplit guarda audio, voces, transcripciones y resultados en carpeta local sin cifrado demostrado; la política bilingüe lo revela, pero la divulgación no satisface 10.5.4. Faltan identidad/contacto del editor y URL pública. Documento de evaluación: docs/STORE_PRIVACY_REVIEW_1_0_3.md, commit 6a95db83c522b3d4d059c31ad8eee1ee205fac43. Antes de Store: diseñar cifrado con migración/recuperación y revisar consentimiento de participantes. Exportación manual no transmite por sí misma; API directa futura requiere evaluación de consentimiento. No activar Store ni release.

Run MSIX 46344276355: etapa de build terminó success; la etapa de empaquetado/instalación/activación real sigue in_progress. Aún sin resultado ni artefactos. Continuar revisando; no repetir build. release_allowed=false, 1.0.2 intacta.

---

# Fase 5 — blocker de redistribución Qt WebEngine confirmado

La revisión del recibo 1.0.3 y de fuentes oficiales confirma que PySide6_WebEngine 6.12.0.140 es un pre-release accidental dentro de PySide6 6.12.0. El hilo oficial de Qt está marcado Unsolved; el moderador reconoce que Qt for Python 6.12.0 incluyó WebEngine/PDF prerelease y no identifica el commit exacto. No hay correspondencia de source/Chromium/PDFium ni atribuciones completas verificadas. No se puede aprobar MSIX/distribución pública con ese WebEngine. No sustituirlo por otra versión sin QA.

También faltan avisos Apache-2.0 en el paquete para tokenizers 0.23.3 y Cython 3.3.2; FFmpeg 8.1.3 usa --enable-version3, así que debe incluirse el texto LGPLv3 claramente identificado. Análisis completo en docs/NATIVE_SECURITY_REVIEW_1_0_3.md, commit 1bdf9ae5f7bd43d88a04712d66a6420a039358ac. Esos avisos deberán entrar en un futuro candidato privado, no alteran el binario 1.0.3 ya compilado.

Run MSIX 46344276355 (commit e122ab69574fd772397ca02d413188b199d28e73) sigue in_progress en la etapa Build exact source candidate/native receipts; sin artefactos ni resultado terminal. El flujo se corrigió preventivamente en commit 785a1f725f7a7fa8c8d020c2929b029d5b3a39a8, pero ese run aún usa el commit anterior. No declarar MSIX completado. Próximo: inspeccionar el run actual y, si finaliza, conservar la evidencia; resolver Qt source/notices antes de nuevo candidato. release_allowed=false, instalación 1.0.2 intacta.

---

# Fase 5 — corrección preventiva del flujo de evidencias MSIX

Revisión del workflow activo e122ab69574fd772397ca02d413188b199d28e73 encontró tres fallos concretos: reconciliación no guardada en JSON, MSIX borrado en finally antes de cifrar y variable $msix no inicializada en paso separado. Corregidos en rama qa/msix-1.0.3, commit 785a1f725f7a7fa8c8d020c2929b029d5b3a39a8 [skip ci]; conserva MSIX hasta cifrado, revalida hash antes de cifrar y limpia archivos sin cifrar con always(). Verificación estructural de cambios aprobada, ejecución Windows de corrección pendiente. Run 46344276355 sigue in_progress sobre commit anterior; no se inició otro run ni se modifica ese run. Revisar resultado y logs terminales antes de decidir si es necesario nuevo ensayo; si el anterior pasa instalación/activación, conservar esa evidencia y distinguir fallo de entrega. El ensayo usa una recompilación de la fuente congelada 1.0.3, no garantiza identidad de bytes con el portable anterior. Licencias/seguridad, prueba física, aceptación completa y publicación siguen bloqueadas; release_allowed=false. Instalación 1.0.2 intacta.

---

# Fase 5 — ensayo MSIX de la aplicación real iniciado

Rama aislada `qa/msix-1.0.3`, commit `e122ab69574fd772397ca02d413188b199d28e73`. Workflow [46344276355](https://github.com/kl4ne/meetingsplit/actions/runs/46344276355) ejecutándose en Windows 2022. Reconstruye desde la fuente congelada `d137540b505a21f1820c6fc369df14b5b1123924`, crea manifiesto MSIX de QA con identidad/certificado temporal, instala solo en runner desechable y ejecuta self-check y UI de cinco pantallas; retira paquete/certificado y cifra el MSIX/recibos antes de subirlos. No publica bytes descifrados. Sin resultado todavía; el job sigue en etapa de build/receipts. Si completa, revisar etapa MSIX y artefactos; si falla, corregir solo el error observado, no repetir fases verdes. Identidad y certificado son solo de QA, no publisher/Store. Seguridad y licencias continúan abiertas; release_allowed=false. Instalación 1.0.2 y candidato privado previo no modificados.

Actualización de licencias: Microsoft exige licencia Visual Studio adecuada para redistribuir runtime VC++; path/hash de los tres DLL 14.52.37029 aún por cotejar con VC\\Redist oficial. Ver docs/NATIVE_SECURITY_REVIEW_1_0_3.md, commit 3da4fb17a9b6c8c40c84455aa53eee0069c7ec0a.

---

# Fase 5 — 1.0.3 privada: preflight MSIX del payload exacto aprobado

Build 46340673420; portable autenticado y cotejado con recibo SHA-256 479cfcd2c32dd2890fb372306d15304e4874f13f9dc499f8989e98c74c11ce66. 837/837 archivos verificados, CRC y hashes correctos, 239 nativos; staging independiente conserva todos los bytes y añade únicamente manifest QA 1.0.3.0 y tres imágenes sintéticas. Helper y registro en feature/msix-feasibility: d6bd1057254401f6e05085a842d373708e2bfbce. No se creó, firmó ni instaló MSIX: falta entorno Windows SDK desechable con acceso privado al payload exacto; no subir payload descifrado ni claves a CI público. Próximo: MakeAppx, firma temporal, activación y pruebas de datos en ese entorno. No repetir compilación ni preflight. Seguridad/licencias pendientes, release_allowed=false, 1.0.2 instalada intacta.

---

# Fase 5 — 1.0.3 privada compilada; recibos recuperados y reconciliados

[Run 46340673420](https://github.com/kl4ne/meetingsplit/actions/runs/46340673420), job 141591322381, success; fuente d137540b505a21f1820c6fc369df14b5b1123924, workflow ad6e3a2e58364910a328527e31e5f9399a1e977f. 790 pruebas aprobadas, 2 omitidas; 837 archivos/239 binarios nativos, inventario ZIP coincide con frozen; clean install, self-check, UI EN render/teardown, reinstalación, uninstall y datos externos preservados. No aceptación física GPU, upgrade desde 1.0.2, cancelación interactiva ni firma.

Artefactos cifrados independientes: portable 15342840349, Setup 15342651281, recibos 15342318763. Recibos descargados; SHA-256 exterior f1eea98fb406580498059a6522bfa80cf32c0d67c6975f6de1c33088fdef582e e interior sellado 0f173c7e673ee3e61195a5b8d8a16cd58a7c67935021ce1a35aac11f702f2543 coinciden con Actions. Descifrado autenticado correcto, ZIP CRC correcto, 304 entradas y 169 archivos legales. Independientemente reconciliados 837 archivos, 239 registros nativos (hash/tamaño), 235 coincidencias con inputs, cuatro sin coincidencia: MeetingSplit.exe generado (PE 1.0.3.0) y msvcp140.dll/vcruntime140.dll/vcruntime140_1.dll (PE 14.52.37029.0; origen oficial y redistribución aún por verificar). cuDNN 9.1.0.70, SHA256 c07cc47f2fa4a566593c7af4aa7e57edf09a985a0fddd14cb8d6f456e252af05, coincide exactamente con input CTranslate2 4.6.2. No equivale a derecho de redistribución NVIDIA. Recibo LGPL real incluye FFmpeg shared/version3, x264/x265 deshabilitados, sin flag explícito GPL/nonfree; revisar fuentes/avisos, dependencias y reemplazo. El único aviso identificado específicamente en carpeta PySide6_WebEngine es LicenseRef-Qt-Commercial.txt; no acredita cobertura Chromium. Runtime anterior permanece Python 3.14.10/OpenSSL 3.5.9/SQLite 3.50.4; seguridad y licencias siguen abiertas.

SHA256 del portable declarado por recibo: 479cfcd2c32dd2890fb372306d15304e4874f13f9dc499f8989e98c74c11ce66. Setup: 87797120e0d5b2bcab7d827f15951427315192a0eec9c7350eb0600453345f90. Aún no se descargaron ni cotejaron esos dos binarios fuera del runner. No publicar recibos completos ni claves. El nuevo candidato resuelve la falta de recibos para SU versión, no recupera los originales 1.0.2. Siguiente: preflight MSIX adaptado a 1.0.3 (837/239/4/1), validar portable exacto y preparar ensayo aislado sin publicar ni modificar instalación. Mantener release_allowed=false y actualizador/desarrollo editorial/diarización automática desactivados.

---

# Fase 5 — nuevo candidato privado 1.0.3 en compilación

El propietario confirmó continuar inmediatamente después de solicitar autorización para generar un nuevo candidato privado (eliminó los archivos/recibos locales 1.0.2). Se adoptó 1.0.3 para no confundir bytes/evidencias nuevas con la entrega previa; no publicación. Rama aislada qa/owner-1.0.3, fuente congelada d137540b505a21f1820c6fc369df14b5b1123924 desde main 85f91ebfc2acf16c34999bc26062edaaac680078: cambios de versión sincronizados en 11 archivos; visor de hablantes solo lectura ya integrado; no activación de Community-1, Ollama/editorial/actualizador intactos. Workflow ad6e3a2e58364910a328527e31e5f9399a1e977f, [run 46340673420](https://github.com/kl4ne/meetingsplit/actions/runs/46340673420) observado in_progress. Reutiliza compilación privada aprobada, Python 3.14.10 y corrección estática lxml; prueba regresión, inventario, extracción, self-check, Setup y smoke. Nuevo cifrado autenticado con clave pública independiente; tres artefactos separados (recibos y evidencias legales, portable y Setup) para evitar el límite combinado de descarga. Clave privada generada fuera de GitHub y entregada únicamente al propietario; no solicitarla por chat ni publicar. No hay todavía resultado terminal ni evidencia nueva aprobada; no declarar entrega. Próximo: revisar run, inventario/recibos nuevos y preparar MSIX para ese candidato exacto, sin atribuirlos a 1.0.2. Seguridad nativa y legal pendientes. release_allowed=false, main funcional e instalación 1.0.2 intactos, no tag/release.

---

# Fase 5 — recibos locales eliminados; bloqueo de MSIX

El propietario confirma que eliminó todos los archivos y carpetas anteriores, incluidos los recibos locales de 1.0.2. No volver a solicitarlos ni enviar instrucciones que dependan de ellos. El artefacto original cifrado 15312005778 seguía disponible en la última consulta (827096265 bytes, supera el límite del conector); no se ha recuperado ni descifrado. No reconstruir 1.0.2 para simular evidencia original. La alternativa, si el propietario autoriza expresamente un nuevo candidato privado, será generar evidencia nueva y verificable para esa versión, no atribuirla a la anterior. El ensayo MSIX exacto, revisión nativa y publicación siguen bloqueados; release_allowed=false. Mantener la instalación actual intacta.

---

# Community-1 — ensayo CPU real completado, NO-GO provisional (30 nov. 2026 UTC)

El propietario ejecutó el paquete DESDE CERO en ASUS y aportó el JSON agregado. Modelo revisión 3533c8cf8e369892e6b79ff1bf80f7b0286a54ee; los hashes de modelo/manifiesto, audio y referencia reportados coinciden con el plan fijado. CPU, 120 s audio, carga 8.731 s, RTF 0.605717 (72.686 s inferencia), pico working set 2438111232 bytes (2.271 GiB). DER 8.5771% (5.754875 s omitidos, 0.26925 s falsa alarma, 0 s confusión); 1 hablante detectado de 3 de referencia. Criterios preestablecidos: DER <=20% PASS; RTF <=1 PASS; conteo exacto FAIL; RAM <=2147483648 bytes FAIL. 2/4; provisional_gate_pass=false, legal_clearance=false, release_allowed=false.

Inspección offline de la referencia exacta del ZIP (SHA-256 coincide con el JSON): B 67.471 s, A 2.252 s, D 0.512 s de los 70.235 s-hablante anotados. B representa ~96.1%; un DER bajo no prueba separación multihablante. Sin anotación de hipótesis por turno (omitida deliberadamente del informe), no se puede determinar la causa exacta del fallo de clustering. No rebajar umbrales, imponer el número conocido de hablantes ni repetir inferencia sobre este fixture. El aviso torch std() no demuestra por sí mismo el origen del fallo. La consola imprimió métricas guardadas y posteriormente un error de código de salida vacío; el script consulta ExitCode tras WaitForExit, lo que sugiere un defecto de reporte del launcher, no se conoce el código real. JSON completo y coherente; consola reportó retirada automática de firewall, no verificada independientemente.

Se agota el único intento autorizado por el plan. Conservar visor/sidecar de solo lectura, no activar inferencia en producción. Cerrar esta evaluación como NO-GO; cualquier evaluación distinta necesitaría justificación, autorización y una referencia independiente con varios hablantes sustantivos, no ajustar este caso. No solicitar nueva prueba al propietario, no nuevo ZIP, versión, instalador, merge de código ni publicación. Fase 5 sigue pendiente de recibos privados originales y ensayo MSIX autorizado. Instalación 1.0.2 intacta; Ollama opcional. No se sube el JSON privado íntegro, pesos, credenciales o rutas locales.

---

# ACCIONES VIGENTES — 30 nov. 2026 UTC

La versión privada de referencia sigue siendo 1.0.2; la instalación del propietario no se modifica. La evaluación editorial de Ollama continúa pausada/NO-GO. La evaluación acotada de diarización Community-1 sí fue reactivada expresamente y ya tiene un paquete completo, verificado y reproducible.

1. **Community-1 (única acción pendiente de hardware):** ejecutar una sola vez el `Probar_Community1.cmd` del ZIP completo validado, en el ASUS y con el modelo local de revisión `3533c8c`. El paquete ya pasó CRC, 16 hashes internos, compilación de seis módulos Python y CI/PowerShell Windows 5.1. Entregar únicamente `resultado-community1.json` (o el log stderr si falla). No repetir QA sintética, no reconstruir ni mezclar ZIP, no enviar token, pesos, audio o transcripción. Hasta revisar ese JSON no afirmar DER, RTF, RAM ni precisión.
2. **Fase 5 / recibos 1.0.2:** el ensayo MSIX privado está autorizado, pero sigue bloqueado por la disponibilidad de los recibos originales `native-inventory.json`, `native-provenance.json`, `native-reconciliation.json`, `portable-receipt.json`, `installer-qa.json` y hashes/avisos legales. Recibirlos por canal privado; no reconstruir la versión para recuperarlos ni modificar la instalación actual.
3. **Aceptación física restante:** solo pruebas específicas no cubiertas por evidencia existente, sobre el candidato exacto y en entorno controlado; no repetir la CI verde ni la compilación privada para generar evidencia equivalente.
4. **Distribución pública y actualizador:** bloqueados por revisión cualificada de licencias/seguridad nativa, política de privacidad/consentimiento, firma/identidad y autorización explícita. `release_allowed=false` permanece obligatorio.

El visor de hablantes integrado es solo de lectura y no ejecuta el modelo. La evaluación Community-1 no autoriza integración automática, nombres de personas, publicación, compra, instalador ni cambio de versión. Si no hay un resultado local o recibos nuevos, no fabricar tareas ni cambios para aparentar avance.

---

# Próximas acciones — cierre de 1.0.2 privada, 29 nov. 2026

La versión 1.0.2 está entregada, probada satisfactoriamente por el propietario y consolidada en main. CI privada, PR #30 y postmerge aprobadas. Guía y comparación nativa documentadas. No repetir CI ni reconstruir el paquete para generar más evidencia equivalente.

## Pendientes con dependencia concreta
1. Recibos existentes: el propietario puede aportar únicamente native-inventory.json, native-provenance.json, native-reconciliation.json, portable-receipt.json, installer-qa.json y recibos SHA256/legales ya extraídos, por canal privado. No grabaciones, transcripciones, claves ni archivos de reunión. Artefacto cifrado supera el límite de descarga del conector; revisar cuatro binarios sin coincidencia, cuDNN, Qt/Chromium/FFmpeg y avisos. Revisión cualificada sigue necesaria.
2. Validación física específica: si el propietario la autoriza, usar la 1.0.2 ya instalada, registrar hardware/modelo, duración, tiempo, CPU/GPU y casos de cancelación/reanudación, edición, reproducción, Word/PDF y lotes. No repetir casos ya documentados ni arriesgar datos originales.
3. Actualización desde 1.0.1 y cancelación de Setup: solo entorno Windows desechable con paquetes exactos, preservando datos. Reinstalación de misma versión ya aprobada; no ejecutar en la máquina del propietario sin consentimiento.
4. Alcance futuro: API directa, diarización y calidad editorial de Ollama requieren decisión expresa. Mantenerlas pausadas. Actualizador operativo, firma/confianza de producción y distribución pública requieren autorización y controles independientes.

El cierre de ingeniería autónomo de este candidato consiste en preservar fuente, evidencias, guía, límites y respaldo. Un mensaje repetido de «continúa» no autoriza acciones bloqueadas. Si no hay tarea concreta no bloqueada, informar al propietario en lugar de crear cambios artificiales. release_allowed=false.

---

# Fase 5 — 1.0.2 probada por el propietario (29 nov. 2026)

El propietario confirmó que acaba de probar MeetingSplit 1.0.2 y que le funciona todo muy bien. Se registra como valoración positiva de uso privado, no como aceptación formal de cada función: no detalló equipo, archivos, duración, GPU, pruebas individuales ni hashes. Preservar este candidato y respaldo 1.0.1; no repetir compilación ni modificar funcionalidades sin necesidad. Próximo trabajo, si se solicita: revisar recibos privados y documentar pruebas pendientes específicas. Mantener Ollama editorial/diarización pausados, actualizador deshabilitado, firma y revisión cualificada pendientes y release_allowed=false.
Fuente ab3f9169a245af1d70050d79583104a9d1807aee; CI 46264198481 success, 729 aprobadas y 2 omitidas; registro docs/RELEASE_1_0_2_PRIVATE.md. Main conserva numeración 1.0.1; ningún nuevo paquete o publicación.

---

# Continuación vigente — compilación privada 1.0.2 en curso (29 nov. 2026)

Propietario autorizó 1.0.2 privada. Fuente congelada ab3f9169a245af1d70050d79583104a9d1807aee, workflow bcf7fcc7152220d597ba81b9b5f19ad0c6472738, [CI 46264198481](https://github.com/kl4ne/meetingsplit/actions/runs/46264198481) en curso; verificación de fuente/versión/gate aprobada. Ver [registro 1.0.2 privado](docs/RELEASE_1_0_2_PRIVATE.md). Entrega cifrada únicamente; nueva clave privada fuera del repo. Siguiente: verificar resultado terminal, inspeccionar recibos/hashes y aceptar candidato en entorno aislado; no instalar en ASUS hasta aceptación. Main conserva 1.0.1; release_allowed=false, actualizador deshabilitado. No publicación.

---

# Continuación vigente — decisión del candidato privado (29 nov. 2026)

PR #29 integrado, CI 46244006568: 729 pruebas aprobadas, 2 omitidas, 17 navegador y auditoría aprobada. El procedimiento histórico de entrega cifrada se revisó en docs/FINAL_PREFLIGHT_CHECKPOINT.md. No se autoriza reutilizar parches 1.0.1 ni el CI público para empaquetar. Próxima decisión explícita del propietario: versión propuesta 1.0.2 y autorización de compilación privada; después fijar fuente, sincronizar versión, validar y conservar 1.0.1. Los recibos privados anteriores siguen inaccesibles y la revisión cualificada permanece pendiente. Actualizaciones deshabilitadas y release_allowed=false.

---

# Continuación vigente — fase 5, 29 de noviembre de 2026

La revisión de los logs de la 1.0.1 privada confirmó el DLL cuDNN y la lista exacta de recibos cifrados. Ver [matriz de seguridad nativa](docs/NATIVE_SECURITY_REVIEW_1_0_1.md), commit b1fcae4cec18a24902ec698c05e8687ae52b6f37. El [alcance de aceptación del próximo candidato](docs/FINAL_PREFLIGHT_CHECKPOINT.md), commit 73d42f611d3443cf6aa5e8866d88ec9ac4d32e8b, está preparado. El CI de PR #19 y postmerge Windows sigue aprobado; no repetir pruebas de fuentes sin cambios relevantes.

Siguiente tarea: recuperar privadamente los recibos existentes, empezando por native-inventory.json y native-provenance.json, y reconciliar los cuatro binarios sin coincidencia. El artefacto 15287940607 sigue cifrado; no solicitar claves, no descargar binarios para repetir trabajo. La versión y autorización de nueva compilación deben decidirse con el propietario antes de generar un candidato. Mantener pausas, 1.0.1 instalada y release_allowed=false.

---

# Siguiente acción después de la integración del PR #19

La 1.0.1 [entregada en privado](docs/RELEASE_1_0_1.md) está instalada. Para continuar las fases de la versión, usa [HANDOFF.md](HANDOFF.md) y parte de la integración de fuentes `e8c1fd89b1febce34266eb114af3abf49cb5f82a`.

| Área | Evidencia disponible | Trabajo pendiente |
| --- | --- | --- |
| Fuentes y regresión | [PR #19](https://github.com/kl4ne/meetingsplit/pull/19) y [CI #46238841173](https://github.com/kl4ne/meetingsplit/actions/runs/46238841173) aprobada | Reutilizar estas ejecuciones para esta fuente. Repetir solo cuando cambie código relevante o haya un fallo documentado. |
| Revisión nativa | [Matriz 1.0.1](docs/NATIVE_SECURITY_REVIEW_1_0_1.md) y [preflight](docs/FINAL_PREFLIGHT_CHECKPOINT.md) | Contrastar los recibos privados existentes del paquete exacto cuando estén accesibles. Resolver Qt/Chromium, FFmpeg/PyAV, cuDNN, los DLL sin origen coincidente y los avisos y fuentes aplicables. La revisión de licencias y de seguridad nativa requiere evidencia del paquete y revisión cualificada. |
| Candidato congelado | QA de la 1.0.1 privada y comprobaciones de fuentes posteriores | Para un siguiente candidato privado autorizado, fijar versión, commit y hashes. Validar instalación limpia, actualización, cancelación, desinstalación y preservación de datos en Windows aislado. Verificar interfaz EN/ES, reproducción y documentos, manejo de interrupciones, CPU/GPU, voz real y carga larga en ASUS. Registrar el alcance de cada resultado. |
| Actualización firmada | [Registro técnico](docs/SIGNED_UPDATE_CHECKPOINT.md) y [ensayo de Authenticode](https://github.com/kl4ne/meetingsplit/actions/runs/46238895280) | Antes de habilitar el canal, resolver identidad instalada verificable, resistencia al retroceso del estado, política de firma y revocación y validación positiva con un instalador firmado. |
| Distribución pública | `qa/release_gate.json` con `release_allowed=false` | Requiere aprobación del propietario y evidencia de todos los controles de publicación. |

Mantén el alcance privado de audio y transcripción. La aceptación editorial de Ollama y la diarización siguen pausadas. Los planes inferiores conservan el historial.

---

# Estado vigente — 1.0.1

Consultar el [registro 1.0.1](docs/RELEASE_1_0_1.md). No hay tarea editorial activa ni publicación de binarios aprobada. Los pasos de abajo son criterios pendientes de distribución general o registros históricos; no impiden integrar el código fuente 1.0.1.

---

## Next action after successful pinned main tests-only CI

1. Assemble exact Qt WebEngine/Chromium and bundled cuDNN third-party
   notices/source/redistribution proofs. Qualified review is needed;
   SHA-256 inventories alone do not clear this gate.
2. Perform Windows interactive installer cancellation, optional CUDA/Ollama
   download interruption/resume and full-disk cases against the exact
   consolidated candidate (prior mocks do not prove full UI behavior).
3. Validate the final consolidated GPU/Whisper + Ollama minute workflow on
   the actual ASUS, then re-check all five views at +2 font scale EN/ES.
4. Keep signed-publisher/SmartScreen work separate and avoid exposing
   verified private identity without the user's permission.
5. Do not increment the version, publish artifacts as a Release, or enable
   `qa/release_gate.json` until all are verified.

## Remaining acceptance work after pinned media consolidation

1. Finalize LGPL/Qt WebEngine/Chromium source notices and corresponding
   source/build instructions for exact frozen binaries; record third-party
   legal review, not merely SHA-256 checks.
2. Run isolated interactive cancellation and real CUDA/Ollama optional
   setup failure/retry test matrix; preserve external user data.
3. Verify the final combined GPU + Ollama setup and real EN/ES meeting
   accuracy on ASUS (the CI runner has no NVIDIA driver).
4. Consider Authenticode signing, publisher identity privacy and
   Microsoft SmartScreen separately.
5. The user forbids partial versions: keep `qa/release_gate.json`
   blocked and do not release a new public installer before all gates pass.

## Remaining technical gates after successful LGPL media package QA

1. Finish isolated authentic v0.8.5->0.8.6 Windows upgrade run
   #39596746344; audit any failure against real logs.
2. Repeat a **single** consolidated QA build using the pinned dated BtbN
   archive SHA-256 `453a30a501...` and verify its frozen PyAV and audio
   exports. Only then consider moving the reviewed LGPL build code into main.
3. Complete Qt/Chromium/FFmpeg LGPLv3 third-party source and notice
   obligations, and any remaining native-vulnerability review.
4. Verify live optional CUDA/Ollama wizard cancellation/retry/disk-full
   on Windows, and real ASUS natural-meeting GPU/minutes acceptance.
5. No public Release, new version or user installation request until all
   release requirements are confirmed.

## Next required engineering actions after LGPL experiment

1. Inspect QA Windows run #39595255314:
   https://github.com/kl4ne/meetingsplit/actions/runs/39595255314
   Check PyInstaller, frozen audio/Qt, install/uninstall and final artifacts.
2. If successful, download `lgpl-media-receipt.json` and native inventory;
   verify no bundled x264/x265, LGPL FFmpeg flags and actual MP3/M4A/WAV
   export/transcription. Pin downloaded LGPL FFmpeg archive digest.
3. Run the staged authentic prior-installer upgrade test with old Actions
   artifact #12315582489 and current QA installer in a **separate** throwaway
   Windows runner, without repackaging unrelated dependencies.
4. Resolve LGPL attribution/source/Qt WebEngine native notices and test
   interactive optional-component failures. Only after hardware and legal
   acceptance can the release gate ever be changed to true.
5. Preserve existing 0.8.6 and no public user install/release during QA.

## Next pre-release engineering tasks — after consolidated QA

1. **Highest priority:** address confirmed GPL-enabled FFmpeg 9.0.2 CLI
   and PyAV-supplied x264/x265 DLL licensing. Prefer investigating a
   pinned LGPL-only FFmpeg distribution and compatible PyAV-native build,
   or supplying corresponding sources/notices/build scripts with legal review.
2. Implement/verify actual 0.8.5 upgrade path and cancellable Windows
   installer interactions in a disposable Windows environment.
3. Execute optional CUDA/Ollama real-download and retry matrix plus resource
   checks, without affecting the user's installed version.
4. Re-run consolidated QA **only after** material changes. Do not deliver or
   publish the QA binary as a release; keep 0.8.6 and release gate blocked.
5. Link to evidence: `docs/QA_CONSOLIDATED_2026-10-21.md`,
   Actions #39592132218, report artifact #12342368926.

# Next acceptance gate — before definitive MeetingSplit installer

1. Preserve `release_allowed=false` and version 0.8.6. No more ordinary CI builds
   for this checkpoint; tests-only CI #39590849581 already passed (75 / 2 skipped).
2. When the consolidated **development QA package** is explicitly arranged, inspect
   `build/native-inventory.json` and exact `ffmpeg-build.txt` flags. Collect
   corresponding native sources/build receipts and copyright notices for Qt/
   Chromium, FFmpeg CLI, PyAV FFmpeg libs, CTranslate2 and remaining bundled DLLs.
3. On disposable Windows installations test clean install, real upgrade from
   0.8.5, interactive cancellation, uninstall/data preservation, and optional
   CUDA/Ollama network interruption, reattempt, occupied port and full disk.
   Current isolated unit tests do not prove a Windows wizard passed these.
4. Evaluate natural Spanish/English/code-switch meetings, 1-3 hour memory/thermal
   stability and the final combined GPU/Ollama installer on the ASUS.
5. Only after release gate evidence is reviewed may a definitive installer/
   public Release be considered. Keep Integrity Business Filings untouched.

## Optional Ollama setup failure-state regression

- Source now records `status=complete`, `cancelled`, or `failed`
  instead of leaving an interrupted download stuck at `testing`.
- Three isolated tests cover failed download, cancellation, and successful
  reuse of an existing model. No real model download or installer has run.
- These tests must pass on the next tests-only Windows CI before QA packaging.
- Public release remains blocked; version stays 0.8.6.

## Pre-installer actions (new checkpoint)

1. Run the Windows **tests-only** workflow once, without `package_for_qa`,
   to validate new optional-component failure simulations; do not create another installer.
2. On a future *explicitly authorized* consolidated QA package build, collect
   `build/native-inventory.json` and reconcile its SHA-256 entries with
   Qt, FFmpeg CLI, PyAV native FFmpeg, Chromium and CTranslate2 notices.
3. Continue the paused clean/upgrade/cancel/uninstall and optional download/
   retry/disk-full acceptance matrix using isolated test environments only.
4. Keep `qa/release_gate.json` closed; no new app version or user download until
   legal review, native dependency evidence and final installer QA pass.

# CURRENT next actions — 2026-10-21 — no new version/delivery

Keep 0.8.6; continue main/checkpoints. Do not publish Release, deliver a new build,
ask user to install anything, or touch kl4ne/integrity-business-filings. Historical
delivery steps below are superseded by this section and the user's release hold.

1. Frozen ASUS CUDA speech and Ollama EN/ES generation now passed; see current
   MASTER_STATUS for exact timings and EXE hash. Independent updated generic-prompt
   example also passed (Priya/Marco/$200, 128.42 s). Keep separate thinking-field
   handling and truncation rejection. Do not reuse stale JSON as new evidence.
2. 71-test full local regression passed, zero skips; latest focused batch 32 passed.
   Repeat affected checks after new changes only. Preserve enlarged five-screen
   EN/ES UI, PayPal and plain author credit. Frozen five-screen load also passed.
3. Save local verified changes before considering another CI build. Installer
   packaging now requires an explicit workflow_dispatch QA input; commit markers
   no longer build installers. Cancel superseded runs automatically. Do not spend
   Actions minutes repeating checks that can run locally. Compilation is not acceptance.
4. Final consolidated package still needs installer acceptance after the current
   packaging hooks, prompt/legal updates and EN/ES installer text. Evaluate wizard
   with internal test data: CPU recovery, existing instance, occupied port, cancel/retry,
   disk full, clean/upgrade/cancel/uninstall. Preserve the user's working installation.
5. Finish docs/THIRD_PARTY_REVIEW.md requirements, exact Qt/FFmpeg/PyAV inventory,
   original notices and corresponding-source obligations. Python-only audit is clean;
   native security/license review is still open.
6. One-hour synthetic CUDA/medium pipeline passed in 339.3 s (7 clips, 622 segments,
   SRT/ZIP). Short actual missing-library CPU fallback also passed EN/ES. Remaining:
   final consolidated installer, natural-meeting accuracy, three-hour/resource/thermal evaluation.
7. Update checkpoints/gate only with observed evidence. release_allowed stays false
   until every required item is prepared and evaluated.

Anti-timeout: long operations asynchronous; bounded tool calls/progress; inspect
errors before retry; persist checkpoints. Do not upload recordings/tokens/credentials.

---
## Historical next actions (superseded)

## MeetingSplit v0.8.6 — Ready for ASUS visual acceptance
1. Successful Windows workflow: https://github.com/kl4ne/meetingsplit/actions/runs/39537216562
2. Download artifact `MeetingSplit-v0.8.6-Windows-build-unvalidated-on-user-hardware` (artifact ID 12317478170). Contains `MeetingSplit_Setup_v0.8.6.exe` and portable `MeetingSplit-v0.8.6-Windows-portable.zip`.
3. Prefer portable to check enlarged typography on ASUS. Review EN and ES on Home, Import, Settings, Processing, Results; check no clipping; no need to re-run 11-min transcription just to validate typography.
4. Leave CPU splitting/transcription and D: disk storage untouched. Later: NVIDIA CUDA setup to resolve `cublas64_12.dll` if user approves, validate performance separately.
5. App is still unvalidated for public Release; do not claim SmartScreen is removed or that GPU support is ready.
6. Integrity Business Filings remains untouched.

## NEXT: v0.8.6 accessibility/layout validation
- Keep D: storage support and CPU fallback stable (user verified six completed transcripts in ~11 minutes).
- Confirm GitHub Actions v0.8.6 Windows compilation, then test user perception of +2-step fonts on ASUS in all five screens and EN/ES.
- Only after typography approval, address optional RTX 4070 CUDA acceleration separately; do not conflate successful CPU fallback with CUDA repair.

## v0.8.6 next
1. Validate 5 independent pages in EN/ES at 1366×768, 1440×900 and 1920×1080 with larger typography.
2. Run engine tests and Windows CI, verify updated installer artifact.
3. Ask user to validate legibility on ASUS before pursuing CUDA speed-up. CPU fallback in v0.8.5 WORKS, D: ACCEPTED.

# MeetingSplit v0.8.5 — Next action

1. Publish and validate v0.8.5 on GitHub Actions. Stop on CI errors; do not claim completed installer before artifact upload.
2. Run portable build on ASUS: D: choose local folder (USB J: must remain rejected); compare time to previous release. C: root local remains fallback.
3. Confirm button displays PROCESSING and timer immediately after click.
4. Try short consented 2–5 minute transcription. GPU without CUDA should switch to CPU small and eventually complete. Check manifest actual_model. CPU may take minutes; do not assume freeze from unchanged percentage alone.
5. If D: still fails, retrieve only hardware bus info (no audio/path details) to add safe explicit verification; do not disable local-drive security.
6. Further optimize GPU library distribution and code signing after CPU acceptance.

# MeetingSplit — NEXT_ACTION v0.8.5

1. Monitor Windows GitHub Actions for v0.8.5; fix build if CI fails.
2. Download the v0.8.5 private-run artifact (not a production Release), prefer a short test with the portable version on ASUS before reinstalling.
3. Verify `D:` internal is accepted, removable `J:` remains blocked, and C: cloud folders are declined with a useful explanation; use local AppData or C:\MeetingSplit for non-synced output.
4. Run a consented 2–5 minute transcription. With missing CUDA 12/cuDNN 9, it should choose CPU rather than abort; verify `manifest.json` field `device` and warnings.
5. If GPU acceleration is desired, plan a legal, compatible NVIDIA runtime installation/bundling and repeat RTX 4070 test; do not copy random DLLs from the web.
6. Audit binary dependencies/licensing/SmartScreen before official Release.
7. Integrity Business Filings remains untouched.
