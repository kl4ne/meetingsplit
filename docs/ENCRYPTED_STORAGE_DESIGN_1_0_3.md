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

## Corrección del diagnóstico (30 Nov 2026)

Actual log for [46362103011](https://github.com/kl4ne/meetingsplit/actions/runs/46362103011), job 141659357657: pinned FFmpeg preparation succeeded. The Python script failed on `ModuleNotFoundError: No module named 'qa'` before TTS or model execution; no JSON artifact. Earlier HTTP 429 explanation is incorrect and superseded. Use module invocation from the repository root, preflight `--help`, and one focused run on `fix/encrypted-inference-module-entry`. No downloader change, production integration, or release approval.

# MeetingSplit — encrypted personal-data storage design (technical gate)

Status: design only. No encryption feature is implemented by this document; no existing data is migrated, rewritten or deleted. Store/public release remains blocked.

## 1. Verified current data flow

The Windows UI asks the owner to select an internal local folder. `desktop.storage.validate_local_folder` blocks cloud-synced roots, network paths and removable/unknown buses. The selected root is remembered in QSettings.

The recording selected by the user remains at its original path; `engine.job._validate` resolves and reads it. MeetingSplit creates a per-meeting `MeetingSplit-...` folder beneath the selected root and writes:
- audio clips / optional improved audio and reviewed listening copies;
- per-part JSON checkpoints, full transcript TXT/SRT/JSON, minute/report/evidence files;
- `manifest.json`, progress and resume metadata, and `RESULTADOS_COMPLETOS.zip`;
- manual transcript revisions, document exports and immutable speaker sidecars.

Other personal-data locations include:
- `DICCIONARIO_PERSONAL.json` at the selected root;
- batch queue ledgers and source paths under `MeetingSplitQueue-...`;
- component/model install receipts and CUDA/Ollama validation reports;
- optional component/model downloads under the selected data root.

The ZIP is an additional plaintext copy: `engine.output.pack_result` copies selected output files into a stored ZIP. The transcript editor, history, playback, speaker sidecar, audio review and document export read the same ordinary filesystem paths. The current app uses atomic plaintext writes in `engine.job._write_text/_write_json`.

## 2. Security objectives

1. Encrypt audio-derived personal data at rest using authenticated modern cryptography.
2. Bind encrypted data to the Windows user/device without storing a raw key.
3. Support recovery and migration without silent loss.
4. Preserve the original transcript/audio evidence and SHA-256 integrity model.
5. Never place plaintext in cloud folders, public CI artifacts, logs or crash reports.
6. Make backup/export behavior explicit; exports intentionally chosen by the user remain plaintext unless the user selects encrypted export.
7. Fail closed if the key is unavailable or an authentication tag fails. Never overwrite an unreadable vault with an empty project.
8. Keep optional models/components outside the personal-data vault unless a separate threat assessment requires protecting them.

## 3. Candidate cryptographic envelope (subject to Windows feasibility proof)

- Generate a fresh 256-bit data-encryption key (DEK) per meeting/project using the OS CSPRNG.
- Encrypt files with AES-256-GCM using unique 96-bit nonces; bind schema, project ID, normalized relative path, file size and chunk index as AAD. Large media must use a reviewed chunked-AEAD format with independent nonces and an authenticated final manifest; never reuse a nonce under one DEK.
- Wrap the DEK with Windows DPAPI CurrentUser and application/project entropy. DPAPI protects the key at rest; it is not itself file encryption.
- Provide an owner-controlled recovery key/passphrase protected with a memory-hard KDF (Argon2id if its Windows native provenance can be cleared; otherwise a reviewed Scrypt/PBKDF2-HMAC-SHA-256 profile with explicit work factor). Recovery material must be displayed once, verified by re-entry and never transmitted.
- Version the envelope and KDF parameters. Keep old envelopes readable during a migration window; use atomic temp + fsync + replace and verified rollback.

## 4. Critical unresolved engineering issue: transient plaintext

The current pipeline and PySide/FFmpeg/CTranslate2 APIs expect ordinary filesystem paths. Decrypting a whole meeting into a temporary folder would leave plaintext on disk during use and may leave remnants after power loss or process crash. A temp folder ACL alone is not encryption; DPAPI key wrapping alone does not encrypt files.

Before implementation, prototype and threat-test a Windows-only transient workspace:
- evaluate encrypted NTFS/EFS workspace availability and recovery behavior across supported Windows editions; do not assume EFS exists on Home;
- evaluate a memory-backed workspace for temporary audio and media intermediates, with bounded RAM and disk-spill disabled;
- identify every API that requires a path and whether it can safely consume a stream/pipe;
- prove cleanup after normal exit, forced termination, crash and low disk/RAM conditions.

If a secure transient workspace cannot be guaranteed on the supported Windows editions, do not claim full at-rest protection or Store compliance. Offer only an explicitly labeled encrypted archive export as a limited feature; it is not equivalent to encrypting the live working data.

## 5. Migration and recovery requirements

- New users: initialize encrypted project storage before the first recording; verify restore before accepting the vault.
- Existing plaintext users: explicit opt-in migration with a full verified backup, free-space preflight, per-file hash comparison, journaled progress, resume, and rollback. Never auto-convert or delete plaintext after a failed verification.
- Recovery: test on a clean Windows account/device with the recovery material; verify all files and hashes before exposing the restored project.
- Export: label plaintext exports and ZIPs; provide encrypted export separately with recipient/key handling.
- Uninstall: state exactly what encrypted vaults, keys and optional models remain; do not silently delete user data.

## 6. Required implementation gates

A. Windows cryptographic primitive and envelope review, nonce/chunk format tests, tamper/truncation/reorder tests, and independent review.
B. Transient workspace proof on supported Windows editions, including crash/power-loss residue inspection.
C. Integration inventory for history, batch queues, playback, manual revisions, sidecars, reviewed audio, document exports, ZIP, recovery and uninstall.
D. Migration/recovery acceptance with interrupted migration and corrupted backup.
E. Privacy policy updated to actual behavior; owner supplies legal publisher identity, contact and HTTPS URL; qualified legal review of recording consent and participant rights.
F. Rebuild a new private candidate and repeat the relevant Windows regression, storage, installer and security checks. Never retrofit evidence onto an earlier binary.

## 7. Explicit non-goals

This design does not activate direct AI/API uploads, telemetry, automatic diarization or Ollama changes. It does not encrypt the user's original source recording outside MeetingSplit's selected storage folder. It does not authorize a Microsoft Store submission or public release.

## References in current source

- `desktop/storage.py`: local-folder validation and data-root selection.
- `desktop/main.py`: selected output root in QSettings and UI access.
- `engine/job.py`: project folder, plaintext writes, audio/transcript checkpoints and resume.
- `engine/output.py`: plaintext ZIP packaging.
- `engine/meeting_history.py`: plaintext manifest reads.
- `engine/transcript_editor.py`, `engine/speaker_sidecar.py`, `engine/audio_review.py`, `engine/document_export.py`: direct project-file access.
- `engine/custom_dictionary.py`, `engine/batch_processing.py`: root-level personal data/ledgers.



## 8. Verified Windows platform constraints (30 Nov 2026)

- EFS is not a universal fallback. Microsoft documents that Windows Home, Home Premium, Starter and ARM editions do not support EFS file encryption, even where the status API may return FILE_ENCRYPTABLE. Therefore an EFS-only transient workspace would exclude supported consumer PCs and must not be assumed available. Source: https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-fileencryptionstatusa
- DPAPI CurrentUser is suitable for wrapping a per-project key, not encrypting the project files by itself. Microsoft states that the same user credentials and usually the same computer are required; deletion of the user profile or reimaging can make protected data unrecoverable. A separate tested recovery path is mandatory. Sources: https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata and https://learn.microsoft.com/en-us/windows/uwp/security/data-protection
- Windows Device Encryption may be available on eligible Home devices and BitLocker Drive Encryption on Pro/Enterprise/Education, but it protects volumes, not a portable MeetingSplit vault. It is a possible additional safeguard for the transient working volume, not a replacement for application-level authenticated encryption. Source: https://support.microsoft.com/en-us/windows/security/encryption/device-encryption-in-windows
- Page-file-backed memory sections are not permanently written to disk, according to Microsoft, but they are memory mappings, not ordinary filesystem paths. They cannot be handed directly to current path-based FFmpeg/CTranslate2 APIs without a new adapter or filesystem driver. Source: https://learn.microsoft.com/en-us/windows-hardware/drivers/kernel/file-backed-and-page-file-backed-sections

Decision: do not build a solution that silently assumes EFS or BitLocker availability. A Windows feasibility prototype must detect the actual edition and encryption state of the selected volume, test crash/power-loss residue, and fail closed where the chosen protection cannot be guaranteed. DPAPI-protected DEKs need an independent recovery option and clean-account/device restore test before migration is considered safe.


## 9. Primitive prototype result (30 Nov 2026)

The QA-only branch `feature/windows-cng-storage-prototype` implements a small CNG AES-256-GCM and DPAPI CurrentUser probe; [focused Windows run 46347183724](https://github.com/kl4ne/meetingsplit/actions/runs/46347183724) passed 4 tests. Details: [WINDOWS_CNG_PROTOTYPE_1_0_3.md](WINDOWS_CNG_PROTOTYPE_1_0_3.md), PR #33. This validates only the Windows primitives and tamper rejection. It is not a production file format, does not yet implement chunked file encryption, a recovery key, a secure transient workspace, or application integration. Do not use it to migrate or encrypt user data.



## 10. QA-only encryption milestones merged into main (30 Nov 2026)

- PR #33 merged: Windows CNG AES-256-GCM and DPAPI CurrentUser primitive probe. Focused run 46347183724: 4 passed. No production integration.
- PR #34 merged: v1 authenticated chunked container, one DEK per container, DPAPI wrapping, per-chunk nonce counter, AAD binding, final authenticated SHA-256 manifest. Full PR CI 46349705789 passed; focused run 46349700402: 20 passed. This implementation is bounded to 64 MiB and operates on in-memory bytes only; it writes no files.
- PR #35 merged: read-only BitLocker/Device Encryption volume-status probe via Win32_EncryptableVolume. Focused run 46349908085: 11 passed. GitHub Windows Server 2022 runner C: was fully decrypted, protection off, method none. Microsoft documents that the WMI methods require administrator privileges. Therefore an unelevated desktop app may only get `unknown`; never treat that as protected and do not silently elevate/change the volume.

These results validate primitives, a bounded memory container and status detection only. They do not encrypt MeetingSplit files, provide a portable recovery key, protect temporary files, migrate existing plaintext, or satisfy Store privacy.

## 11. Next proof: streaming encrypted media to FFmpeg pipes

Branch `feature/streaming-encrypted-audio-pipeline`, commit `598cfe7fbcbd4ca650b175366381509c3c3506bc`, run [46350730840](https://github.com/kl4ne/meetingsplit/actions/runs/46350730840) in progress. It prototypes a v2 unknown-length chunked container and feeds authenticated plaintext chunks directly to FFmpeg stdin; ffprobe/ffmpeg output is captured through pipes. This is intended to avoid path-based temporary plaintext, but must pass authentication/teardown tests and later be evaluated against Faster-Whisper and the full MeetingSplit pipeline. It is not merged or integrated yet.



## 12. Streaming media proof merged — FFmpeg stdin/stdout works without plaintext temp paths

PR #36 merged after full Windows CI [46351090668](https://github.com/kl4ne/meetingsplit/actions/runs/46351090668) passed. Focused Windows run [46351072480](https://github.com/kl4ne/meetingsplit/actions/runs/46351072480): 16 passed. The QA-only v2 container supports unknown-length streams, authenticates each chunk, and verifies a final count/size/SHA-256 manifest. Real pinned LGPL FFmpeg and ffprobe read decrypted WAV bytes from stdin (`pipe:0`); FFmpeg emitted decoded PCM through stdout (`pipe:1`). No plaintext intermediate file was created in this proof.

Important contract: authenticated chunks may be consumed by the downstream process before the final manifest is verified. If any later chunk/footer verification fails, the caller must terminate the process and discard every downstream output; never commit partial results. The prototype does not yet use Faster-Whisper, MeetingSplit's real audio timeline, clip export, playback, checkpoints, ZIP packaging, or the complete job runner. It is not production integration or Store approval.

Next engineering proof: decode pipe output into the float32 16 kHz NumPy array accepted by Faster-Whisper 1.2.1, then test cancellation/failure cleanup and only afterward map the real pipeline's path-based calls. Secure recovery, atomic encrypted publication, metadata confidentiality and whole-app migration remain open.


## 13. Failure-safe encrypted pipe supervisor QA (30 Nov 2026)

The isolated QA supervisor in `qa/verified_audio_pipe.py` drains stdout/stderr concurrently, enforces a 64 MiB in-memory input/output bound and a maximum 120-second deadline, observes cancellation, and returns decoded PCM only after the encrypted stream footer authenticates and the direct child exits successfully. It suppresses child stderr contents and does not write plaintext temporary files.

Windows run [46353063954](https://github.com/kl4ne/meetingsplit/actions/runs/46353063954) passed **5/5 in 1.08 seconds** on Windows Server 2022 / Python 3.14.10. Pinned LGPL FFmpeg/ffprobe decoded a synthetic mono 16 kHz WAV through stdin/stdout pipes; PCM bytes matched exactly and the float32 adapter returned a finite array of shape `(16000,)`. Tampered footer, output limit, nonzero exit, timeout, cancellation and stderr backpressure controls passed.

PR #38 merged into main as `2dde27a6183fae3b594b1b45aae26ffbb223e6d5`. Full PR CI [46359483740](https://github.com/kl4ne/meetingsplit/actions/runs/46359483740) passed 832 tests / 17 skipped, browser UI 17 passed, and dependency audit found zero known vulnerabilities. Post-merge main CI [46360152967](https://github.com/kl4ne/meetingsplit/actions/runs/46360152967) is in progress.

This remains QA-only and does not execute Faster-Whisper inference. It does not promise RAM/pagefile zeroization, kill arbitrary descendant processes, create a secure transient workspace, implement recovery, atomically publish encrypted files, migrate existing plaintext or integrate with the production job pipeline. Keep `qa/release_gate.json` false. Next gate: confirm post-merge CI, then one bounded synthetic model-inference proof before mapping production path dependencies.

## 14. Actual Faster-Whisper inference proof queued (30 Nov 2026)

PR [#39](https://github.com/kl4ne/meetingsplit/pull/39) adds a single synthetic English TTS sample generated in a Windows memory stream, then encrypted in memory, authenticated/decrypted into FFmpeg pipes, converted to float32 NumPy and passed to actual Faster-Whisper 1.2.1 tiny CPU/int8 inference. Model revision and `model.bin` SHA-256 are pinned; only a JSON report is uploaded. PR CI [46361334550](https://github.com/kl4ne/meetingsplit/actions/runs/46361334550) is in progress. The inference workflow runs after merge only when main Windows CI succeeds and the merge commit message contains `[encrypted-inference-qa]`. This is not production integration or release acceptance.

## 15. Inference workflow blocked before model execution (30 Nov 2026)

The post-merge inference workflow [46362103011](https://github.com/kl4ne/meetingsplit/actions/runs/46362103011) failed while downloading the pinned FFmpeg archive: GitHub release asset returned HTTP 429. The pinned archive hash and version were not changed; the run did not reach TTS generation or model inference and produced no JSON report. Fix the downloader with bounded curl retries for 429/5xx and cache the verified archive by its expected SHA-256, then run one new proof. This is an infrastructure download failure, not a Faster-Whisper result.