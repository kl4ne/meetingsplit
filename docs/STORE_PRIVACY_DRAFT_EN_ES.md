# MeetingSplit — privacy policy / política de privacidad (DRAFT / BORRADOR)

Status: private review only, 29 November 2026. Not published or approved for certification. Scope: actual 1.0.2 functionality, not experimental diarization or future update/API features. Owner must approve publisher identity and privacy contact before publication.

## English

MeetingSplit processes audio files you select to split recordings, transcribe speech, edit transcripts and export meeting materials. Recordings may include voices, names, personal or sensitive information of meeting participants. Use the application only with the permissions and legal basis appropriate to your recordings.

**Local data.** Audio, transcripts, subtitles, minutes, exports, revisions, recovery information and optional component/model files may be stored in your selected internal data folder. Preferences are stored locally. MeetingSplit's processing is designed to run on your computer, not on a developer-operated transcription service. The program does not promise encryption of ordinary output files or secure erasure. Protect your device and backups with suitable access controls and disk encryption. Other users or applications with access to your files may be able to read them.

**Internet connections.** Downloading speech models, optional NVIDIA libraries, Ollama or its model requires internet access when the required files are absent. The providers and download hosts may receive network and request metadata such as IP address and requested resource. Downloading components is distinct from processing your recording. Optional local Ollama minutes use a loopback service; MeetingSplit may reuse a separately installed local Ollama service, which is independently configured and governed by its provider. The managed local service disables cloud mode. Manual AI export profiles prepare material for you to share yourself; sending exported material to an external AI service is your choice and subject to its privacy terms. Opening the optional PayPal payment link takes you outside the application; PayPal handles that interaction under its own terms. The private custom update channel is disabled in 1.0.2.

**Control and retention.** Choose the source files, destination, processing mode and optional components. You can inspect and manage outputs through the results and history features and your file manager. Data remains until you remove it; uninstalling the base program does not automatically remove the selected data folder. Back up files you wish to retain before deleting data, models or recovery information. Avoid sharing recordings or transcripts in support requests. Review participant permissions before exporting or disclosing their information.

**Contact and changes.** [Publisher legal identity and verified privacy contact to be supplied by owner.] This policy must be reviewed when data handling changes. Windows, optional providers and external services have their own policies.

## Español

MeetingSplit procesa los archivos de audio que seleccionas para dividir grabaciones, transcribir voz, editar transcripciones y exportar materiales de reuniones. Pueden contener voces, nombres y otros datos personales o sensibles. Utiliza la aplicación con los permisos y la base legal correspondientes.

**Datos locales.** Los audios, transcripciones, subtítulos, minutas, exportaciones, revisiones, información de recuperación y componentes o modelos opcionales pueden guardarse en la carpeta interna que seleccionas. Las preferencias se guardan localmente. El procesamiento está diseñado para ejecutarse en tu equipo, no en un servicio de transcripción operado por el desarrollador. No se promete cifrado de los resultados ordinarios ni borrado seguro. Protege el equipo y los respaldos con controles de acceso y cifrado de disco adecuados. Otros usuarios o aplicaciones con acceso a tus archivos podrían leerlos.

**Internet.** Si faltan los archivos necesarios, descargar modelos de voz, bibliotecas NVIDIA opcionales, Ollama o su modelo requiere conexión. Los proveedores y servidores pueden recibir metadatos de red y solicitudes, como dirección IP y recurso solicitado. Las descargas son distintas del procesamiento de grabaciones. Las minutas opcionales de Ollama usan un servicio local de loopback; MeetingSplit puede reutilizar una instalación local independiente de Ollama, cuya configuración y condiciones son propias. El servicio administrado desactiva el modo nube. Los perfiles de exportación para IA preparan material para que tú decidas compartirlo; enviarlo a otro servicio queda sujeto a sus condiciones. El enlace opcional de PayPal abre un servicio externo que aplica sus propias políticas. El actualizador privado está deshabilitado en 1.0.2.

**Control y conservación.** Seleccionas los archivos, destino, modo de procesamiento y componentes opcionales. Puedes consultar y administrar resultados desde las funciones de resultados e historial y el explorador de archivos. Los datos permanecen hasta que los elimines; desinstalar el programa base no elimina automáticamente la carpeta de datos seleccionada. Respalda los datos que quieras conservar antes de borrar archivos, modelos o información de recuperación. Evita compartir grabaciones o transcripciones en solicitudes de soporte. Verifica los permisos de participantes antes de exportar o divulgar información.

**Contacto y cambios.** [Identidad legal del editor y contacto de privacidad verificado pendientes de confirmación por el propietario.] Revisar esta política cuando cambie el tratamiento de datos. Windows, proveedores opcionales y servicios externos tienen sus propias políticas.

## Internal certification checklist — do not publish this section

Microsoft Store Policies v7.20 section 10.5 requires a privacy-policy URL for Win32 products and secure handling of personal information. Source: https://learn.microsoft.com/en-us/windows/apps/publish/store-policies (checked 2026-11-29). Not certification clearance.

- Confirm publisher and contact, select public HTTPS hosting, review applicable laws; no public URL created.
- Review 10.5.4 encryption for local personal data: ordinary exported files are not demonstrated encrypted; disclosure alone does not resolve the requirement. Determine suitable design and certification acceptance before release.
- Review explicit consent for sensitive content (10.5.5), participant consent, withdrawal and disclosures. File selection and optional component consent are not automatically equivalent to all required consent.
- Audit model download behavior, native/third-party telemetry and existing Ollama reuse before any absolute no-transmission claim. Do not claim network-wide zero traffic. Verify the managed loopback path and local-only model restriction in actual package.
- Review payment-link eligibility and any applicable Store payment policy separately.
- Revisit this draft when diarization, cloud APIs or updates change scope. No new feature assumed present.
- Source evidence: docs/USER_GUIDE_1_0_2_ES.md; docs/OPTIONAL_COMPONENTS.md; desktop/storage.py; desktop/main.py; desktop/update_dialog.py; desktop/component_setup.py; engine/transcription.py; engine/ollama.py; desktop/components.py; tests/test_audit_minutes_privacy.py. Draft is a source review, not complete traffic or legal audit.
- release_allowed=false.
