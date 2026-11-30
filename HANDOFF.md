# Continuidad — aceptación física NVIDIA del portable protegido 1.0.3 — 30 nov. 2026

Propietario descargó y ejecutó verificador local: receipts, portable y setup autenticados/descifrados correctamente. Ejecutó portable exacto en ASUS desde carpeta extraída, prueba --protected-gpu-qa en D:\Voice Files\MeetingSplit-Protected-QA-103 con copia de Componentes y Modelos, sin copiar reuniones. Resultado JSON aportado por propietario: ok=true, version=1.0.3, packaged=true, synthetic_only=true, exe_sha256=de3b21ab834e82768f92d5390d1830582e672331749cddb1361ec72dab6ff728, device=NVIDIA GPU, stage=complete, cancelled_after_window=1, resumed_windows=[2], checkpoint_preserved=true, source_unchanged=true, resumed_without_original_path=true, seconds=45.057, release_gate_changed=false. Evidencia física de prueba sintética frozen protegida; no CPU fallback. No equivale a aceptación de voz humana bilingüe, carga larga, reproducción física, Ollama ni aprobación productiva. Setup no ejecutado por propietario; 1.0.2 intacta. No reconstruir ni repetir esta prueba. Siguiente: pruebas restantes del candidato exacto y decisión de instalación privada; mantener release_allowed=false, Qt/firma/Store pendientes.

---

# Continuidad — compilación privada 1.0.3 protegida SUCCESS — 30 nov. 2026

