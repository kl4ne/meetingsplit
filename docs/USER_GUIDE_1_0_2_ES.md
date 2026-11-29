# MeetingSplit 1.0.2 — guía de operación y recuperación privada

Referencia: fuente congelada ab3f9169a245af1d70050d79583104a9d1807aee, compilación privada 46264198481. No es una guía para reinstalar o publicar el software.

## Trabajo habitual

1. En Inicio, elige ES si deseas español; Importar audio permite seleccionar MP3, M4A, WAV, AAC, FLAC u OGG y una carpeta local de datos/resultados.
2. Configuración: selecciona Solo dividir, Solo transcribir o Dividir + Transcribir. Elige idioma, duración máxima de fragmentos, solapamiento y formato de salida. Para transcripción, conserva el modelo y configuración NVIDIA que ya funcionan en el equipo.
3. Si no necesitas una minuta local, deja desmarcada Minuta automática local con Ollama. Los perfiles ChatGPT/Gemini/Otra IA son únicamente para exportación manual: no conectan a servicios ni envían archivos. No habilites opciones de actualización.
4. Procesamiento: Iniciar procesamiento. Espera a que termine antes de mover el original o los resultados. En Resultados abre la carpeta de trabajo o el ZIP organizado. La transcripción con marcas conserva referencias; la versión sin marcas conserva números pronunciados.

## Audio avanzado

En Configuración > Opciones avanzadas de audio, elige corte inteligente por pausas o duración fija. Normalización WAV y reducción de ruido son copias derivadas, no modificaciones del original ni de la entrada de transcripción. La reducción de ruido puede afectar voz débil. El plan de revisión de silencios no elimina audio automáticamente. En Resultados, Crear copia de escucha revisada permite confirmar intervalos y seleccionar el WAV PCM original validado. Conserva el mapa temporal y el original; no sustituir la fuente de transcripción por la copia acortada. Las copias WAV pueden requerir espacio considerable.

## Edición y documentos

Abre el editor desde Resultados de una transcripción terminada. Busca segmentos y corrige texto; las marcas temporales y orden permanecen fijos. Guarda una nueva revisión y conserva la anterior. El diccionario propone sustituciones literales manuales; comprueba y confirma antes de guardar. El reproductor sincronizado acepta el original WAV PCM verificado, no todos los formatos comprimidos. Exporta Word y opcionalmente PDF buscable; el PDF admite el conjunto latino cubierto por sus fuentes (español/inglés). Si hay caracteres no admitidos, usa Word. Las revisiones y exportaciones no reescriben la transcripción original, el ZIP ni regeneran automáticamente la minuta. Historial de reuniones permite reabrir resultados completos desde la carpeta local.

## Lotes y recuperación

- Procesar varias grabaciones: selecciona hasta 100 archivos distintos. Se procesan secuencialmente; no hay cargas simultáneas de modelos ni minutas locales automáticas en el lote.
- Cancelar procesamiento: espera a que el programa confirme el cierre; no finalices el proceso desde el Administrador de tareas salvo que no responda. No borres archivos parciales ni manifiestos.
- Continuar trabajo: selecciona el trabajo interrumpido y conserva el archivo original, su configuración y carpeta. No renombres ni edites las salidas registradas antes de reanudar. Si hay discrepancias, no fuerces la recuperación ni sobrescribas el resultado.
- Colas guardadas: abre la cola y solicita explícitamente continuar. Se verifican los trabajos completos antes de omitirlos; un resultado faltante o alterado requiere revisión. No borres la cola ni sus carpetas. La existencia del ZIP en un lote no es una verificación criptográfica de todo el ZIP.
- Si falta espacio, libera espacio fuera de las carpetas del trabajo y conserva el original. En caso de error, anota la acción, el mensaje y la fase. No compartas grabaciones o transcripciones privadas para diagnosticar.

## Respaldo y límites

Conserva instaladores privados 1.0.1 y 1.0.2, sus recibos y una copia de los datos fuera de la carpeta de instalación. No borres modelos ni reinstales si la aplicación funciona. No ejecutes Setup durante un trabajo. La prueba aislada del instalador cubrió instalación limpia, reinstalación de la misma versión y desinstalación; no demuestra todos los escenarios de actualización desde 1.0.1. No hay actualizador operativo, firma de producción, API directa ni aceptación editorial de Ollama o diarización. No publicar. El propietario informó uso satisfactorio y NVIDIA rápido; los tiempos comparativos y pruebas físicas individuales no están documentados.
