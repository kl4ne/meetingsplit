# Meeting Split 1.0.1 — registro de integración y validación

Alcance: código fuente de Windows 1.0.1 para la rama `main`. El instalador y
el portable ya entregados son la misma versión; no se publican binarios,
grabaciones, transcripciones, archivos de reuniones, claves ni enlaces de
entrega privada en esta integración. No se abre el control de distribución
pública en `qa/release_gate.json`.

## Cambios y uso

- **Audio.** Se conserva el motor de cortes de la versión anterior. `Solo dividir`
  no transcribe ni llama a Ollama. `Dividir + Transcribir` usa Faster-Whisper;
  deja desmarcada **Minuta automática local con Ollama** si no quieres generar
  una minuta local.
- **Dos transcripciones.** `TRANSCRIPCION_COMPLETA.txt` conserva su formato y
  sus marcas. `TRANSCRIPCION_SIN_MARCAS.txt` es una salida adicional: omite
  marcas y encabezados generados, pero no borra números que se dijeron en
  la grabación. Ambas están bajo `Transcripciones` en el ZIP, junto con las
  exportaciones existentes donde corresponda.
- **Minuta opcional.** La aplicación ordena los segmentos transcritos, crea
  la transcripción completa con marcas y la separa en bloques de texto para
  Ollama. Esos bloques no equivalen a los cortes del audio. Ollama recibe
  texto e información de referencia temporal, no MP3 ni el TXT sin marcas.
  No se ha demostrado que las marcas sean la causa de los fallos de la
  minuta. Se conserva Qwen3.5 9B y la calidad editorial sigue **sin aprobar**.
- **Windows.** Se ajustó el cierre de la ventana de prueba Qt WebEngine para
  liberar la vista dentro del bucle de eventos. El control de instalación
  verifica el inicio y cierre nativo y la coincidencia de archivos con el
  portable. Se sincronizó la versión 1.0.1 en Python, la interfaz bilingüe,
  los recursos de Windows, el empaquetado y el instalador.

## Evidencia y trazabilidad

| Fecha (UTC) / prueba | Resultado |
| --- | --- |
| 28–29 nov. 2026 — [primer CI 1.0.1](https://github.com/kl4ne/meetingsplit/actions/runs/46203473026) | No generó paquetes: 355 pruebas correctas, 2 omitidas y 4 aserciones todavía fijadas en 1.0.0. Se actualizó la expectativa de versión, no se deshabilitaron las pruebas. |
| 29 nov. — [CI Windows de entrega](https://github.com/kl4ne/meetingsplit/actions/runs/46204999395) | 359 correctas, 2 omitidas. Instalación limpia, reinstalación de la misma versión, desinstalación, preservación de datos externos, archivos instalados iguales al portable, autodiagnóstico sin red, pintado al abrir/maximizar/restaurar y cierre nativo correcto. Los artefactos de entrega se cifraron antes de subirlos. |
| 29 nov. — aplicación Windows 1.0.1 ya empaquetada, datos sintéticos y procesamiento local | División de aproximadamente 1 h en 5 MP3 y de aproximadamente 4 h en 18 MP3. Verificación de la continuidad con el original: correlación mínima por ventana de 100 ms de 0.999918 y 0.999501, respectivamente, sin pérdidas ni silencios añadidos detectados en esos casos. MP3 es con pérdida: no se afirma igualdad de bytes PCM ni garantía universal. |
| 29 nov. — transcripción de voz sintética en el portable exacto | 25.213 s, 5 segmentos, Faster-Whisper `small` en CPU, sin Ollama ni Internet. Se preservaron números pronunciados en el texto limpio. Se verificaron las dos exportaciones TXT y su contenido dentro del ZIP. |
| 29 nov. — confirmación posterior a la entrega | El propietario informó que descargó e instaló 1.0.1 y que le funcionó bien en su equipo; no detalló qué pruebas hizo. |

Fuente base del empaquetado:
[`1ee5b20`](https://github.com/kl4ne/meetingsplit/commit/1ee5b208690fbe0e92d369b84f61fb8fdc8a55f9).
Se aplicaron el parche de aplicación (SHA-256
`61f0f37271a2600ca33893d3b9ccf4f4ee4f476c7845e3f1c14c37fa18f3e7c8`)
y el de expectativas de versión (SHA-256
`827728b84995b7c8b6819889f72f03ff45c585a2f297a89f3e6c0a9b1957def9`)
del [commit de QA `ffe5b19`](https://github.com/kl4ne/meetingsplit/commit/ffe5b19a353e41dbd557cfa9a5b612b28b9c99df).
La integración materializa esos parches como código mantenible; no incorpora
los workflows extraordinarios de pruebas editoriales o de empaquetado
privado. La integración de fuentes no vuelve a compilar ni cambia los
paquetes ya instalados.

## Límites y siguientes pasos

Las pruebas largas de 2 h y 3 h corresponden a **1.0.0**, no a la versión
exacta 1.0.1. Conservar el paquete anterior como respaldo privado; no
reinstalarlo sobre una sesión ni borrar datos de la reunión. No se
certificaron la cancelación interactiva del instalador o la actualización
desde 0.8.5, GPU en el runner, CUDA y Ollama en el equipo real con esta
versión exacta, SmartScreen/firma ni redistribución general. La reducción
de estéreo a mono puede afectar señales con canales en oposición de fase.

El [cierre de Ollama](MINUTES_FUTURE_HANDOFF.md) y el
[registro de pruebas editoriales](MINUTES_QA_LEDGER.md) conservan los
resultados, incluidos los fallos. No repetir esas pruebas ni iniciar la
evaluación de un servicio alternativo sin que el propietario reactive ese
trabajo. Distribuir públicamente binarios de Windows es un paso separado.