[Run 46475089072](https://github.com/kl4ne/meetingsplit/actions/runs/46475089072), job 142046973892, workflow abd3562350d21dc4b87dcbce4ee044cfc8f200bb y fuente ed9684b31697baec6648f17b9e5904c7e0d039d6: todos los pasos completed/success. Log verificado: 1080 pruebas aprobadas, 2 omitidas; 886 archivos del ZIP iguales al inventario frozen; self-check, Setup, smoke de instalación/reinstalación/desinstalación en runner desechable, reconciliación nativa, sellado y limpieza aprobados. Artefactos no expirados: Setup 15405951570 (SHA256 ZIP externo a9e7f040a515d0b7dba7b0cb8c623be13f411f8c260a01d133a92d904897d6a4), portable 15405457625 (046b6768f21a7ffc3152892d296104263a8e2ce38c3ef47225bbdb036b57b217), recibos 15406756158 (0ab70faad0b83579fff5029bcdb846c77d0665c32d4e7d799c96b59639b9e04f). Solo existencia, digest reportado y logs verificados; no descarga ni descifrado independiente de esta entrega. Siguiente: propietario conserva clave privada fuera de GitHub; verificar entrega y ejecutar QA NVIDIA en ASUS con raíz aislada y candidato portable exacto, sin reemplazar 1.0.2. No repetir compilación. Firma/Qt/Store y los 15 gates de producción siguen abiertos, release_allowed=false.

---

# Continuidad — compilación privada 1.0.3 protegida autorizada y en curso — 30 nov. 2026

El propietario autorizó explícitamente la compilación privada 1.0.3 para pruebas en ASUS, sin reemplazar 1.0.2. PR #68 fusionado en main 20d9f2a7f93c48ae1becdd3b795fc2580286696f después de CI 46469061342 Windows y auditoría SUCCESS; los 15 gates permanecen false. Rama aislada qa/owner-1.0.3-protected; fuente congelada ed9684b31697baec6648f17b9e5904c7e0d039d6 desde ese main, sincronización de versión en diez archivos únicamente. Workflow abd3562350d21dc4b87dcbce4ee044cfc8f200bb; [run privado de QA 46475089072](https://github.com/kl4ne/meetingsplit/actions/runs/46475089072) observado in_progress. Reutiliza procedimiento previo de compilación Windows y entrega cifrada con clave pública fijada del propietario (checkout exacto ad6e3a2e58364910a328527e31e5f9399a1e977f); no solicita ni publica clave privada. Repositorio público, solo se autorizan artefactos sellados de propietario, nunca bytes descifrados. Pinned LGPL FFmpeg/PyAV, tests del candidato, inventario/provenance, self-check, Setup y smoke en runner desechable, sellado separado de portable/Setup/recibos y limpieza de outputs sin cifrar. No se ha verificado resultado terminal ni existe entrega confirmada. Próximo: consultar run, si éxito verificar logs y artefactos cifrados, si falla corregir exclusivamente causa demostrada; no repetir build en paralelo. Después prueba física NVIDIA con comando --protected-gpu-qa en raíz aislada; no instalar sobre 1.0.2, no publicar, no MSIX nuevo salvo autorización separada. Firma, Qt y requisitos Store abiertos. release_allowed=false; main 1.0.2 intacta.

---

# Continuidad — QA NVIDIA integrada y revisión de distribución vigente — 30 nov. 2026

PR #67 fusionado en ac4be0ab662493cbabccbc3af44d933f1b9e7649 tras [CI 46468699671](https://github.com/kl4ne/meetingsplit/actions/runs/46468699671) Windows y auditoría SUCCESS. No equivale a una prueba NVIDIA física. PR #68 [CI 46469061342](https://github.com/kl4ne/meetingsplit/actions/runs/46469061342): Windows in_progress; auditoría SUCCESS; no fusionar hasta verde. Revisión actualizada de Qt/nativos y privacidad Store en docs/NATIVE_SECURITY_REVIEW_1_0_3.md y docs/STORE_PRIVACY_REVIEW_1_0_3.md. PyPI mantiene 6.12.0.140; existe snapshot 6.12.1.140 del 27 nov., no versión estable verificada ni resolución de fuente/notices. No cambiar dependencias ni publicar.

Siguiente: confirmar #68; solicitar autorización explícita de nuevo candidato privado 1.0.3 aislado, sin instalar sobre 1.0.2. Con autorización, congelar fuente exacta, sincronizar versión en rama privada, compilar mediante procedimiento privado, verificar EXE y ejecutar QA NVIDIA en ASUS. No repetir CPU sintético ya aprobado ni reabrir Ollama/diarización. Los requisitos de distribución/Store, firma, privacidad y activación productiva siguen abiertos; release_allowed=false. No se inició compilación ni se alteró instalación.

---

# Continuidad — preflight privado y 15 gates obligatorios — 30 nov. 2026

PR #67 [CI 46468699671](https://github.com/kl4ne/meetingsplit/actions/runs/46468699671): auditoría SUCCESS, Windows in_progress (engine). No fusionar antes de verde.

[PR #68](https://github.com/kl4ne/meetingsplit/pull/68), rama fix/complete-release-gates, head 004e344b7952f70f30bfad3dd7675ec70945b1a9, [CI 46469061342](https://github.com/kl4ne/meetingsplit/actions/runs/46469061342) in_progress. Hallazgo: check_release_gate.py exigía 10 nombres de los 15 del JSON; los cinco nuevos podían omitirse. Corregido allowlist MANDATORY y regresión explícita. Todos los flags permanecen false. Checklist docs/PRIVATE_1_0_3_PREFLIGHT.md: fuente main 1.0.2, no reutilizar MSIX anterior como evidencia del nuevo motor, sincronizar 1.0.3 únicamente en rama privada aprobada, inventario, hash y self-check del EXE, pruebas exactas y NVIDIA físico. Pendiente autorización explícita de nueva compilación privada; no construir ni publicar por orden genérica de continuar. Próximo: verificar/fusionar #67/#68 si verdes, cerrar evidencia y revisar bloqueo Qt/nativos; pedir autorización puntual cuando no quede tarea independiente segura. No reabrir Ollama/diarización. 1.0.2 intacta; release_allowed=false.

---

# Continuidad — CPU protegido aprobado; QA frozen/NVIDIA preparada — 30 nov. 2026

PR #66 fusionado en main 8f0561cf03e51ea52c441de7d243e1a72f8de8c1; [CI 46467694921](https://github.com/kl4ne/meetingsplit/actions/runs/46467694921) Windows y auditoría SUCCESS. [QA real 46467560101](https://github.com/kl4ne/meetingsplit/actions/runs/46467560101) SUCCESS; log verificado: CPU Tiny, 12.5 s, canceló después de ventana 1, reanudó solamente ventana 2 sin ruta original, checkpoint y hash de fuente preservados, 19/31 archivos ciphertext, cero archivos residuales en TEMP dedicado. Artefacto 15402880328, reporte confirmado por log; no repetir. No implica ausencia forense de residuos ni GPU.

[PR #67](https://github.com/kl4ne/meetingsplit/pull/67), rama qa/protected-frozen-gpu, head 2f298070a36a7b7c4c259fec7a4ff7f774636940: comando frozen-only --protected-gpu-qa, raíz aislada, TTS sintético generado internamente, medium cache offline, GPU obligatorio y CPU fallback rechazado, cancelación/reanudación, recibo del SHA del EXE y conteos sin texto; dos pruebas nuevas. CI pendiente. Próximo: verificar CI #67, fusionar si verde, revisar requisitos de build privado y gates. Se requiere candidato privado nuevo autorizado y hardware NVIDIA físico; no empaquetar en CI público ni instalar sobre 1.0.2. Fuente main aún indica 1.0.2; sincronizar 1.0.3 solo para candidato aprobado. Ollama protegido sigue excluido. release_allowed=false.

---

# Continuidad — dispatcher fusionado, prueba real de cancelación/residuos en curso — 30 nov. 2026

PR #64 fusionado en main c26ed9c2dcceeaeebebeeb3391c3e7524c1e8c74; CI 46466412742 Windows y auditoría SUCCESS. PR #65 fusionado en 41d4781ec217743e08c12eec347137b4d11a967a; CI 46466961495 Windows y auditoría SUCCESS. No repetir.

[PR #66](https://github.com/kl4ne/meetingsplit/pull/66), rama qa/protected-dispatch-residue, head 96f2deec92b5d5e50190826b799071c58405650f, [CI 46467694921](https://github.com/kl4ne/meetingsplit/actions/runs/46467694921) in_progress. [QA real 46467560101](https://github.com/kl4ne/meetingsplit/actions/runs/46467560101) in_progress, SHA 19b7d32b4869f1579986c32ac3c551ea90b75ffe (solo documentación posterior). Tiny CPU fijado, TTS 65 s sintético, dispatcher real, cancelación tras ventana 1, mover fuente sintética, reanudar solo ventana 2, verificar hash y residuos de raíz protegida y TEMP/TMP dedicado. Se eliminó probe protegido con archivos temporales de diagnóstico y lista PCM acumulada, progreso filtrado. Próximo: verificar ambos runs y reporte, corregir únicamente fallos demostrados, no repetir sin cambio. Después frozen/NVIDIA y cierre de gates. No es prueba forense, pagefile/dumps, trazado de archivos transitorios, producción ni GPU. 1.0.2 intacta; release_allowed=false.

---

# Continuidad — dispatcher protegido conectado en PR #65 — 30 nov. 2026

PR #62 fusionado en main 1550575e6b2cb654a3198a8629517bdf41f12796; CI 46465745895 Windows y auditoría SUCCESS. PR #63 fusionado en main 9b79a276e122bc26747a3989169c7c5bced48767; CI 46465952100 Windows y auditoría SUCCESS. PR #64 [CI 46466412742](https://github.com/kl4ne/meetingsplit/actions/runs/46466412742): auditoría SUCCESS; Windows in_progress (browser UI). No repetir.

[PR #65](https://github.com/kl4ne/meetingsplit/pull/65), rama feature/protected-qa-dispatcher, head a17abf53f16d32783bcda00a27fe9ab75a998e67, [CI 46466961495](https://github.com/kl4ne/meetingsplit/actions/runs/46466961495) in_progress. Dispatcher de creación/reanudación de cola por gate nativo QA, allowlist de parámetros, raíz/cache/FFmpeg nativos, señal de resultados separada y errores protegidos genéricos. Cuatro pruebas nuevas (runner simulado), sin controles públicos ni fallback legacy/Ollama. Próximo: verificar y fusionar #64/#65, prueba del dispatcher real en Windows con entrada sintética y análisis de residuos/cancelación, frozen/NVIDIA y cierre de gates. No afirmar ejecución real del nuevo dispatcher ni ausencia de residuos. No ampliar alcance histórico; conservar 1.0.2 instalada y release_allowed=false.

---

# Continuidad — archivo histórico cifrado sin reinferencia en PR #64 — 30 nov. 2026

PR #62 [46465745895](https://github.com/kl4ne/meetingsplit/actions/runs/46465745895): auditoría SUCCESS, Windows in_progress (browser). PR #63 [46465952100](https://github.com/kl4ne/meetingsplit/actions/runs/46465952100): auditoría SUCCESS, Windows in_progress (engine). No fusionar hasta verde ni relanzar.

[PR #64](https://github.com/kl4ne/meetingsplit/pull/64), rama feature/legacy-meeting-archive, head df9a5a103bfb911f1b7ef258c67455e27f5eb64e, [CI 46466412742](https://github.com/kl4ne/meetingsplit/actions/runs/46466412742) in_progress. Archivo portable separado de reunión histórica completada, copia explícita con escritores detenidos, archivos regulares de carpeta seleccionada, slots opacos e inventario autenticado, streaming y publicación sin overwrite. Tres tests sintéticos nuevos, no inferencia. Originales no modificados y permanecen plaintext; no migración activa de checkpoints/colas, ni restauración/exportación UI de este archivo, ni integración al backup de raíz. No afirmar que recibos históricos son los de inferencia protegida. Siguiente: verificar/fusionar #62–64, priorizar dispatcher protegido, validación residuos y frozen/NVIDIA; no ampliar archivo histórico a costa de ruta crítica. Mantener 1.0.2 intacta y release_allowed=false.

---

# Continuidad — perfil fusionado; recuperación de raíz y migración de diccionario en PR — 30 nov. 2026

PR #61 fusionado en main 1dae3f52874783394ab568087cd4a0377a2a43c9; [CI 46464978824](https://github.com/kl4ne/meetingsplit/actions/runs/46464978824) Windows y auditoría SUCCESS. PR #62 [recuperación coordinada](https://github.com/kl4ne/meetingsplit/pull/62), rama feature/portable-root-recovery, head d9466bfe6810576cfcac70b810e0977e1b50494d; tres pruebas nuevas y CI pendiente. PR #63 [migración diccionario](https://github.com/kl4ne/meetingsplit/pull/63), rama feature/legacy-dictionary-migration, head 4821d27e86d3eb5bae56738d136b0693d3eb38e0; copia explícita de diccionario legado con hash, CAS, preservación de cola y fuente, sin overwrite; tres pruebas Windows nuevas, CI pendiente. Las reuniones y colas históricas NO están migradas: sus planes/recibos no equivalen a los protegidos. Siguiente: verificar ambos PR, después definir migración histórica sin reejecutar ni inventar recibos, dispatcher protegido, residuos y frozen/NVIDIA. Sin reabrir Ollama/diarización, 1.0.2 instalada intacta, release_allowed=false.

---

# Continuidad — reunión fusionada y recuperación coordinada de raíz preparada — 30 nov. 2026

PR #60 fusionado en main 5179173190ec2cd91dedfabb954164a709240c29; [CI 46464416360](https://github.com/kl4ne/meetingsplit/actions/runs/46464416360) Windows y auditoría SUCCESS. PR #61 [CI 46464978824](https://github.com/kl4ne/meetingsplit/actions/runs/46464978824): auditoría SUCCESS, Windows todavía in_progress al consultar; no fusionar hasta verde.

Rama feature/portable-root-recovery, checkpoint d9466bfe6810576cfcac70b810e0977e1b50494d: coordinador de backup/restore de raíz protegida, perfil y todas las reuniones admitidas, inventario raíz autenticado, control de generaciones, staging cifrado y publicación sin overwrite. Tres tests nuevos escritos; no ejecutados aún. Dependencia directa del módulo del PR #61; rama creada desde main con #60 fusionado. Próximo: verificar/merge #61, abrir PR de esta rama contra main (GitHub merge incluirá dependencia), CI; después migración no destructiva y dispatcher protegido, residuos y frozen/NVIDIA. No incluye archivos legacy ni grabaciones todavía no admitidas, no restaura sobre datos existentes, requiere escritores detenidos. No afirmar aceptación de producción ni cross-account; no reabrir Ollama ni diarización. 1.0.2 intacta, release_allowed=false.

---

# Continuidad — recuperación del perfil y cola en PR #61 — 30 nov. 2026

PR #60 [CI 46464416360](https://github.com/kl4ne/meetingsplit/actions/runs/46464416360): auditoría SUCCESS; Windows aún in_progress (browser UI); no fusionar hasta verde. [PR #61](https://github.com/kl4ne/meetingsplit/pull/61), rama feature/portable-profile-recovery, head c03dc43ab3ca5399bb0b2e20d645c3972bb8b9c8: snapshot cifrado del diccionario y cola completa con recibos de metadata y PCM por reunión admitida; rechaza cola activa, reuniones completas ausentes, duplicados y referencias inconsistentes; restore autorizado sin overwrite tras restaurar reuniones coincidentes. Cuatro tests Windows nuevos; CI aún no visible. No confundir con backup atómico de raíz ni recuperación de grabaciones aún no admitidas (requieren fuente original), reubicación, migración legacy, GUI o cruce de cuenta. Siguiente: verificar PR #60/#61; coordinar recuperación de raíz en staging, migración no destructiva y dispatcher, residuos y frozen/NVIDIA. Sin reabrir IA/diarización; 1.0.2 intacta, release_allowed=false.

---

# Continuidad — recovery de diccionario/media fusionado; reunión integral en PR — 30 nov. 2026

PR #58 fusionado en main 321ab75e27de7300a2e9b5e27b16063b5744632d; CI [46463076144](https://github.com/kl4ne/meetingsplit/actions/runs/46463076144) Windows y auditoría SUCCESS. PR #59 fusionado en c97cc0d84340663b54d6c76a3d0993fb51540fa1; CI [46463714697](https://github.com/kl4ne/meetingsplit/actions/runs/46463714697) Windows y auditoría SUCCESS. No repetir pruebas sin cambios.

[PR #60](https://github.com/kl4ne/meetingsplit/pull/60), rama feature/portable-meeting-recovery, head 34141a9cae82adcde78f6be7a4c7c717aca6abbc. Snapshot de una reunión bajo lock de generación; metadata y media original/PCM, inventario autenticado, staging cifrado, restore sin sobrescritura; tres tests sintéticos nuevos sin inferencia ni FFmpeg. CI pendiente; no fusionar hasta verde. No full-profile/queue ni migración real, GUI, cruce de cuenta de esta integración o aceptación frozen. Siguiente: revisar CI #60, luego coherencia de perfil/cola y migración no destructiva, dispatcher y residuos/frozen/NVIDIA. Sin ampliar alcance, sin reabrir IA/diarización. 1.0.2 instalada intacta, release_allowed=false.

---

# Continuidad — recuperación portable de media en PR — 30 nov. 2026

PR #58 (diccionario) [46463076144](https://github.com/kl4ne/meetingsplit/actions/runs/46463076144): dependency-audit SUCCESS; Windows aún in_progress al verificar, no fusionar hasta verde. PR #59 [streaming recovery](https://github.com/kl4ne/meetingsplit/pull/59), rama feature/portable-stream-recovery, head 1a49e2dcf61cb4ec43363b93c9d2f998518b0631. Reutiliza framing AES-GCM autenticado con formato DPAPI MSVLT002 conservado y portable MSREC002 separado, HKDF-SHA256 con salt aleatorio por archivo, transferencia acotada a 256 MiB/archivo, ciphertext-only staging, verificación independiente y publicación sin overwrite. Cuatro pruebas Windows nuevas; CI aún no visible. No fusionar antes de CI completo. No backup integral ni pruebas de escala/cruce de cuenta en esta integración. Próximo: verificar ambos PR; integrar snapshot coordinado de metadata+media+perfil, restore de directorio y migración no destructiva; después dispatcher, residuos y frozen/NVIDIA. 1.0.2 intacta; release_allowed=false; sin reabrir Ollama ni diarización.

---

# Continuidad — exclusión IA fusionada, recuperación de diccionario en PR — 30 nov. 2026

PR #57 fusionado en main af30529e7629a458fecd8ba240e6e84232be3f3b. [CI 46462267080](https://github.com/kl4ne/meetingsplit/actions/runs/46462267080) Windows y dependency-audit completed/success; no repetir. Ollama opcional legado intacto, modo protegido continúa sin IA.

[PR #58](https://github.com/kl4ne/meetingsplit/pull/58), rama feature/encrypted-dictionary-recovery, head 6ecc51fea3efe578539b4f2a3b7179488834b675: envelope portable probado adaptado a engine Windows CNG; backup de reglas cifradas y restore con autorización, validación previa, staging cifrado, publicación sin sobrescribir y cinco tests nuevos. CI pendiente; no fusionar hasta verde. Alcance limitado al diccionario, no full profile, audio ni exportación a archivo; no recuperación cruzada de la integración ni migración real probada. Siguiente: recuperación streaming de media y snapshots coordinados, dispatcher protegido y migración no destructiva, residuos, frozen/NVIDIA y gates. No reabrir IA/diarización. 1.0.2 intacta, release_allowed=false.

---

# Continuidad — exclusión de IA protegida, PR #57 — 30 nov. 2026

[PR #57](https://github.com/kl4ne/meetingsplit/pull/57), rama fix/protected-ai-admission, head 96317b257e7e78ab12e71121e68f5f0afc97baec. Validación de opciones de transcripción antes de acceder al vault; siete regresiones de rechazo de configuración de IA/legacy y retry de minutas sobre vault. CI aún no visible al consultar el SHA. No fusionar sin verificar CI. Ollama legado opcional intacto; no se certificó privacidad del proceso Ollama ni se habilita en modo protegido. Decisión para evitar retrasos: conservar exclusión segura y no reabrir experimentos editoriales; continuar trabajo independiente de dispatcher cifrado y recuperación/migración no destructiva usando QA existente. Después residuos y aceptación frozen/NVIDIA, licencias y firma. Ver docs/PROTECTED_AI_BOUNDARY.md en PR #57. 1.0.2 intacta; release_allowed=false.

---

# Continuidad vigente — PR #56 fusionado, ruta crítica de 1.0.3 — 30 nov. 2026

Verificado directamente en GitHub: [PR #56](https://github.com/kl4ne/meetingsplit/pull/56) merged, HEAD de fuente main `15d309e52e9284270848b22cc5213788d95e1d69`; [CI PR 46383814336](https://github.com/kl4ne/meetingsplit/actions/runs/46383814336) completado SUCCESS tanto Windows (engine/integración, versión, browser) como dependency-audit. QA focalizado 46383396381 completado SUCCESS (6 passed/6 skipped según registro previo). No repetir estas pruebas sin cambio. Post-merge de #56 no verificado por este conector (consulta por SHA filtra ejecuciones PR). Historial/editor nativo cifrado integrado solo QA, no dispatcher público.

Auditoría estática inicial de `engine/ollama.py` a esa fuente: rutas HTTP fijadas a loopback, sin proxy/redirect en request_json; chat mantiene mensajes/respuesta en memoria del cliente, pero reutiliza un servicio externo de configuración desconocida (LocalService, líneas 173–205), hereda variables de entorno y guarda stdout/stderr en Componentes/ollama-server.log; stream_json/request_json propagan texto de error externo (53/118); setup escribe recibos y smoke report (247–294). El contexto queda cargado temporalmente (keep_alive 2m). No se ha demostrado que los prompts se escriban en disco ni que no lo hagan. No reutilizar servicio externo ni enviar grabaciones reales en QA protegido. Mantener Ollama desactivado en modo protegido; preservar código y modo legado opcional, sin reabrir experimento editorial NO-GO.

Ruta crítica, en orden: (1) revisar límites de Ollama con servicio aislado, entorno/errores/logs controlados y sentinel sintético, o mantener exclusión fail-closed hasta demostrar seguridad; (2) integrar dispatcher cifrado y backup/restore/migración no destructiva con el vault de producción (prototipos de #46 ya aprobados); (3) probar residuos en crash/cancelación, cache, staging y exportaciones, incluida política de retención; (4) aceptación end-to-end del ejecutable frozen Windows, reanudación, carga larga, NVIDIA/ASUS y audio físico; (5) reconciliar los 15 requisitos de qa/release_gate.json, revisión de licencias/nativos/Qt WebEngine, política de privacidad y firma antes de cualquier distribución. No instalar ni publicar MSIX QA anterior; 1.0.2 del propietario intacta, 1.0.3 privada QA, release_allowed=false. Las cinco fases no están certificadas; diarización y calidad editorial de Ollama siguen pausadas, no repetir. No se cambió código ni ejecutó inferencia en esta verificación.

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

# Fase 5 — mitigación WebEngine y alternativas verificadas

Consulta 29 nov. Eastern: PyPI todavía lista únicamente PySide6-WebEngine 6.12.0.140 (https://pypi.org/project/PySide6-WebEngine/); hilo Qt 165231 sigue Unsolved y no identifica fuente exacta. Qt 6.11.3 tiene fuente oficial, pero el aviso Qt de 26 nov. CVE-2026-111497 (Brotli, CVSS 9.2) incluye 6.11.3 entre afectados y recomienda parche o WebEngine 6.140.0 final; los avisos de 25/26 nov. distinguen otras correcciones. No degradar ni migrar a PyQt GPL ni asumir que el prerelease actual contiene fixes del release final. Referencias https://www.qt.io/blog/security-advisory-cve-2026-111497-qt-webengine y https://www.qt.io/blog/security-advisory-chrome-153-0-8010-48-webengine. El código de UI no usa WebGL en los archivos revisados. Aplicada mitigación recomendada por Qt en rama aislada feature/webengine-local-hardening, commit 78bf7a82f1eacd7e140f0ca90769437729e1e8cb: desactiva WebGL de la página antes de cargar HTML, sin alterar sandbox ni GPU de transcripción. Tres pruebas específicas, incluyendo atributo Qt real; [run 46346122551](https://github.com/kl4ne/meetingsplit/actions/runs/46346122551) queued. No fusionar sin validar; mitigación no corrige vulnerabilidades ni cierra licencias. MSIX retry 46345508880 aún in_progress. release_allowed=false, 1.0.2 intacta.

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

# Fase 5 — aplicabilidad y compatibilidad de runtime revisadas (30 nov. 2026 UTC)

Registro 989d6c01642d3f90d5141e47af255e795dbf95e7 en docs/NATIVE_SECURITY_REVIEW_1_0_2.md. Inspección de fuente congelada 1.0.2: no se identificaron rutas directas QUIC/DANE/CMS ni SQL de aplicación en el alcance revisado; dependencias nativas e indirectas pendientes. CPython 3.14.10 sigue siendo la última versión oficial 3.14 listada y sus pins Windows son OpenSSL 3.5.9 y SQLite 3.50.4.0. No se verificó una actualización oficial compatible con ambas correcciones. Conservar runtime, no sustituir DLL ni migrar ABI sin QA. Próximo: recuperar recibos originales y avanzar ensayo MSIX autorizado; si no están accesibles, informar bloqueo y no repetir pruebas. release_allowed=false, 1.0.2 intacta.

---

# Fase 5 — revisión de avisos de seguridad nativa (29 nov. 2026 Eastern)

Revisión de versiones exactas de 1.0.2 y avisos upstream registrada en [NATIVE_SECURITY_REVIEW_1_0_2.md](docs/NATIVE_SECURITY_REVIEW_1_0_2.md), commit 026e338319281b4c41c7bcb97736b2e87ff447b6. OpenSSL 3.5.9 y SQLite 3.50.4 tienen avisos de versiones posteriores; falta determinar aplicabilidad real y una actualización Windows compatible. No confundir versión afectada con vulnerabilidad explotable en MeetingSplit. Búsqueda de recibos originales en archivos accesibles sin resultados; MSIX sigue bloqueado. Próximo: revisar uso de bibliotecas y viabilidad de runtime corregido; no recompilar, repetir CI, alterar instalación 1.0.2 ni abrir release gate. Respuestas al propietario mínimas; avances concretos, con evidencia y bloqueos.

---

# Community-1 — ensayo CPU real completado, NO-GO provisional (30 nov. 2026 UTC)

El propietario ejecutó el paquete DESDE CERO en ASUS y aportó el JSON agregado. Modelo revisión 3533c8cf8e369892e6b79ff1bf80f7b0286a54ee; los hashes de modelo/manifiesto, audio y referencia reportados coinciden con el plan fijado. CPU, 120 s audio, carga 8.731 s, RTF 0.605717 (72.686 s inferencia), pico working set 2438111232 bytes (2.271 GiB). DER 8.5771% (5.754875 s omitidos, 0.26925 s falsa alarma, 0 s confusión); 1 hablante detectado de 3 de referencia. Criterios preestablecidos: DER <=20% PASS; RTF <=1 PASS; conteo exacto FAIL; RAM <=2147483648 bytes FAIL. 2/4; provisional_gate_pass=false, legal_clearance=false, release_allowed=false.

Inspección offline de la referencia exacta del ZIP (SHA-256 coincide con el JSON): B 67.471 s, A 2.252 s, D 0.512 s de los 70.235 s-hablante anotados. B representa ~96.1%; un DER bajo no prueba separación multihablante. Sin anotación de hipótesis por turno (omitida deliberadamente del informe), no se puede determinar la causa exacta del fallo de clustering. No rebajar umbrales, imponer el número conocido de hablantes ni repetir inferencia sobre este fixture. El aviso torch std() no demuestra por sí mismo el origen del fallo. La consola imprimió métricas guardadas y posteriormente un error de código de salida vacío; el script consulta ExitCode tras WaitForExit, lo que sugiere un defecto de reporte del launcher, no se conoce el código real. JSON completo y coherente; consola reportó retirada automática de firewall, no verificada independientemente.

Se agota el único intento autorizado por el plan. Conservar visor/sidecar de solo lectura, no activar inferencia en producción. Cerrar esta evaluación como NO-GO; cualquier evaluación distinta necesitaría justificación, autorización y una referencia independiente con varios hablantes sustantivos, no ajustar este caso. No solicitar nueva prueba al propietario, no nuevo ZIP, versión, instalador, merge de código ni publicación. Fase 5 sigue pendiente de recibos privados originales y ensayo MSIX autorizado. Instalación 1.0.2 intacta; Ollama opcional. No se sube el JSON privado íntegro, pesos, credenciales o rutas locales.

---

# Community-1 — preparación desde cero solicitada por el propietario

El propietario informa que eliminó todas las carpetas, pesos y entornos QA anteriores. El paquete anterior se detuvo al solicitar una carpeta con config.yaml; no se registraron reglas QA y no hubo inferencia. Se entrega un ZIP autónomo nuevo, MeetingSplit_Community1_DESDE_CERO.zip (18 archivos, SHA-256 b5b30610d1edee6b2ed78cb821a389d03dd29790ada0a848bc51b57e56aa49cf), derivado del paquete QA verificado: descarga los cinco archivos oficiales de revisión 3533c8c mediante token de lectura introducido localmente sin guardarlo, valida los hashes originales, prepara Python 3.13 x64 aislado con el lock existente y ejecuta el mismo ensayo CPU. No selecciona ni busca carpetas anteriores. Guarda el estado propio en QA_LOCAL y permite reintentar el mismo CMD. CRC, 17 hashes internos, compilación de los siete módulos Python y cinco pruebas sintéticas de descarga/redirección/digest comprobadas localmente; el nuevo PowerShell y la descarga autenticada real no se han ejecutado en Windows ni se declara éxito de inferencia. No enviar credenciales, pesos o grabaciones. Próxima evidencia: resultado-community1.json bajo QA_LOCAL. Preservar 1.0.2 y release_allowed=false. No se cambió código de producción.

---

# CHECKPOINT VIGENTE — 30 nov. 2026 UTC — Community-1 bundle verificado

La rama solicitada `fix/minutes-editorial-diagnostics` conserva PR #7 abierto en borrador y su propio HANDOFF remite a esta continuidad de `main`. No reabrir la reparación editorial: su aceptación sigue NO-GO. Main actual antes de este checkpoint: `84391a0d2f892a84a000e65f8c6ebf711e1d504f` (documentación posterior al merge).

- PR #31 se integró en `fe0a98738c512f9831d3888ae7c3a24123dc9383`. CI completo del PR: 790 pruebas Windows aprobadas, 2 omitidas, 17 pruebas browser y auditoría de dependencias aprobadas. Post-merge main run [46335622215](https://github.com/kl4ne/meetingsplit/actions/runs/46335622215) terminó `success`; el job de auditoría no se repitió en el push porque se ejecuta en PR.
- El visor de hablantes solo lee sidecars ya validados. No ejecuta inferencia, no cambia la transcripción, no modifica ZIP ni activa modelos.
- El paquete QA completo Community-1 está en la rama aislada `feature/speaker-community1-evaluation`, workflow [46331678851](https://github.com/kl4ne/meetingsplit/actions/runs/46331678851), artefacto **15338620780**. SHA-256 exterior: `74eda9f64def25ca3eacf05d944437f3fe95a2f2ee8a0b82d6eaa159c9d3f601`; SHA-256 del ZIP interior: `74a4a7e9935a5438708e0403c77671dfa6112d184c5bb1c367a20006dede00be`.
- Verificación independiente del ZIP: CRC limpio, 17 archivos, 16/16 hashes del manifiesto, seis módulos Python compilados, `qa/__init__.py` presente y docstring de línea 30 corregido. La compilación/inspección no equivale a inferencia ni a precisión.

**Siguiente paso bloqueado por hardware local:** una única ejecución CPU Community-1 en el ASUS del propietario con el paquete completo y el modelo local ya verificado; resultado requerido `resultado-community1.json`. No lanzar otro experimento, no pedir audio privado, no volver a descargar pesos, no crear otro ZIP ni instalar cambios. Tras recibir el JSON, evaluar DER, RTF, RAM y límites de asignación antes de considerar integración opcional.

Fase 5 continúa separada: el ensayo MSIX privado fue autorizado, pero faltan los recibos originales accesibles para reconciliar el payload exacto. No reconstruir 1.0.2 para recuperar recibos. Instalación 1.0.2 intacta; Ollama sigue opcional; `qa/release_gate.json` permanece `release_allowed=false`. Sin instalador, tag, publicación ni cambio de versión.

---

# Fase 3 — visor de hablantes integrado en main (30 nov. 2026)

PR #31 fusionado: fe0a98738c512f9831d3888ae7c3a24123dc9383. Incluye contrato de alineación conservadora, almacenamiento inmutable de sidecars ligados por SHA-256 a la transcripción, visor nativo bilingüe de solo lectura y módulos QA Community-1 que faltaban para las pruebas existentes. El botón de hablantes solo aparece si hay sidecar válido; muestra etiquetas anónimas y conserva mixed/overlap/uncertain/unassigned. No identifica personas, no ejecuta inferencia, no descarga modelos, no toca Ollama, no modifica audios/transcripciones ni añade sidecars al ZIP. CI completo del PR en Windows / Python 3.14.10: 790 pruebas aprobadas, 2 omitidas; browser UI 17 aprobadas; auditoría de dependencias aprobada. El bloqueo previo de lxml se corrigió construyendo lxml 6.2.1 con dependencias XML estáticas, conservando el runtime aprobado 3.14.10. El push CI de main está ejecutándose tras el merge. Docs técnicas: SPEAKER_ALIGNMENT_CONTRACT.md, SPEAKER_SIDECAR_STORAGE.md y SPEAKER_VIEWER_UI.md.

Pendiente crítico de Fase 3: ejecutar inferencia Community-1 real en ASUS con fixture AMI y revisar DER, RTF y RAM. La integración automática sigue desactivada. Fase 5: recibos originales 1.0.2 y ensayo MSIX privado siguen pendientes. Instalación 1.0.2 intacta, Ollama opcional, release_allowed=false.

---

Fase 3 — visor de hablantes de solo lectura preparado en rama aislada feature/speaker-viewer-ui. Muestra etiquetas anónimas junto a la transcripción original solo cuando existe un sidecar que pasa validación SHA-256 y coincide con la transcripción actual. Acción bilingüe oculta por defecto; no ejecuta Community-1, no solicita tokens, no altera el audio/transcripción ni modifica el ZIP. Ollama permanece independiente. Windows 2022 / Python 3.13 / Qt offscreen run 46334021204 success: 74 pruebas aprobadas; node --check de ui/app.js y ui/locales.js aprobados. No se ha fusionado a main ni generado instalador. Falta inferencia real Community-1 en ASUS y DER/rendimiento AMI; solo entonces integrar ejecución opcional. 1.0.2 intacta, release_allowed=false.

---

# Fase 3 — sidecar de hablantes endurecido (30 nov. 2026)

Rama feature/speaker-sidecar-storage, CI final 46333261130 success: 67 pruebas aprobadas en Windows 2022/Python 3.13, incluyendo regresión del editor. Sidecar inmutable, con recibo SHA-256 ligado a transcripción y modelo; validación reforzada de IDs, first-seen, duración, umbrales, timeline y estados ambiguos. El sidecar no guarda texto, no altera originales y la allowlist del ZIP lo excluye (probado). No integrado en UI/main ni producción. Próximo: esperar resultado de inferencia Community-1 en CPU con fixture AMI fijo; entonces revisar DER/tiempo/RAM y decidir integración. No pedir más combinaciones de archivos: paquete único completo está generado por CI. Fase 5 MSIX real sigue esperando recibos privados. MeetingSplit 1.0.2 intacto, Ollama opcional, release_allowed=false.

---

# Fase 3 — persistencia segura del sidecar de hablantes (30 nov. 2026)

Rama aislada feature/speaker-sidecar-storage, commit 8245d6b. Implementa engine/speaker_alignment.py y engine/speaker_sidecar.py: resultados inmutables en directorio DIARIZACION-<hash>, recibo SHA-256 ligado a transcripción, modelo y revisión; bloqueo de job, staging y publicación atómica. Verifica que timestamps/partes sigan idénticos, no almacena texto de transcripción y rechaza speaker IDs no válidos o estados ambiguos forzados. La allowlist actual del ZIP sigue excluyendo estos directorios; test de privacidad añadido. CI Windows 2022 run 46332945390 success: 63 pruebas aprobadas, incluye regresión del editor de transcripciones. No integrado en main ni UI, no se activa ni se añade al ZIP/instalador. Falta resultado real de inferencia Community-1 CPU y DER en ASUS; no declarar identificación aprobada. Siguiente: evaluar inferencia con el paquete completo ya validado cuando exista resultado local; luego decidir PR de integración opcional. Fase 5 MSIX real sigue pendiente de recibos originales. MeetingSplit 1.0.2 intacto, release_allowed=false.

---

# Fase 3 — contrato de alineación de hablantes aislado (30 nov. 2026)

Se verificó el ZIP interno del artefacto CI 15338620780: 17 archivos, CRC correcto, 16/16 SHA256 internos correctos. 43 pruebas de paquete aprobadas y los tres PowerShell parsean en Windows 5.1. Rama independiente feature/speaker-alignment-contract desde main dfa6606: engine/speaker_alignment.py y docs/SPEAKER_ALIGNMENT_CONTRACT.md; CI 46332297343 success, 27 pruebas aprobadas. El sidecar asigna solo con cobertura >=70% y secundarios <=10%; mixed/overlap/uncertain/unassigned se marcan sin inventar speaker. No modifica transcripción original ni exporta texto en sidecar. No integración en main ni aceptación de diarización: falta resultado real CPU Community-1 del ASUS. Siguiente: revisar resultado-community1.json cuando el propietario ejecute el paquete único; después evaluar DER y rendimiento, y solo si aprueba preparar PR de integración opcional. Fase 5 MSIX real sigue pendiente de recibos originales y ensayo autorizado. Instalación 1.0.2 intacta, Ollama opcional, release_allowed=false.

---

# Community-1 — paquete único reproducible validado (30 nov. 2026)

Rama feature/speaker-community1-evaluation, run 46331678851 success: 43 pruebas pytest; PowerShell 5.1 parseó sin errores los tres scripts. ZIP completo de 17 archivos, 1,758,300 bytes, SHA256 interno 74a4a7e9935a5438708e0403c77671dfa6112d184c5bb1c367a20006dede00be; artefacto Actions 15338620780, SHA externo 74eda9f64def25ca3eacf05d944437f3fe95a2f2ee8a0b82d6eaa159c9d3f601. Descargado el artefacto CI y comprobados CRC y SHA del ZIP interno. Launcher único CMD; reusa venv 3.13 previo, valida origen de módulos y hashes, una solicitud UAC oculta para firewall, limpieza automática y registro recuperable si falla. No se ha probado todavía UAC/Firewall real ni inferencia en ASUS. No usar ZIP anteriores. Próximo resultado requerido: ejecución del paquete único y archivo resultado-community1.json; si falla, logs generados. No cambiar 1.0.2 ni hacer integración de producción antes de evaluar DER.

---

# Community-1 — paquete único completo, checksums y 5 pruebas locales (30 nov. 2026)

Versión final entregada: MeetingSplit_Community1_PAQUETE_COMPLETO.zip, SHA256 ac998e5bd29451f12a143685dba16de19eb14efee1cdb2dad5ee11f48d2d72ce, 18 archivos, todos incluidos en un ZIP autónomo. No se combinan versiones. La corrección incorpora qa/__init__.py para evitar que Python cargue un módulo QA viejo/externo; preflight confirma la ruta real del módulo y hashes de todo el bundle. El runner busca y reutiliza el qa-runtime válido en Downloads, verifica modelo/manifiesto/fixture/reference/lock y pip check. Una sola elevación UAC activa reglas temporales mientras Python corre sin privilegios; cleanup automático, con restaurador por interrupción. PS usa compatibilidad Windows PowerShell 5.1. Prueba local 5/5 aprobada; CI 46330688103 40/40 aprobadas. ZIP y SHA256SUMS verificados internamente. No se ejecutó aún inferencia real ni se declara precisión. El propietario solo debe extraer este ZIP en carpeta nueva y ejecutar Probar_Community1.cmd; ignorar todos los ZIP anteriores y no copiar/pegar/mezclar archivos. Resultado JSON es el único archivo que debe adjuntar. MeetingSplit 1.0.2 intacta, release_allowed=false.

---

# Community-1 — paquete completo sin mezcla manual (30 nov. 2026)

Se corrigió el último bloqueo del ensayo. La carpeta QA carecía de qa/__init__.py, permitiendo que un módulo viejo/externo pudiera eclipsar el módulo actual; nuevo preflight verifica y muestra la ruta exacta importada. Guard de red ahora bloquea solo socket.connect/sendto/sendmsg, no eventos de resolución DNS. Nuevo ZIP completo único: MeetingSplit_Community1_PAQUETE_COMPLETO.zip, SHA256 9e0751448e4b26e0d0874c9c67f9513967f7c3ac0d7b607f9facee25e37b5341, 24 archivos, sin tokens/pesos. Incluye todos los scripts y módulos; extraer en carpeta nueva y ejecutar solo Probar_Community1.cmd. Detecta y reutiliza automáticamente qa-runtime válido en Downloads de intentos previos, verifica module path, manifiesto, fixture, referencia y lock. Una autorización UAC crea firewall temporal; Python corre no elevado; limpieza automática al finalizar. Fallback Restaurar_Red_QA.cmd si se interrumpe. 5 pruebas locales sintéticas aprobadas; CI 46330688103 success, 40 tests passed. Aún no se ejecuta inferencia real ni se mide precisión. No mezclar ni reemplazar archivos anteriores, no tocar 1.0.2. Próximo: el propietario extrae este único paquete en carpeta nueva y ejecuta un solo CMD; adjuntar solo resultado JSON. Documento técnico en feature/speaker-community1-evaluation/docs/COMMUNITY1_TRIAL_BUNDLE_HANDOFF.md. release_allowed=false.

---

# Community-1 — corregido empaquetado de prueba local (30 nov. 2026)

El usuario encontró SyntaxError en el ZIP entregado: docstring tenía comillas triple escapadas como \\". No fue error del Python local ni del manifiesto. Nuevo ZIP MeetingSplit_Prueba_Community1_SYNTAX_CORREGIDO.zip SHA256 03d68e6ef74786a09d42506d9d0bb7fc91bac5be0ab2b169bf13cad93271dec7; todos los módulos Python compilan, ZIP/manifest verificados. Extraer sobre la misma carpeta QA, conservar qa-runtime y modelo. En el intento fallido no quedaron reglas firewall registradas. No inferencia aún. CI 46328907679 falló por separado al compilar lxml 6.2.1 para Python 3.14 en herramienta QA python-docx (faltan headers libxml), no es resultado de diarización; investigar independientemente.

---

# Community-1 — corrección de falso positivo aprobada por CI (30 nov. 2026)

Error del ensayo: RuntimeError Python network activity prohibited; hook anterior bloqueaba cualquier socket.*, incluidos eventos de resolución de nombres. El bloque UAC sí retiró correctamente las reglas temporales; no quedó firewall-qa-id.txt. Guard corregido: bloquear socket.connect/sendto/sendmsg, permitir resolución DNS no conectada; Windows Firewall permanece como límite de salida; offline y telemetría desactivada. Pruebas focused CI 46328895326 success (6 tests de input/guard más contrato/DER). Bundle actualizado MeetingSplit_Prueba_Community1_RED_CORREGIDO.zip SHA256 7cb44186f002a5c4f6d2de39b8c67be1e21b3349d128e8f58d9fae2a916b03bc. Reextraer en misma carpeta y reemplazar scripts, conservar qa-runtime y modelo-community1. No se generó JSON ni resultado DER; el modelo no completó una evaluación. Siguiente: un reintento controlado con bundle corregido y recuperar resultado-community1.json. No usar audio privado ni cambiar criterios. 1.0.2 intacta, release_allowed=false.

---

# Community-1 — corrección del bloqueo de red en QA (30 nov. 2026)

El ensayo local de propietario falló con RuntimeError: Python network activity prohibited. El script previo rechazaba todos los eventos socket.*, incluidos eventos inocuos de resolución de nombres durante importación/carga local. El UAC posterior retiró correctamente las reglas temporales; no quedó firewall-qa-id.txt. Se corrigió en feature/speaker-community1-evaluation: guard ahora bloquea socket.connect/sendto/sendmsg; el Firewall de Windows sigue siendo la barrera de salida para los dos intérpretes; se aplican HF_HUB_OFFLINE, TRANSFORMERS_OFFLINE, HF_DATASETS_OFFLINE y telemetría desactivada. Guard aislado probado en test, CI 46328907679 en curso. Nuevo bundle MeetingSplit_Prueba_Community1_RED_CORREGIDO.zip SHA256 7cb44186f002a5c4f6d2de39b8c67be1e21b3349d128e8f58d9fae2a916b03bc; reutiliza qa-runtime, pesos y fixture. Reextraer en la misma carpeta del bundle anterior y reemplazar scripts, sin borrar qa-runtime/modelo-community1. Resultado JSON previo no se generó; no inferencia completada. Siguiente: confirmar CI, repetir prueba una sola vez; revisar JSON. No cambiar thresholds ni usar audio privado. 1.0.2 intacta, release_allowed=false.

---

# Community-1 — recuperación de intento parcial y asistente reanudable (29 nov. 2026)

El propietario reportó cancelación de UAC al crear reglas Firewall; la primera ejecución ya había creado qa-runtime, y la segunda se detuvo deliberadamente para no sobrescribirlo. Nuevo bundle local MeetingSplit_Prueba_Community1_RESUMIBLE.zip SHA256 fcd9e550a8e1aa7e461c786a7a7199c451770dcd1d464958e174ac5106f8b614: reusa/verifica qa-runtime, reinstala idempotentemente solo ruedas fijadas, y el gestor de firewall reconcilia únicamente IDs guardados en firewall-qa-id.txt. Restaurador actualizado oculta PowerShell elevado y muestra estado en consola normal. ZIP/manifiesto/lock verificados estáticamente; no se ejecutó PowerShell en este entorno ni inferencia. Instrucción al propietario: cerrar CMD actual, extraer nuevo ZIP sobre la misma carpeta de prueba y reemplazar archivos, conservar qa-runtime y firewall-qa-id.txt, ejecutar Probar_Community1.cmd normalmente. El UAC debe aceptarse para bloquear salida; si se cancela, detener y compartir mensaje, no borrar entorno. 1.0.2 intacta, release_allowed=false.

---

# Community-1 — corregido fallo de argumentos PowerShell (29 nov. 2026)

El usuario ejecutó el bundle de prueba y Python recibió `struct.calcsize(P)` porque PowerShell 5.1/native argv eliminó las comillas dobles internas. Fallo anterior a venv y antes de crear `firewall-qa-id.txt`; no es falta de Python, ni fallo del modelo, ni reglas de firewall. ZIP corregido generado: MeetingSplit_Prueba_Community1_CORREGIDO.zip, SHA256 e2fbfeb62c2de3f8858be80c08ecf0b8f7b6fa3b82b26b1af75b790b6df455c1; CRC, manifiesto embebido y líneas corregidas comprobados, Windows no re-ejecutado. Instrucción: extraer a carpeta nueva y ejecutar CMD corregido, elegir modelo existente en C:\Users\rmacf\Downloads\MeetingSplit_Preparar_Community1\modelo-community1. No descargar modelo ni token otra vez. Si no existe firewall-qa-id.txt no hay reglas de este intento que restaurar. Documento rama speaker proposal actualizado. Próximo: esperar nueva salida del usuario; si el preflight pasa, seguir prueba CPU fijada. 1.0.2 intacta, release_allowed=false.

---

# Community-1 — manifiesto recibido; ensayo real listo (29 nov. 2026)

Propietario adjuntó model-manifest.json: revisión exacta 3533c8c, cinco rutas/digests válidos, SHA256 970fa6a4a86bcb300ff5a10839ffdd69312898a3118bfc2ca07877f72aff58b4. Recibo consistente, bytes de pesos no inspeccionados aquí. Bundle MeetingSplit_Prueba_Community1.zip SHA256 c7e8b88a0adcfd1c78dfccd73a6bd378651702b617d8fb50b0adac2136dcf322: cuatro módulos QA idénticos a blobs Git, lock de 95 ruedas y fixture AMI verificados por SHA256/CRC, comprobación de referencia contra sí misma aprobada (no inferencia). Ejecutar Probar_Community1.cmd normalmente en Windows, seleccionar modelo-community1, instalar venv 3.13 separado, aceptar UAC solo para añadir/retirar reglas temporales de salida del intérprete QA y su base (cerrar otros trabajos 3.13), ejecutar inferencia CPU sin elevar con límite 600s y rehash de pesos. Restaurar_Red_QA.cmd limpia reglas si interrupción. No token ni grabaciones privadas; enviar resultado-community1.json. PowerShell y prueba real no ejecutados aquí; no declarar precisión/GPU/compatibilidad. MSIX autorizado, recibos pendientes. 1.0.2 intacta, release_allowed=false.

---

# Community-1 — acceso del propietario concedido (29 nov. 2026)

Página autenticada de Hugging Face confirmó literalmente 'You have been granted access to this model'. Preparado ZIP local MeetingSplit_Preparar_Community1: Python 3.13, token de lectura introducido solo en terminal local sin guardarlo, revisión fija y cinco archivos oficiales, verificación de tamaño y SHA256 LFS/Git blob publicado, rechazo de hashes incorrectos y retirada de Authorization al redirigir fuera del host. Seis comprobaciones sintéticas locales aprobadas; API autenticada y descarga real no probadas aquí. Usuario ejecuta Preparar_Community1.cmd y comparte exclusivamente model-manifest.json, nunca token/pesos/audio. Siguiente: verificar recibo, preparar entorno CPU aislado y efectuar ensayo real con fixture AMI fijo. Artefactos públicos QA lock y fixture ya verificados. MSIX autorizado pero recibos privados siguen indisponibles; propietario aclara que no descargó ZIP sellado. No reconstruir para recuperarlos. 1.0.2 intacta, release_allowed=false.

---

# Autorización del propietario recibida — 29 nov. 2026

Propietario aprobó explícitamente los tres puntos anteriores. Ensayo MSIX privado autorizado, no publicación ni cambios a instalación actual. Artefacto original 15312005778 sigue disponible, 827096265 bytes, SHA256 exterior 20dacec93f74be1a2e7fe17d63b81eb0d22f1f048fc3604d318b773f457d191a; límite de conector 512 MiB impide recuperación aquí. Asistente anterior guardó recibos en Downloads/MeetingSplit 1.0.2 - Instalador/Recibos privados. Preparado asistente local separado para recuperar portable exacto y ZIP solo recibos con validación SHA256 y CRC; prueba checksum sintética aprobada, sin ejecución real aquí, sin incluir clave en nuevo archivo. Próximo: recibir recibos y preparar copia local aislada del portable, no reconstruir. Aceptación Community-1 debe registrarse personalmente en Hugging Face; aprobación en chat no habilita acceso. No repetir solicitud de autorización MSIX. 1.0.2 intacta, release_allowed=false.

---

# Punto de decisión del propietario — 29 nov. 2026

Preflight MSIX 46279329011: 6 pruebas aprobadas, fixtures solamente. Protocolo de ensayo privado completo listo; no repetir QA sintética ni reconstruir 1.0.2. Para continuar con resultados reales: (1) autorización explícita de ensayo MSIX privado en entorno desechable, (2) recibos originales del candidato privado 1.0.2: native-inventory.json, native-provenance.json, native-reconciliation.json, portable-receipt.json, installer-qa.json y SHA256/evidencia legal; conservar copia portable local, no enviar claves/grabaciones; (3) aceptación personal de https://huggingface.co/pyannote/speaker-diarization-community-1 para fase 3. Publicación sigue bloqueada por licencias, seguridad, privacidad y certificación. No más ensayos genéricos para simular avance; no cambios de producción, compras ni publicación. release_allowed=false.

---

# Fase 5 — preflight del candidato privado MSIX preparado (29 nov. 2026)

Rama feature/msix-feasibility: verificador read-only 9938b14, tests 5464646, CI 46279329011 activo; plan completo docs/MSIX_PRIVATE_ACCEPTANCE_PLAN.md 928e6cf. Compara copia portable y recibos existentes con hashes y conteos 830/239/4/1, sin ejecutar ni empaquetar. No prueba autenticidad de recibos ni licencia. Sondas MSIX sintéticas previas suficientes: no repetir. Próximo: verificar CI y obtener recibos privados existentes; ensayo MSIX real requiere autorización explícita y entorno desechable. No reconstruir, instalar ni publicar. Diarización espera aceptación personal de Community-1. 1.0.2 intacta, release_allowed=false.

---

# Fase 5 — Qt/almacenamiento MSIX aprobados, privacidad pendiente (29 nov. 2026)

Qt 46278728902 y storage 46278933356 success: Qt 6.12.0 DOM/grab, QSettings entre activaciones, multimedia imports; storage real SAS y clasificación idéntica fuera/dentro MSIX, nube bloqueada y USB/red simulados. Borrador privacidad EN/ES 4b3485b en feature/msix-feasibility; Microsoft Store v7.20 §10.5 exige política, seguridad y consentimiento aplicable. Faltan contacto/editor, URL pública, revisión cifrado/consentimiento y licencias, no certificación. Siguiente: propuesta de ensayo privado del programa completo (autorización del propietario), no repetir fixtures genéricos. Community-1 requiere aceptación personal. Sin publicación, compra ni modificación de 1.0.2; release_allowed=false.

---

# Fase 5 — almacenamiento seguro bajo MSIX (29 nov. 2026)

Qt 46278728902 sigue compilando fixture. Probe almacenamiento 04890f1/2e45445, CI 46278933356 activo: compara mismo módulo desktop/storage.py 1.0.2 fuera/dentro de identidad MSIX ficticia, bus nativo/efectivo, carpeta local, bloqueo nube y casos USB/red simulados. No cambia política ni aplicación real; disco virtual no demuestra hardware físico. Próximo: verificar ambos resultados. Community-1 espera acceso personal; 1.0.2 intacta, sin servicios de pago contratados, release_allowed=false.

---

# Fase 5 — actualización MSIX sintética aprobada (29 nov. 2026)

Run 46278547967 success: upgrade ficticio conserva HKCU, familia y SHA256 externo; desinstalación conserva datos. Nuevo probe Qt 68af7bc/2278cff, CI 46278728902 activo: WebEngine local, QSettings entre dos activaciones, import QtMultimedia bajo identidad MSIX ficticia. No MeetingSplit real, migración Inno, GPU, audio físico ni firma de producción. Community-1 espera acceso personal. 1.0.2 intacta, sin servicios de pago contratados, release_allowed=false.

---

# Fase 5 — ejecución MSIX sintética aprobada (29 nov. 2026)

Run 46278381617 success: instalación, firma temporal, activación, identidad proceso/hijo, HKCU y conservación de archivo externo tras desinstalación. Nuevo ensayo upgrade sintético fee72e8/ccb1482, CI 46278547967 en cola, verifica identidad, registro y SHA256 externo entre dos versiones ficticias. No es instalación MeetingSplit ni migración Inno Setup; Qt/CUDA/Ollama aún requieren pruebas reales. Sin gastos, paquete real, firma de producción ni publicación. Community-1 espera acceso personal. 1.0.2 intacta, release_allowed=false.

---

# Fase 5 — Appx compatible; corrección de compilador QA (29 nov. 2026)

Run 46278269353: Appx cargó correctamente con PowerShell 5.1; csc falló CS1504 por ruta relativa C#, antes de firma/instalación. Corregida ruta absoluta d2040d5 en feature/msix-feasibility, CI 46278381617 en curso. SDK aprobado, aceptación runtime pendiente. Sin cambios en aplicación, compra, firma de producción ni publicación. Acceso Community-1 pendiente; 1.0.2 intacta, release_allowed=false.

---

# Fase 5 — corrección del entorno Appx (29 nov. 2026)

MSIX runtime 46278156751 falló antes de generar/instalar el fixture: PowerShell 7 no pudo cargar Appx (0x80131539). Corregido exclusivamente host a Windows PowerShell 5.1, b5ff868; CI 46278269353 activo, registro bc2b686 en feature/msix-feasibility. SDK previo aprobado. Si Appx nativo sigue indisponible, registrar límite de runner y no repetir a ciegas. Sin cambios de app, gastos, firma de producción ni publicación. 1.0.2 intacta, acceso Community-1 pendiente, release_allowed=false.

---

# Fase 5 — MSIX esquema aprobado; ejecución sintética (29 nov. 2026)

SDK MakeAppx 46277889704 aprobado con identidad ficticia. Rama feature/msix-feasibility: sonda C# 0214079 y workflow 6267aed, CI 46278156751 en cola. Prueba exclusivamente sintética en runner desechable con certificado temporal y limpieza; valida identidad, escritura externa, HKCU, procesos hijos y datos tras desinstalación. No aplicación real, firma de producción, cuenta, gasto ni publicación. Próximo: revisar resultado y limitaciones del runner. Acceso Community-1 sigue pendiente. 1.0.2 intacta, release_allowed=false.

---

# Fase 5 — factibilidad Microsoft Store/MSIX (29 nov. 2026)

Mientras diarización espera acceso personal a Community-1, rama feature/msix-feasibility: generador manifest sintético 90d8617, workflow e71db50 [46277889704](https://github.com/kl4ne/meetingsplit/actions/runs/46277889704) en curso, revisión MSIX_FEASIBILITY.md 0e3c581. Microsoft Learn confirma registro individual y firma MSIX gratuitos, Store gestiona actualizaciones. QA usa identidad ficticia y ejecutable de prueba; no paquete real, firma, instalación, cuenta, gastos o publicación. Pendientes compatibilidad almacenamiento/QSettings, Qt/worker/NVIDIA/Ollama, derechos LGPL y certificación. Siguiente: resultado SDK y pruebas aisladas justificadas. 1.0.2 intacta, actualizador deshabilitado, release_allowed=false.

---

# Diarización — referencia y runtime verificados; acceso al modelo pendiente (29 nov. 2026)

QA AMI 46277417837 success: artifact 15316242476 descargado, SHA256/CRC y 3 archivos verificados; WAV 120 s/16 kHz, 3 hablantes, 9 intervalos con solapamiento. Lock runtime artifact 15316042070 descargado/verificado, 95 ruedas, lock SHA256 144934a8ce154b146222928a6a289e3f2d6d8266d96a02ed9ef11ff62af19b87. Plan fijo 3e268ee, registro 04d9fb9 en feature/speaker-community1-evaluation. Modelo oficial Community-1 revision 3533c8cf8e369892e6b79ff1bf80f7b0286a54ee requiere aceptación personal de acceso HF; pesos y hashes oficiales aún no disponibles. Sin inferencia, no solicitar token en chat. Siguiente: propietario acepta condiciones de acceso; mientras tanto avanzar factibilidad MSIX gratuita sin publicar. No repetir QA de hablantes sin pesos oficiales. 1.0.2 intacta, Ollama opcional, release_allowed=false.

---

# Diarización — ejecutor aprobado y referencia pública fija (29 nov. 2026)

QA 46277187483: 38 aprobadas sin modelo. Referencia pública AMI ES2004a 120–240 s fijada antes de inferencia, script a81a81a, workflow 1ce57c3, CI 46277417837 en curso/cola. Manual NXT v1.6.2, CC BY 4.0, revisión del espejo fijada; hashes y conteo real pendientes de ejecución. Próximo: verificar recibo y preparar ensayo de pesos oficiales una vez autorizado su acceso; no enviar tokens ni grabaciones privadas. 1.0.2 intacta, Ollama opcional, release_allowed=false.

---

# Diarización — ejecutor local acotado (29 nov. 2026)

QA scoring 46276941272: 27 aprobadas, sin modelo. Rama feature/speaker-community1-evaluation: ejecutor f53414e con verificación de pesos/revisión local, WAV PCM y referencia independiente, telemetría/red Python bloqueadas y métricas agregadas; tests 8c47d84, CI 46277187483 pendiente, registro ddf3adb. AMI manual v1.6.2 (CC BY 4.0) identificado como referencia pública candidata; aún sin descarga/selección de extracto ni pesos. Siguiente: comprobar QA y fijar referencia pública independiente antes de evaluar modelo oficial; acceso requiere aceptación personal, no enviar tokens. CPU aislada aprobada, GPU no probada. No cambios en 1.0.2, Ollama opcional, release_allowed=false.

---

# Diarización — runtime CPU aprobado; evaluación independiente (29 nov. 2026)

QA 46276759684 success: 95 ruedas con SHA256, pip check aprobado, Pyannote 4.1.1 Pipeline importado y tensor CPU correcto con red bloqueada. Torch 2.15.0+cpu sin CUDA. Scorer DER previo reutilizado, evaluador 6d72ea9 y tests 4726ce4; CI 46276941272 en curso, registro rama 7a40b3e. Gate provisional DER<=20%, conteo exacto, RTF<=1 y RAM<=2 GiB; no inferencia ni pesos. Siguiente: validar scoring y preparar evaluación independiente acotada con acceso al modelo autorizado; CUDA separado. Sin cambios de producción, 1.0.2 intacta, Ollama opcional, release_allowed=false.

---

# Diarización — dependencias resueltas; prueba de runtime aislada (29 nov. 2026)

Resolución Windows 3.13 QA 46276605898 aprobada, artifact 15316496892; pyannote-audio 4.1.1, torch 2.15.0, torchaudio 2.11.1, torchcodec 0.17.0. Workflow f50a116 [46276759684](https://github.com/kl4ne/meetingsplit/actions/runs/46276759684) en ejecución: instala ruedas exactas SHA256 del reporte anterior en venv desechable, pip check, import Pipeline y tensor CPU con red bloqueada y telemetría desactivada. Registro rama c4968c2. Siguiente: verificar resultado y dependencias nativas, preparar prueba acotada de diarización; aún sin pesos, inferencia ni acceso al modelo condicionado. Sin cambios de producción, instalación 1.0.2 intacta, Ollama opcional, release_allowed=false.

---

# Diarización — adaptador aprobado y resolución de dependencias (29 nov. 2026)

QA 46275015468: 6 pruebas aprobadas de anotaciones simuladas, sin inferencia. Rama feature/speaker-community1-evaluation: pyannote-audio 4.1.1 seleccionado solo para preflight; Python 3.13 x64 aislado, workflow ed0c923, CI 46276605898 en curso, registro 5940e2c. Resolución de ruedas sin instalación ni modelo; pendiente revisar reporte/hashes, compatibilidad CPU/CUDA y licencia. Modelo oficial exige aceptación personal de condiciones, no solicitar token en chat. Desactivar telemetría y bloquear red en eventual ensayo. Microsoft Store MSIX ofrece firma gratuita tras certificación según documentación oficial; no publicar ni pagar. 1.0.2 intacta, Ollama opcional, release_allowed=false.

---

# Nueva autorización — diarización y distribución sin costo (29 nov. 2026)

Propietario confirma prueba reunión real NVIDIA perfecta; ZIP privado inspeccionado y 5 hashes MP3/CRC coinciden, 273 filas, tres últimas partes silencio digital; solo agregados en registro 1.0.2. ZIP no contiene recibos nativos. Ollama permanece opcional. Reactivada diarización: alternativa Community-1 oficial (CC BY 4.0, acceso condicionado a aceptación personal), rama feature/speaker-community1-evaluation, adaptador QA 10016e8 y pruebas c946eba, workflow 3a2f0f7. No modelo ejecutado, no modificar 1.0.2. Distribución solo si gratuita: estudiar MSIX en Microsoft Store (firma y alta gratuitas según documentación oficial; EXE/MSI requiere firma propia), sin publicar ni crear cuentas/gastos. https://learn.microsoft.com/windows/apps/package-and-deploy/code-signing-options y https://learn.microsoft.com/en-us/windows/apps/publish/partner-center/open-a-developer-account?tabs=individual . Próximo: verificar QA de adaptador y preparar entorno aislado/pinned para evaluación; licencias y aceptación del modelo pendientes, no pedir tokens. release_allowed=false.

---

# Fase 5 — revisión documental Qt/FFmpeg completada (29 nov. 2026)

Revisadas referencias oficiales Qt 6.12, Qt Multimedia FFmpeg 9.0.1, WebEngine/Chromium, LGPL y lista FFmpeg; matriz exacta en docs/NATIVE_SECURITY_REVIEW_1_0_2.md, be287d1. LICENSE sección 7 ya preserva derechos LGPL; falta evidencia de fuentes correspondientes, avisos exactos y reemplazo físico. Sin modificación de licencia, código, paquete ni gates. No quedan cambios justificados por la evidencia documental disponible; siguientes tareas dependen de recibos privados, acceso a hardware y revisión cualificada. Preservar 1.0.2, actualizador deshabilitado, release_allowed=false.

---

# Fase 5 — cierre de ingeniería autónomo de 1.0.2 (29 nov. 2026)

Postmerge #30 46268210779 Windows success, 729 aprobadas/2 omitidas y 10 comprobaciones de versión; auditoría omitida por diseño. Estado maestro 2d9ae27 y próximas acciones d9bfadd sincronizados. Código congelado 1.0.2 coincide con main salvo documentación; propietario confirma NVIDIA rápido y funcionamiento satisfactorio. Pendientes con dependencia real: recibos privados, aceptación física individual, actualización/cancelación Setup aislada y revisión cualificada/firma; no nuevos builds, cambios artificiales ni activaciones. La instrucción «continúa» no amplía permisos. Cierre privado funcional entregado, no certificación de todo el alcance público. release_allowed=false.

---

# Fase 5 — comparación de inventarios nativos 1.0.1/1.0.2 (29 nov. 2026)

Revisión de logs exactos completa en docs/NATIVE_SECURITY_REVIEW_1_0_2.md, commit 290c3b6: 700→830 archivos, 213→239 nativos, 130 rutas añadidas/0 retiradas, 4 sin coincidencia y 1 GPU vendor en ambos. Identificadas familias QtMultimedia/FFmpeg, lxml, Pillow y charset-normalizer; WebEngine/Chromium y versiones de runtime registradas. No confundir rutas con hashes ni identificación con revisión cualificada. Siguiente: cierre de evidencia disponible y lista de aceptación restante; recibos reales cifrados inaccesibles desde chat, no repetir build. Postmerge #30 46268210779 activo. Sin cambio de código ni instalación; release_allowed=false.

---

# Fase 5 — versión 1.0.2 consolidada (29 nov. 2026)

PR #30 fusionado 8ec20a2a2b7aec38e7cda4bf9517b2da36045501, CI 46267898291: 729 aprobadas, 2 omitidas, 17 interfaz, 10 comprobaciones de versión, auditoría aprobada; postmerge 46268210779 en curso. Comparación fuente congelada ab3f916 vs main: solo cinco Markdown adicionales; versión y código coinciden. Guía ES completada; matriz docs/PRIVATE_1_0_2_COMPLETION.md actualizada. Siguiente: revisar evidencia concreta pendiente y preparar cierre privado, sin recompilar ni tocar instalación. Recibos exactos siguen inaccesibles desde chat; motivos individuales de dos skips no documentados por pytest -q. Actualizador deshabilitado, release_allowed=false.

---

# Fase 5 — guía de usuario y recuperación 1.0.2 (29 nov. 2026)

Guía ES basada en fuente congelada: docs/USER_GUIDE_1_0_2_ES.md (7c90d17). Documenta audio, edición, lotes, reanudación y límites sin modificar app. PR #30 CI 46267898291 auditoría aprobada y navegador activo. Siguiente: fusionar fuentes 1.0.2 si CI verde; verificar evidencia y cierre privado. Mantener instalación, pausas y release_allowed=false. Sin nuevos paquetes.

---

# Fase 5 — cierre privado durante ausencia del propietario (29 nov. 2026)

Propietario solicita avanzar con instrucciones «continúa» de otra persona; no amplían autorizaciones. PR #30 de fuente exacta 1.0.2 ab3f9169a245af1d70050d79583104a9d1807aee, CI 46267898291 en curso. Matriz de cierre y orden de trabajo: docs/PRIVATE_1_0_2_COMPLETION.md, commit 3cee65c. Siguiente: verificar y fusionar PR #30 tras CI verde; guía de uso/recuperación y revisión de evidencia existente, no nuevos paquetes ni modificación de instalación. Mantener actualizador deshabilitado, Ollama editorial/diarización pausados y release_allowed=false. Confirmación NVIDIA registrada en 884d8f5.

---

# Fase 5 — 1.0.2 probada por el propietario (29 nov. 2026)

El propietario confirmó que acaba de probar MeetingSplit 1.0.2 y que le funciona todo muy bien. Se registra como valoración positiva de uso privado, no como aceptación formal de cada función: no detalló equipo, archivos, duración, GPU, pruebas individuales ni hashes. Preservar este candidato y respaldo 1.0.1; no repetir compilación ni modificar funcionalidades sin necesidad. Próximo trabajo, si se solicita: revisar recibos privados y documentar pruebas pendientes específicas. Mantener Ollama editorial/diarización pausados, actualizador deshabilitado, firma y revisión cualificada pendientes y release_allowed=false.
Fuente ab3f9169a245af1d70050d79583104a9d1807aee; CI 46264198481 success, 729 aprobadas y 2 omitidas; registro docs/RELEASE_1_0_2_PRIVATE.md. Main conserva numeración 1.0.1; ningún nuevo paquete o publicación.

---

# Fase 5 — compilación privada 1.0.2 autorizada (29 nov. 2026)

Propietario autorizó 1.0.2 privada. Fuente congelada ab3f9169a245af1d70050d79583104a9d1807aee, workflow bcf7fcc7152220d597ba81b9b5f19ad0c6472738, [CI 46264198481](https://github.com/kl4ne/meetingsplit/actions/runs/46264198481) en curso; verificación de fuente/versión/gate aprobada. Ver [registro 1.0.2 privado](docs/RELEASE_1_0_2_PRIVATE.md). Entrega cifrada únicamente; nueva clave privada fuera del repo. Siguiente: verificar resultado terminal, inspeccionar recibos/hashes y aceptar candidato en entorno aislado; no instalar en ASUS hasta aceptación. Main conserva 1.0.1; release_allowed=false, actualizador deshabilitado. No publicación.

---

# Fase 5 — evidencia de licencia cuDNN, autorización pendiente (29 nov. 2026)

Revisado acuerdo oficial cuDNN 9.1.0: permite redistribución condicional de DLL de runtime; falta probar origen del binario exacto y cumplimiento de términos. Registro 466c72f. No se obtuvo manifiesto de hashes del proveedor. CI postmerge #29 46244226934 completed/success al consultar. Siguiente decisión explícita del propietario: versión 1.0.2 y compilación privada. Sin autorización no cambiar versión ni generar paquete; release_allowed=false, actualizador deshabilitado y 1.0.1 intacta.

---

# Fase 5 — avisos integrados, candidato privado pendiente de autorización (29 nov. 2026)

PR #29 fusionado 6faeb3d09c6a76a8620d3f8493876d1ad459f975 tras CI 46244006568: 729 aprobadas, 2 omitidas, 17 navegador, auditoría aprobada; postmerge 46244226934 en curso. PR #28 postmerge 46243977031: 728 aprobadas. Revisado procedimiento histórico privado y límites del CI público; documentación 8b92788 y 3649511. Próximo paso: confirmar explícitamente versión propuesta 1.0.2 y autorización para compilar candidato privado. No se modificó versión ni se compiló; recibos históricos inaccesibles, revisión legal/nativa y aceptación física pendientes. Preservar 1.0.1, actualizador deshabilitado y release_allowed=false.

---

# Fase 5 — conciliación nativa integrada y avisos en PR (29 nov. 2026)

PR #28 fusionado 7be3b0e27ae60b0fb071959986937b2ab1c32053 tras CI 46243691608: 728 aprobadas, 2 omitidas, 17 navegador, auditoría aprobada; postmerge 46243977031 activo. Avisos HTML: 1 prueba aprobada en 46243880281; PR #29 head aaa946fe3d50e9d3818c6b170f0cbc89852c0a4b, CI 46244006568 en curso. Registro nativo 001610d. Búsqueda de recibos disponibles en conversación/biblioteca sin resultados. Siguiente: comprobar y fusionar PR #29 si procede; obtener recibos existentes privados o confirmar con propietario versión y autorización de compilación del siguiente candidato. No ampliar cambios especulativos sin defecto concreto. Revisión cualificada, firma de producción, aceptación real Windows/ASUS pendientes. Sin compilación, activación ni publicación; 1.0.1 intacta, release_allowed=false.

---

# Fase 5 — avisos nativos HTML y evidencia (29 nov. 2026)

PR #27 postmerge 46243634381: 715 aprobadas, 2 omitidas. PR #28 CI 46243691608 auditoría aprobada, navegador activo al consultar. Rama feature/native-notice-collection: corrección 6cd80ac del recopilador para HTML/credits/attribution, hashes y omisiones explícitas; prueba d314221, CI 46243880281 en curso, registro e4e84a5. No se han recuperado los recibos privados originales ni acreditado licencias. Siguiente: validar e integrar PR #28 y recopilador, revisar evidencia real privada y solicitar autorización de versión/compilación antes del candidato. Sin compilación, activación, publicación ni modificación de instalación; release_allowed=false.

---

# Fase 5 — admisión offline integrada y conciliación nativa en PR (29 nov. 2026)

PR #27 fusionado e34454848fc7e22e9e0da2ff8b2dd9c202429335 tras CI 46243339728: 715 aprobadas, 2 omitidas, 17 navegador, auditoría aprobada; postmerge 46243634381 en curso. Conciliación offline de recibos nativos: 13 pruebas sintéticas aprobadas en 46243522667. PR #28 head cf85e8c2bca8a5acde968f3c5910ec33a370c628, CI 46243691608 en cola. Registros docs/SIGNED_UPDATE_CHECKPOINT.md y docs/NATIVE_SECURITY_REVIEW_1_0_1.md. Siguiente: comprobar CI #28 y fusionar si procede; cotejar recibos reales privados cuando estén disponibles y decidir candidato privado autorizado. Verificadores offline integrados, no actualizador operativo. Sin compilación, activación, publicación o cambio de instalación; release_allowed=false.

---

# Fase 5 — vinculación de recibo integrada y admisión en PR (29 nov. 2026)

PR #26 fusionado eaa32344989b893fa0cb15d4b8f05e1588c3cc6c tras CI 46243050179: 704 aprobadas, 2 omitidas, 17 navegador, auditoría aprobada; postmerge 46243309654 en curso. Admisión estricta: 63 aprobadas en 46243213766; PR #27 head 6255c1c0d0ee237fff5d3747521bf127500b266b, CI 46243339728 en curso. Registro técnico 4813570. Siguiente: validar y fusionar PR #27 si procede; concluir bloque de verificadores offline, no confundir con actualizador operativo. Retomar revisión nativa y decisión de candidato privado; quedan pendientes firma y confianza de producción, host privilegiado y validación real del instalador. Sin compilación, activación, publicación ni modificación de instalación; release_allowed=false.

---

# Fase 5 — admisión estricta de actualización en QA (29 nov. 2026)

Rama feature/update-admission desde PR #26 head fd684120: control read-only de identidad instalada y manifiesto schema 2 (4839555), pruebas 4e01c26, CI 46243213766 en curso, registro 8850b98. Exige pin independiente del recibo actual, coincidencia exacta con piso máquina, consentimiento y manifiesto firmado; no es reserva ni permiso de ejecución. Postmerge PR #25 46243010841: 695 aprobadas, 2 omitidas. PR #26 CI 46243050179 aún activo, auditoría aprobada. Siguiente: verificar resultados y consolidar; después retomar controles pendientes de seguridad nativa y candidato privado autorizado, sin habilitar actualizaciones. Falta configuración de confianza real y host privilegiado exclusivo. Sin compilación, activación, publicación o cambio de instalación; release_allowed=false.

---

# Fase 5 — recuperación integrada y vinculación exacta en PR (29 nov. 2026)

PR #25 fusionado f2f4962f95a11ac617daef54ec189a4cef62985a tras CI 46242720598: 695 aprobadas, 2 omitidas, 17 navegador, auditoría aprobada; postmerge 46243010841 en curso. Vinculación de recibo: 104 pruebas aprobadas en 46242907755; PR #26 head fd6841203565757f611d84478bf337703fd3aa1e, CI 46243050179 pendiente. Registro técnico 3cd942d. Siguiente: validar CI y consolidar; exigir schema 2 en admisión de producción, resolver vínculo persistente, despliegue privilegiado y política de firma. Mantener auditoría nativa y candidato privado como controles independientes. Sin compilación, activación, publicación ni modificación de instalación; release_allowed=false.

---

# Fase 5 — vinculación criptográfica de recibo (29 nov. 2026)

Rama feature/update-receipt-binding desde PR #25 head efc2ad2: manifiesto schema 2 con hash de recibo firmado 19a0d95, recuperación estricta 2755514, pruebas d61f654/97548ca, CI 46242907755 en curso, registro adc1214. Schema 1 sigue disponible para QA deshabilitada, no confirma recuperación pendiente. Reintento ya confirmado no modifica estado ni acredita vínculo histórico. PR #25 CI 46242720598 navegador activo, auditoría aprobada. Siguiente: resultados e integración, exigir schema 2 y ancla vinculada en admisión de producción; host privilegiado/provisión pendientes. Sin compilación, activación, publicación o cambio de instalación; release_allowed=false.

---

# Fase 5 — recuperación aprobada en QA focalizada (29 nov. 2026)

Recuperación 46242602222: 28 pruebas aprobadas; PR #25 head efc2ad2c4c4ca71318e7e8b42e88feead960d099, CI 46242720598 en curso. Registro técnico 3860db5. Siguiente: validar CI y fusionar fuentes si procede; revisar vinculación exacta recibo/manifiesto, política de firma y despliegue privilegiado antes de activar. QA de recuperación usa piso simulado, no instalación real. Auditoría nativa y candidato privado siguen siendo controles independientes. Sin compilación, activación, publicación o cambio de instalación; release_allowed=false.

---

# Fase 5 — permisos restringidos aprobados y recuperación en QA (29 nov. 2026)

QA real 46242385179: 2 aprobadas, incluida lectura con token restringido y rechazo individual de permisos de escritura. No equivale a ACL definitiva ni a login estándar independiente. Postmerge PR #24 46242417842: 688 aprobadas, 2 omitidas; ejecución anterior 46242089142 cancelada. Rama feature/update-recovery: código 83bc70e, tests 47f614b, CI 46242602222 en curso, registro bc6356c. Recuperación explícita de instalación ya verificada exige coincidencia de recibo firmado, reserva y piso máquina; conserva estado si falla, sin ejecutar instalador. Piso simulado en esta suite; falta host privilegiado exclusivo, vinculación completa de recibos, provisión ACL definitiva y recuperación de reserva perdida. Siguiente: validar CI e integrar fuentes aprobadas. Sin compilación, activación ni publicación; 1.0.1 intacta, release_allowed=false.

---

# Fase 5 — escritor integrado y registro real aprobado (29 nov. 2026)

PR #24 fusionado 3f6786babdebc5f81b072960288507429e0fe8bb tras CI 46242118986: 688 aprobadas, 2 omitidas, 17 navegador, auditoría aprobada. Registro real aislado 46242263499: 1 aprobada, escritura/persistencia/replay y limpieza. Rama feature/update-anchor-real-registry 3951553, QA 46242385179 en curso: prueba con token restringido sin privilegios de administrador (no login independiente). Registro técnico 3cb788c. Siguiente: resultado de permisos, resolver ACL de provisión, host exclusivo y recuperación coordinada. Sin activación, compilación, publicación ni cambio de instalación; release_allowed=false.

---

# Fase 5 — QA real de registro Windows aislado (29 nov. 2026)

Rama feature/update-anchor-real-registry desde PR #24 head 4b1e624: test f7efe542, workflow fe29e733, ejecución 46242263499 en curso, registro 0914e36. Prueba real de escritura HKLM/flush/readback, rechazo de replay y rechazo de lector con permiso de escritura, en clave aleatoria temporal exclusiva de runner hospedado; no clave de producción ni cambio de ACL. PR #24 CI 46242118986 en curso, auditoría aprobada. Falta verificar resultados, permisos de usuario estándar, host privilegiado exclusivo y recuperación coordinada. Sin compilación, activación, publicación ni modificación de instalación; release_allowed=false.

---

# Fase 5 — política del ancla integrada y escritor aprobado en QA (29 nov. 2026)

PR #23 fusionado 4803438fa1236e6d984b6434a27e623f509be438 tras CI 46241822281: 681 aprobadas, 2 omitidas, 17 navegador, auditoría aprobada. Postmerge 46242089142 en curso. Escritor: 31 pruebas focalizadas aprobadas en 46241995291 (registro simulado); PR #24 head 4b1e624a57465e77414be18aecb0f8fee2363e25, CI 46242118986 pendiente. Registro técnico 980d6fd. Siguiente: verificar CI, integrar si pasa, resolver host privilegiado exclusivo, ACL/provisión real y recuperación coordinada. Sin activación, compilación, publicación ni modificación de 1.0.1; release_allowed=false.

---

# Fase 5 — escritor de ancla en QA (29 nov. 2026)

Rama feature/update-anchor-writer desde PR #23 head 537ad40: escritor de HKLM existente 3c27a36, pruebas 86a4bdc, CI 46241995291 en curso, registro b424fe2. Valida avance firmado, serializa hilos, escribe, fuerza persistencia y confirma lectura; pruebas simuladas de fallo sin tocar registro real. Falta host privilegiado exclusivo entre procesos, ACL/provisión reales y recuperación coordinada de reserva/ancla. PR #22 postmerge 46241724384: 657 aprobadas, 2 omitidas; PR #23 CI 46241822281 navegador en curso, auditoría aprobada. Siguiente: resultados, integración y recuperación segura antes de activar. Sin compilación ni publicación, 1.0.1 intacta, release_allowed=false.

---

# Fase 5 — Authenticode integrado, política del ancla máquina (29 nov. 2026)

PR #22 fusionado d27fa60c42a2347841375696e3fbda1c53a26330 tras CI 46241395882: 649 aprobadas, 2 omitidas, 17 navegador, auditoría aprobada; postmerge 46241724384 en curso. Lector ancla máquina: 22 pruebas aprobadas en 46241591988. PR #23 head 537ad4039147136ec852ee71553c4f96d055df24, CI 46241822281, integra lector y preparación pura de avance monotónico con manifiesto firmado; no escribe registro real ni eleva privilegios. Registro técnico 203ac304. Siguiente: verificar CI, integrar si pasa; completar escritor privilegiado serializado, ACL y recuperación segura antes de cualquier activación. Sin compilación, firma de producción, publicación o cambio de instalación; release_allowed=false.

---

# Fase 5 — antirollback integrado, lector de ancla máquina (29 nov. 2026)

PR #21 fusionado f91a72d046e21b5d1e40473423e5451bce198578 tras CI 46241201564: 653 aprobadas, 2 omitidas, 17 navegador, auditoría aprobada. Rama feature/update-machine-anchor: lector HKLM de solo lectura 960fa59, tests simulados 9f01424, QA 46241591988 en curso, checkpoint 21a406a. Falta escritor privilegiado monotónico, provisión y ACL reales, y aceptación con usuario no elevado; no es ancla operativa. PR #22 CI 46241395882 sigue en curso. Registro main 22f97c1. Siguiente: resultados terminales, integrar fuentes aprobadas y resolver política de protección persistente y confirmación de instalación. Sin compilación, activación, publicación ni modificación de 1.0.1; release_allowed=false.

---

# Fase 5 — Authenticode positivo aprobado (29 nov. 2026)

Run 46241256526 success: PE firmado python.exe Valid/Authenticode, 1 prueba aprobada (pin correcto, incorrecto y bytes alterados). PR #22 head 500f340468eff00a1f9e43290bc8b63d41d3328c, CI 46241395882; código read-only sin activación. PR #20 postmerge 46241161968: 645/2 omitidas. PR #21 46241201564 sigue en curso. Registro 7d8f5e4. Siguiente: validar y fusionar PRs aprobados; resolver ancla persistente y política de firma de producción. No compilar ni publicar; 1.0.1 intacta, release_allowed=false.

---

# Fase 5 — identidad integrada y antirollback en PR (29 nov. 2026)

PR #20 fusionado en main 2e6a1116f290c8a31565e32d7c2ac51a331f1408 tras CI 46240861540: 645 aprobadas, 2 omitidas, 17 navegador, auditoría correcta; postmerge 46241161968 en curso. Antirollback 46241053987: 21 aprobadas; PR #21 head d3a941a5f327498f2d44fe39ebfa85d59de0dc9c, CI 46241201564. Comparación con piso externo no equivale a ancla persistente. Authenticode 46240375434 cancelado por límite de tiempo sin causa exacta; retry 46241256526 usa PE firmado existente sin modificar almacenes de certificados, fuente 07566a4. Registro técnico 79116798 en main. Siguiente: verificar CI y retry, consolidar fuentes aprobadas; resolver ancla persistente, identidad confiable y política de firma antes de activar. Sin compilación, instalación ni publicación; release_allowed=false.

---

# Fase 5 — control antirollback independiente (29 nov. 2026)

Rama feature/update-rollback-floor desde main d7092441: comparación bajo lock de estado protegido contra piso de versión/secuencia independiente (786f266), pruebas de restauración de ciphertext antiguo (b14c768), [QA 46241053987](https://github.com/kl4ne/meetingsplit/actions/runs/46241053987) en curso, registro 439ca1611c9d6af1c1e078db46c0eedc6c6790be. El piso suministrado no es todavía un ancla persistente; falta imponerlo y proteger su almacenamiento en producción. PR #20 auditoría aprobada, regresión Windows en curso (navegador); Authenticode positivo aún activo. Siguiente: comprobar resultados terminales, integrar únicamente fuentes aprobadas y resolver ancla persistente y vinculación de identidad. Sin compilación, activación, publicación ni cambio de instalación; release_allowed=false.

---

# Fase 5 — identidad instalada aprobada en QA focalizada (29 nov. 2026)

Windows [46240719689](https://github.com/kl4ne/meetingsplit/actions/runs/46240719689) terminó success, job 141276667403: 13 pruebas aprobadas en 0.26 s. Código y pruebas copiados sin cambios a integrate/installed-identity, HEAD 59e453154d52ff98dcd23cc1b3d335988804622f, desde main 460ee311. [PR #20](https://github.com/kl4ne/meetingsplit/pull/20), [CI 46240861540](https://github.com/kl4ne/meetingsplit/actions/runs/46240861540) en curso. Registro técnico c0e2d96bf7f78abdfe8d5b9a1e872006ac9e1b95 en feature/update-installed-identity. Authenticode [46240375434](https://github.com/kl4ne/meetingsplit/actions/runs/46240375434) aún activo. Siguiente: validar CI y diff, integrar solo fuentes aprobadas; luego ancla independiente antirollback y conexión de identidad verificada. Sin compilación, activación, firma de producción ni modificación de la instalación; release_allowed=false.

---

# Fase 5 — identidad de instalación independiente (29 nov. 2026)

Rama `feature/update-installed-identity` desde main 5f664e6: verificador de recibo firmado Ed25519 y archivos instalados eeb4a458, pruebas e421830, workflow corregido 2637408. [QA Windows 46240719689](https://github.com/kl4ne/meetingsplit/actions/runs/46240719689) en ejecución; [registro técnico](https://github.com/kl4ne/meetingsplit/blob/487b23ba316e916d03d7a9c113c9a4e4c8c87dbe/docs/SIGNED_UPDATE_CHECKPOINT.md). Verifica hashes y límites independientes de versión/secuencia; no constituye ancla durable antirollback ni inspección integral de instalación. [Authenticode 46240375434](https://github.com/kl4ne/meetingsplit/actions/runs/46240375434) aún activo. Siguiente: resultados terminales y correcciones focalizadas antes de consolidar. Sin cambios de código en main, compilación, activación, firma de producción, publicación ni modificación de la 1.0.1 instalada. release_allowed=false.

---

# Fase 5 — QA positiva de Authenticode en curso (29 nov. 2026)

Continuación independiente del actualizador: rama `feature/signed-update-verifier`, test f71da9d71df633f08ce44fda7848d5ad5758cd14 y workflow 923ce369d2bd13d81005583ae89f765bb0fd074e. [Run 46240375434](https://github.com/kl4ne/meetingsplit/actions/runs/46240375434), job 141275608413, observado en ejecución; dependencias focalizadas instaladas. QA de PE real firmado con certificado efímero de prueba en runner Windows desechable, pin correcto/incorrecto, alteración de bytes y firma, limpieza de confianza temporal; no ejecutar fixture ni firmar MeetingSplit. [Registro de rama](https://github.com/kl4ne/meetingsplit/blob/7a3565857532f654fa2eecb032b9d6f7d86a60de/docs/SIGNED_UPDATE_CHECKPOINT.md). Siguiente: verificar resultado terminal y corregir solo fallos específicos antes de integrar Authenticode en fuentes. No confundir certificado QA con certificado de producción. La auditoría nativa y el candidato privado siguen pendientes como se detalla abajo. Main funcional sin cambios, actualización deshabilitada, 1.0.1 instalada intacta, release_allowed=false.

---

# MeetingSplit — fase 5: reconciliación de evidencia y alcance de candidato (29 nov. 2026)

Retomado desde main 817ad1e4d59a317add5ea626f1f44998c32b9876, un commit exclusivamente documental posterior a la integración PR #19 e8c1fd89b1febce34266eb114af3abf49cb5f82a. Se verificaron los dos PR históricos abiertos y la CI de PR #19 (Windows y auditoría correctos) y posterior [46239103323](https://github.com/kl4ne/meetingsplit/actions/runs/46239103323) (Windows 632 aprobadas/2 omitidas; auditoría omitida en esa ejecución). No se repitió CI.

- [Reconciliación de logs de la entrega privada](docs/NATIVE_SECURITY_REVIEW_1_0_1.md), b1fcae4cec18a24902ec698c05e8687ae52b6f37: se confirmó la ruta _internal/ctranslate2/cudnn64_9.dll, Qt/WebEngine, FFmpeg/PyAV y los nombres exactos de los recibos. Artefacto 15287940607 cifrado y no expirado al consultar; no se inspeccionaron los recibos internos ni se asumió aprobación legal.
- [Alcance del siguiente candidato privado](docs/FINAL_PREFLIGHT_CHECKPOINT.md), 73d42f611d3443cf6aa5e8866d88ec9ac4d32e8b: matriz de aceptación exacta para las cinco fases, Windows aislado y ASUS. No es ejecución de pruebas.
- [Siguiente acción](NEXT_ACTION.md), 1ad1e3d1afc6a7b1957d2458a995aa74c2fa27e3: obtener privadamente native-inventory.json y native-provenance.json del paquete existente y clasificar los cuatro binarios sin origen coincidente; completar revisión de avisos, media y hashes. Confirmar versión y autorización de compilación con el propietario antes de crear otro paquete.

La instalación 1.0.1 permanece intacta. No se cambió código, versión, firma ni release_allowed=false; Ollama editorial, diarización e integraciones externas siguen pausados. Los commits de esta sesión son documentales con [skip ci]. No declarar cerradas las fases hasta validar el candidato y resolver los controles pendientes.

---

# MeetingSplit 1.0.1 — continuidad vigente, 29 de noviembre de 2026

La [entrega privada de Windows 1.0.1](docs/RELEASE_1_0_1.md) quedó instalada y el propietario confirmó que funcionó. El instalador y el portable corresponden a la compilación privada ya validada. Las integraciones posteriores de estabilidad, audio, editor y reproductor, diccionario, historial, Word/PDF, lotes, proveedores de IA y comprobaciones de empaquetado están en las fuentes de `main`. Para probarlas en conjunto como aplicación de Windows hace falta un candidato congelado identificado por su commit y sus hashes.

## Último avance verificado

- El checkpoint [38d4c1a](https://github.com/kl4ne/meetingsplit/commit/38d4c1aaecbcda464a44a62da1689007d93b0634) está en `feature/signed-update-verifier`. El [ensayo de Windows #46238895280](https://github.com/kl4ne/meetingsplit/actions/runs/46238895280) confirmó la corrección de importación de PowerShell para inspeccionar un ejecutable PE sin firma. Pasaron 73 pruebas focalizadas y 9 de navegador. Falta la aceptación positiva de un instalador con firma de confianza. El candidato Authenticode está en su [rama de verificación](https://github.com/kl4ne/meetingsplit/blob/79e504cb79d806f45120b0b3d08eb7f4963acde1/docs/SIGNED_UPDATE_CHECKPOINT.md).
- Se fusionó el [PR #19](https://github.com/kl4ne/meetingsplit/pull/19) en [`e8c1fd8`](https://github.com/kl4ne/meetingsplit/commit/e8c1fd89b1febce34266eb114af3abf49cb5f82a). Su [CI #46238841173](https://github.com/kl4ne/meetingsplit/actions/runs/46238841173) aprobó 632 pruebas de motor e integración, omitió 2, aprobó 17 de navegador y pasó las comprobaciones de versión. La auditoría Python no registró vulnerabilidades conocidas. La pantalla bilingüe de actualizaciones está deshabilitada y el estado local usa DPAPI de usuario en Windows. Ver [registro de actualizaciones](docs/SIGNED_UPDATE_CHECKPOINT.md).
- La [CI posterior #46239103323](https://github.com/kl4ne/meetingsplit/actions/runs/46239103323) aprobó 632 pruebas de motor e integración, omitió 2 y pasó las comprobaciones de versión.

## Continuación

Sigue [NEXT_ACTION.md](NEXT_ACTION.md) y las [comprobaciones de empaquetado](docs/FINAL_PREFLIGHT_CHECKPOINT.md). Reutiliza la evidencia existente de la 1.0.1 y registra por separado la evidencia del próximo candidato de Windows. La publicación pública sigue bloqueada en `qa/release_gate.json`. Ollama continúa como opción y las pruebas editoriales y de diarización siguen pausadas. La rama `fix/minutes-editorial-diagnostics` conserva el cierre histórico de minutas.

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

# Fase 2 — candidato de audio para revisión

Candidato de fuentes `integrate/audio-phase2` basado en main 0c6c675. [Registro de tareas](docs/PHASES_TASKS_21_80.md) conserva pruebas, decisiones y límites. Audio mejorado opcional WAV, cortes fijos o por pausas y copia de escucha de silencios revisados (PCM WAV mono/estéreo) separados de transcripción y ZIP original. Pruebas previas aprobadas; confirmar PR final antes de integrar. Calidad de voz humana y paquete físico/nativo pendientes. Ollama y diarización en pausa; diarización NO-GO documentado en `feature/speaker-alignment-offline` 7262284. Sin nueva versión, binarios ni publicación. Siguiente: cerrar validación de fuentes y avanzar herramientas de reunión (editor, reproductor) sin reactivar modelos rechazados automáticamente.

---

# ESTADO VIGENTE — estabilidad integrada en main

El [PR #10](https://github.com/kl4ne/meetingsplit/pull/10) fue fusionado tras la regresión final [46220521736](https://github.com/kl4ne/meetingsplit/actions/runs/46220521736) aprobada: 389 motor, 2 omitidas, 11 interfaz, 10 comprobaciones de versión y auditoría Python sin vulnerabilidades conocidas detectadas. Merge `8134ddbfb294c56ddfbffb59c1cf366539950e99`. La CI automática posterior [46220732588](https://github.com/kl4ne/meetingsplit/actions/runs/46220732588) está en curso al registrar este checkpoint. Código fuente 1.0.1 mejorado; los paquetes 1.0.1 ya instalados NO contienen estas correcciones y permanecen intactos. No se generó ejecutable, no hay release, `release_allowed=false`. La seguridad nativa, licencias y aceptación física siguen abiertas. No reiniciar Ollama. Leer [auditoría de estabilidad](docs/STABILITY_AUDIT_1_0_1.md), [seguridad nativa](docs/NATIVE_SECURITY_REVIEW_1_0_1.md) y [propuesta de hablantes](docs/SPEAKER_DIARIZATION_PROPOSAL.md). Siguiente: verificar CI de main y abrir rama independiente de diarización, comenzar por alineación sintética y evaluación de viabilidad sin descargar modelos ni alterar el motor actual. Las entradas inferiores son históricas.

---

# Integración de estabilidad pendiente — 1.0.1

El propietario autorizó continuar la auditoría de estabilidad. El candidato consolidado está en `integrate/101-stability`; su origen exacto y pruebas se conservan en `fix/101-zip-staging-audit` (46724d6). Leer [auditoría de estabilidad](docs/STABILITY_AUDIT_1_0_1.md) y [matriz de seguridad nativa](docs/NATIVE_SECURITY_REVIEW_1_0_1.md). Esta integración es de fuentes, no una entrega ni una nueva versión. El portable y Setup 1.0.1 instalados quedan intactos; Ollama opcional y sin nuevas pruebas editoriales. `release_allowed=false`. Próximo paso: PR y regresión final, sin fusionar hasta validar y revisar. Las secciones inferiores contienen el historial anterior.

---

# PUNTO DE CONTINUIDAD — 1.0.1

Leer primero el [registro 1.0.1](docs/RELEASE_1_0_1.md) y el [estado general](MASTER_STATUS.md). Este bloque sustituye los estados de rama y versión históricos debajo. El código 1.0.1 es el destinado a `main`; el instalador y el portable fueron entregados en privado y el propietario confirmó que instaló y usó la aplicación. La minuta con Ollama queda opcional y sin aceptación editorial. No reiniciar esos experimentos, activar la publicación de binarios o borrar el respaldo anterior.

---

# HISTÓRICO — 2026-11-28 — PAUSA EDITORIAL

**Leer primero [cierre técnico y reanudación futura](docs/MINUTES_FUTURE_HANDOFF.md).** El propietario decidió conservar Ollama y todo el código, pero detener las pruebas editoriales. No hay tarea activa, no eliminar funciones, no ejecutar más inferencias ni compilar/fusionar/publicar. El portable 0.8.19 de revisión permanece intacto y puede utilizarse con la casilla de minuta automática local con Ollama desmarcada. Editorial NO-GO; main 0.8.18; release_allowed=false. [Índice de evidencias](docs/MINUTES_EVIDENCE_INDEX.json) y respaldo de 25 ZIP originales entregado por separado. Todo lo siguiente es histórico; sus órdenes de continuar quedan suspendidas.

---

# MeetingSplit — punto de continuidad para el próximo chat

**Actualizado:** 2026-11-27. **Estado:** portable 0.8.19 ejecutado por el propietario en ASUS; GPU/export positivos, calidad editorial aún pendiente.

## Leer primero

Este archivo es la entrada canónica para reanudar el trabajo sin depender del historial del chat.

- [Plan de terminación y criterios de entrega](docs/MEETINGSPLIT_FINISH_PLAN.md): tareas pendientes, decisiones técnicas, pruebas, empaquetado y cierre.
- [Registro técnico de reparaciones](docs/MINUTES_REPAIR_CHECKPOINT.md): defectos, soluciones, incidencias y resultados históricos.
- [Evidencias y ejecuciones](docs/MINUTES_QA_LEDGER.md): commits, ejecuciones, artefactos, mediciones y límites de las pruebas.
- [Evaluación de aceptación editorial](docs/MINUTES_EDITORIAL_ACCEPTANCE.md): decisión vigente de calidad y entrega.
- [Estado general](MASTER_STATUS.md): incluye antecedentes del proyecto, no sustituye el checkpoint actual.

## Qué hacer al abrir una conversación nueva

1. Conectar GitHub y abrir el repositorio `kl4ne/meetingsplit`. Leer estos archivos desde la rama `fix/minutes-editorial-diagnostics`, no desde main. La documentación más reciente estará en el [PR #7](https://github.com/kl4ne/meetingsplit/pull/7), borrador.
2. Consultar el HEAD actual del PR, main y los últimos jobs de Actions indicados al final de este archivo. Leer el último checkpoint y la evaluación de aceptación. El run 46025742614 es histórico; no volver a tratarlo como activo.
3. Última fuente versionada validada por CI: `448a8502521192034e939145d43cc6b18b90898e` (359 pruebas de motor, 2 omitidas, 11 de navegador, auditoría de dependencias, run #46078498354). El checkpoint documental posterior no cambia el código. Main `de0f22a43a5a1f857ec5d47ded802037b2f34984` sigue en 0.8.18. No confundir CI con aceptación editorial; no fusionar main ni publicar.
4. Seguir el orden y los criterios de salida del plan. Si una prueba falla, examinar la respuesta y el código exactos, reproducir offline antes de repetir inferencia, corregir con regresiones y continuar. Si es posible avanzar con trabajo independiente, hacerlo sin cancelar la prueba activa. No quedarse en reportes de estado si hay una tarea ejecutable.
5. Al terminar cada bloque, actualizar este archivo (siguiente acción, HEAD, ejecución/artefacto y resultado verificado) y los registros relacionados. Guardar commits pequeños, con mensajes y evidencia. Mantener el historial; no reescribirlo.

## Objetivo del usuario

Entregar una aplicación Windows portable que genere un resumen ejecutivo sustantivo y una minuta profesional similar en utilidad a Owll, fiel a reuniones en español, inglés o ambos; no solo pasar validaciones de JSON. El usuario sufrió más de doce horas de iteraciones con Codex y versiones 0.8.6–0.8.18. Eligió continuar la reparación con ChatGPT; el usuario quiere avances concretos, aprovechar pruebas ya pagadas en tiempo y evitar compilaciones prematuras. Al finalizar esta reparación ha autorizado un número nuevo (objetivo 0.8.19, verificar disponibilidad). Prefiere continuar sin pausas innecesarias y trabajar durante Actions cuando no interfiera.

**No cambiar sin motivo:** Whisper/transcripción, soporte NVIDIA y CPU, audio y cortes, UI, ZIP organizado RESULTADOS_COMPLETOS, reanudación, privacidad local y dependencias ya verificadas. El modelo elegido sigue siendo Qwen3.5 9B; no sustituirlo por Qwen3:4B ni usar servicios de IA externos. No introducir servidores de pago ni gastos no autorizados. Los runners estándar utilizados son de un repositorio público; no prometer ausencia absoluta de costes por almacenamiento o futuras políticas. No solicitar una prueba del ASUS hasta disponer de un candidato que merezca esa comprobación. No pedir al usuario información ya disponible en GitHub.

## Estado actual en pocas líneas

- El motor nuevo está **integrado en el borrador PR #7**, no en main. `engine/job.py` selecciona `localized_editorial`; las estrategias históricas `reviewed` y `validated_editorial` siguen disponibles para comparación. El modelo y el servicio siguen locales.
- Prueba corta real integrada: 14/14 criterios automáticos (run 46015163014). Replay completo posterior: 9/9, cero registros de clasificación sin resolver en ese fixture (run 46025010689). Aún no equivale a una aceptación editorial independiente: redacción algo extensa y repetitiva, algunas frases poco naturales.
- Prueba larga repetitiva: 11/11 hechos esperados, pero falló requisitos de bloques vacíos y registros review. El replay contabiliza repeticiones sin borrar advertencias, la posterior presentación traduce cinco entradas y reduce siete temas a cinco. No presentar estos replays como una inferencia nueva del motor final.
- Prueba temática variada actual: run 46025742614, rama `qa/minutes-varied-long-0819`, SHA `67bda32ab4b73642caf04b13f26d9a658ef3f611`, 71 intervenciones distintas (54 descriptivas, 17 resultados), nueve temas, cronología de 2 h 15 min, **no** equivalente a 2 h 15 min de habla continua. Terminó con fallo de aceptación; véase último checkpoint y ledger. 16/17 hechos, 8/9 secciones, dos traducciones rechazadas.
- Falta un caso largo denso y variado, y validación del portable exacto en Windows/ASUS. El fixture histórico de 29 bloques no está disponible en el repositorio. No confundirlo con los otros casos.
- El propietario autorizó preparar el portable 0.8.19 de revisión con limitaciones. ZIP compilado y validado, disponible en artefacto QA 15236425376. `qa/release_gate.json` conserva `release_allowed: false`. No hay autorización de publicación pública ni de Setup.

**Siguiente acción concreta:** QA local aislado 7d747f7b3b9d68208eb8730fd52993b62168b3ff, #46099501926 verde (175 pruebas Windows, ZIP 15245021290 verificado), nuevo --claim-reuse reutiliza extracción reconciliada del ZIP original 0.8.19 con validación literal/metadatos, sin reextracción/audio, 16 intentos máximos, progreso por ventana, métricas de fallos. Paquete fuente verificado SHA interior c37f405b4af1dfae1f76d7774ddd6aad30dc460e4b41b1d73baf0179f7035a49; inspección real del ZIP original 273 filas/39 registros congelados/8 ventanas, 0 llamadas, hash original intacto. Siguiente: entregar herramienta separada; prueba local opcional con consentimiento explícito, enviar resultados privados para evaluar; no inferencia nueva hasta autorización. Consentimiento explícito local para live, sin forzar CPU ni cambiar modelo. No confundir completed con salida temática ni aceptación semántica. Full CPU #46097495438 falló ambos timeouts; reparación determinista e278a57b #46099113043 verde (77 tests, ZIP 15245035393, 18 gaps, plazo/restauración/diagnóstico correctos, cero temas por timeouts simulados). No repetir CPU ni audio, no exigir prueba hasta paquete verificado. 0.8.19 ASUS/default/main/GPU/Whisper/Qwen/gate intactos, no versión/installer/publicación. Leer checkpoint/ledger/plan/aceptación. Commit documental [skip ci].

## Reanudación verificada — 2026-11-28

PR #7 sigue abierto, draft, sin merge; HEAD comprobado antes de este checkpoint documental `3e4c51e39b02db366af91d72e412d1c5b10604e6`, main `de0f22a43a5a1f857ec5d47ded802037b2f34984`. Jobs de Actions #46078498354 (Windows y auditoría), #46099113043 y #46099501926 consultados de nuevo: todos completed/success, sin relanzarlos. El artefacto [15245021290](https://github.com/kl4ne/meetingsplit/actions/runs/46099501926/artifacts/15245021290) sigue disponible y corresponde al commit QA `7d747f7b3b9d68208eb8730fd52993b62168b3ff`. Guía exacta: [PRIVATE_CLAIM_QA.md](https://github.com/kl4ne/meetingsplit/blob/7d747f7b3b9d68208eb8730fd52993b62168b3ff/docs/PRIVATE_CLAIM_QA.md). Herramienta ya presentada al propietario en la conversación anterior; no hay resultado nuevo de --claim-reuse en ASUS verificado. Siguiente acción: recibir resultado privado de esa única comparación opcional si el propietario consiente explícitamente; si no la ejecuta, mantener el bloqueo editorial y no repetir CPU, audio ni extracción. No se inicia inferencia ni se altera el código en esta reanudación. No subir materiales privados ni su hash a GitHub. Sin promoción, nueva compilación, merge, publicación o cambio de versión. Los conteos CI y verificación de paquetes históricos permanecen en el ledger; no constituyen aceptación semántica.


## Owner-side frozen-extraction claim QA — 2026-11-28 — NO-GO

Owner completed explicitly consented private local comparison using QA source 7d747f7b3b9d68208eb8730fd52993b62168b3ff. Inspected all three returned files privately. Read-only preflight 273 rows, 2982 words, 39 reused records, 8 windows, no overbudget/empty blocks, zero calls. Live report matches Ollama 0.40.18 and pinned Qwen3.5:9b digest; 8 successful transport calls, no forced CPU, 608.002 s wall, original ZIP unchanged as reported by comparator. No fresh audio or extraction. Baseline vs candidate: 4197→4391 document words, 100→18 themes, 87→263 editorial gaps, 26 review records unchanged, two notices unchanged, uncited passages 2→0, 57 accepted claims. Five of eight windows had no accepted themes; theme counts [0,7,0,0,8,3,0,0], rejection counts [10,13,16,19,13,11,16,18]. Of 116 rejections, 115 nonliteral_quote, one unsupported_before; zero quote or period repairs. 14 of 18 headings neutralized; 45 distinct original IDs referenced by claims; only 8 of 314 source-accounting entries categorized editorial_citation, 274 existing_gap, 32 structured_or_review. This is structural accounting, not semantic coverage. Manual private reading also found accepted meaning/agent/modality distortions, ASR noise promoted to substantive claims, repeated themes and key material absent from narrative; executive overview is a title inventory, not synthesis. Acceptance false; regression relative to previous contextual QA; no claim GPU utilization independently measured. Raw rejected model responses were not present in supplied files, so exact reason for each mismatch cannot be reconstructed. No private excerpts, names, source IDs or hashes included in this public checkpoint.

Next action (supersedes previous instruction to request local test): do not ask owner to repeat unchanged run. Investigate offline a separate claim-level source-ID referencing arm, where exact original evidence is resolved by code, not retyped by the model; distinguish ID resolution from semantic support, keep strict membership/duplicate checks, operational/quantity/negation guards, interruption/review preservation, and do not count whole-row reference as full semantic coverage. Existing row-level contextual experiment already used IDs, so this is not a proven semantic fix; compare granularity and quality using invented examples and negative controls. Design bounded substantive global synthesis and separate review presentation only after grounding is established; no hidden omissions or automatic approval. No new inference until focused tests and justified plan; no CPU replay, audio, extraction, portable/default/main/version changes, merge, installer or release. Record evidence after each block; release gate remains false.


## Owner time constraint — 2026-11-28

Owner states that if the minutes problem is not resolved today, he will consider removing Ollama and using MeetingSplit for audio splitting only. This is a conditional consideration, NOT authorization to uninstall Ollama, remove features, merge, release or modify the owner machine. Stop open-ended claim/regex experiments and do not request another owner run without demonstrated material benefit. Historical direct API comparison #45951175096 already failed editorial acceptance (one call 193.829s, invented budget allocation; pipeline five calls 891.066s, semantic defects); do not repeat unchanged. If a materially distinct simplified candidate can be justified, require a single bounded comparison against a frozen independent reference, substantive summary and fidelity of outcomes/qualifiers, no false facts, and clear stop on failure; no new package until actual quality evidence. Otherwise recommend stopping editorial development and preserving working audio/export and optional transcription pending owner decision. Current portable, model, main and release gate unchanged. No new inference or code change in this checkpoint.


## Final bounded editorial attempt — 2026-11-28

Owner authorized continuing under the same-day stop constraint. Created isolated branch `qa/minutes-final-bounded-0819` from `deb339dd6d398ec922963a9c2f59f79f849f0d17`; QA script `aaa30b86f63c71b4c515166f89d24249c257ef1b`, workflow/head `d06c770ce213af6cbc7de07824ac23d14e7bfaee`. [Run #46142308455](https://github.com/kl4ne/meetingsplit/actions/runs/46142308455) confirmed queued. One new generation only, no retry, 300s per-call nominal bound, pinned Ollama 0.40.18 and Qwen3.5:9b digest, CPU synthetic short fixture reused from earlier direct A/B #45951175096 for comparability; no re-run of either historical arm. New prompt compact, full transcript with manually frozen modality labels, natural executive prose and thematic detail only, separate deterministic outcomes appended; no quote reproduction/claim schema. Reference withheld from model; frozen outcome presentation is manual fixture oracle, not proof of extraction or production integration. Offline structural preflight before model download; raw output, candidate, rubric, reference, metrics in artifact. Manual independent review of BOTH prose sections against source/reference mandatory; structure green is not acceptance. If output is materially deficient or timeout, stop rather than launch another experiment. If it passes, evaluate whether it warrants integration; not long-meeting/ASUS acceptance. No private data or new owner trial, audio, extraction, version, portable, default, main, Setup, release or uninstall changes. Next: read actual run result and artifact, record go/no-go. No automatic follow-on inference.


## Final bounded editorial QA — completed, NO-GO — 2026-11-28

Run #46142308455 / job 140970732638 completed success; exact QA head d06c770ce213af6cbc7de07824ac23d14e7bfaee. Artifact 15262042793 downloaded and independently opened, SHA-256 1debda87f88ccb9fcc4d133672a2aef92346cc33e0c1a411631b7bb1b4bcd229, ZIP CRC clean, all seven files inspected. Actual result: one CPU model request, 131.539 seconds, 410 words, structure_pass=true, semantic_acceptance=false. Natural prose improved relative to claim-local QA, and deterministic manually frozen outcomes preserved, but independent comparison with source and reference FAILS: budget USD 2,400 omitted entirely; summary falsely says the team agreed to prepare examples although source states discussion only; detail converts discussion into instruction, changes April workshops to this month and monthly Saturday practices to this week, adds exclusivity; correct appended notices contradict prose. Summary omits the assigned inventory task and unresolved materials question; detail and summary repeat some narrative. No new private content, no owner execution. This is a synthetic 12-row short case with oracle labels and outcomes, not production end-to-end. Per owner's time constraint and predefined stop rule, stop editorial experimentation here; do not start another run, retry, build, merge or promote candidate. Recommend retaining working audio splitting/export (and optional transcription only if owner wants it). Removing or uninstalling Ollama requires explicit owner decision; no feature removal, default/main/version or portable changes authorized or performed. Release gate remains false. Next action is owner decision on scope, not more editorial experiments.


## Owner decision — retain optional Ollama, stop editorial experiments — 2026-11-28

Owner explicitly declines removal of Ollama or the minutes implementation, to allow future improvements. Requests a with/without Ollama switch if not already present. Verified `ui/index.html` (settings, MINUTAS E INTELIGENCIA ARTIFICIAL, unchecked checkbox `local-summary`, label 'Minuta automática local con Ollama'), `ui/app.js` (`data.local_summary=data.action!=='split' && el('local-summary').checked`; disabled for split-only), and `engine/job.py` (only `_generate_minutes` after transcription when `config.get('local_summary',False)`, otherwise `summary_status=not_requested`; split-only excludes summary). All three blob SHAs match exact portable review source 448a8502521192034e939145d43cc6b18b90898e. Existing switch meets request for new jobs, so no duplicate control/code changes or rebuild needed. For audio and transcription without Ollama select Dividir + Transcribir and leave checkbox unchecked; Solo dividir disables the checkbox and uses neither transcription nor minutes. Checking the option or explicitly retrying an existing minutes job may invoke Ollama; an already-running external Ollama service is not stopped by this switch. No new runtime test performed; source equivalence verified. Preserve Ollama and all work, no further editorial experimentation at present, no uninstall, merge, installer or public release. Editorial gate remains NO-GO. Current owner portable unchanged; next steps only as requested by owner.
