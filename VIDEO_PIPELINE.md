# Línea de tiempo, composición y exportación

**Vigencia de F3.1.** El JSON de ejemplo y el proxy apaisado de este documento son históricos. La implementación consume los esquemas y fixtures de [F3.1](PHASE_3_1_IMPLEMENTATION_REPORT.md). Para la PoC vertical rigen 1080×1920 y proxy 540×960, composición RGB con alfa recto y conversión explícita a BT.709 según [V2.1](ARCHITECTURE_V2.1.md). El contrato deriva inicios, duración maestra y duración de cada base desde escenas y transiciones.

## Contrato editorial

`timeline.json` es la fuente de verdad del montaje. Cada ejecución materializa una instantánea inmutable con su revisión, los hashes de fuentes y activos y las versiones de herramientas. Los motores reciben una escena o capa con su reloj local y devuelven un manifiesto con el formato real. El siguiente ejemplo describe un primer plano de Remotion, seguido de una escena HyperFrames con un rótulo transparente producido por Remotion.

```json
{
  "schemaVersion": 1,
  "projectId": "demo",
  "revision": 1,
  "canvas": {"width": 1920, "height": 1080, "fps": {"num": 30, "den": 1}},
  "colorProfile": "sdr-bt709",
  "durationFrames": 240,
  "designRef": "design/tokens.json",
  "scenes": [
    {"id": "intro", "startFrame": 0, "durationFrames": 90, "layers": [
      {"id": "intro-bg", "engine": "remotion", "entry": "Intro", "startFrame": 0,
       "durationFrames": 90, "z": 0, "alpha": "opaque", "props": {}}
    ]},
    {"id": "demo", "startFrame": 90, "durationFrames": 150, "layers": [
      {"id": "main", "engine": "hyperframes", "entry": "demo/index.html", "startFrame": 0,
       "durationFrames": 150, "z": 0, "alpha": "opaque", "props": {}},
      {"id": "label", "engine": "remotion", "entry": "LowerThird", "startFrame": 24,
       "durationFrames": 66, "z": 10, "alpha": "straight", "props": {"title": "Demostración"}}
    ]}
  ],
  "audio": [
    {"assetId": "narration-v1", "role": "voice", "startFrame": 90,
     "sourceInSample": 0, "durationSamples": 240000, "gainDb": 0}
  ]
}
```

- Frames enteros y rangos semiabiertos `[inicio, inicio + duración)`. El inicio de una capa es relativo a la escena. El rótulo ocupa los frames globales `[114, 180)`. Cada capa ocupa el lienzo completo y el valor `z` fija el orden. Su posición interna forma parte de la composición. El MVP valida escenas contiguas, capa base opaca y recortes sin desbordamiento. Las transiciones entre escenas se añaden después como operaciones explícitas con duración y política de solapamiento.
- Convertir `frame × den / num` al tiempo de HyperFrames en el límite del adaptador, con tolerancia de serialización comprobada por frames reales. Para audio de 48 kHz, calcular índices desde el tiempo absoluto `round(frame × den × 48000 / num)` y usar la diferencia entre límites para longitudes. Evitar sumar duraciones redondeadas. El esquema admite FPS racionales, pero el perfil inicial acepta únicamente 30/1 hasta validar cada motor.
- `design/tokens.json` define colores, fuente local y pesos, escala tipográfica, espaciado, márgenes seguros, curvas de animación y duraciones en frames. El adaptador React consume tokens tipados y el adaptador HTML genera variables CSS y parámetros de animación. El mismo nombre de curva no garantiza el mismo movimiento si un motor usa un *spring*. Validar poses en frames de referencia y mantener versiones de los archivos tipográficos.
- El registro multimedia resuelve `assetId` a revisión y hash. Las referencias se materializan en staging como archivos locales. La instantánea incluye el árbol de dependencias de escena, propiedades, semillas y metadatos. Fijar navegador y fuentes y controlar recursos remotos, temporizadores y aleatoriedad durante el render.

## Pasos de producción

| Paso | Entrada y salida |
| --- | --- |
| 1. Ingesta | `ffprobe` obtiene características. Registrar fuente y derivados por hash. Crear proxies y extraer audio cuando corresponda. Conservar originales y anotar procedencia y derechos de uso. |
| 2. Validación | Validar esquema, IDs, referencias, compatibilidad del perfil y dependencias. Compilar el plan por escena/capa con la duración y parámetros efectivos. |
| 3. Previsualización | Usar Remotion Studio o Player para React y `hyperframes preview` para HTML. Para revisar una escena híbrida o el corte completo, componer un proxy de 960×540 con las mismas posiciones temporales, FPS y audio. Registrar miniaturas con IDs y frames. |
| 4. Render | Cada adaptador devuelve una secuencia PNG numerada desde 0 o un intermedio aceptado por perfil, más el manifiesto con dimensiones, FPS, cantidad de frames, alfa y perfil de color. Las capas del fixture se entregan sin audio. Capturar errores del motor y comprobar completitud antes de publicar. |
| 5. Composición | Interpretar cada secuencia a su FPS, normalizar tamaño, PTS y gestión de color. Componer con `overlay` en orden `z`. Usar intervalos explícitos y configurar `eof_action` y `repeatlast` para que el último frame de una capa no permanezca visible. Concatenar las escenas con el filtro `concat` sobre streams normalizados de PTS inicial 0. |
| 6. Mezcla y entrega | Recortar, alinear y mezclar voces, ambiente, música y efectos en un único reloj. Si una escena trae audio, registrarlo como pista explícita. Conformar la mezcla a la duración objetivo y multiplexar una sola vez. Perfil inicial MP4 H.264/AAC, CFR 30, imagen BT.709 SDR `yuv420p`, audio estéreo 48 kHz. Conservar el informe y el manifiesto del máster. |

Usar secuencias PNG RGBA como referencia de interoperabilidad. ProRes 4444 puede reducir el número de archivos tras comprobar que el codificador y decodificador preservan alfa y color. Para VP9 con alfa, comprobar el decodificador concreto y la composición sobre fondos de contraste. Un `pix_fmt` opaco reportado por `ffprobe` no basta para determinar si WebM contiene alfa. Las capturas RGB de navegador se transforman según su perfil de origen al entregar BT.709, con rango y etiquetas coherentes. [Remotion renderFrames](https://www.remotion.dev/docs/renderer/render-frames) · [Render transparente de HyperFrames](https://github.com/heygen-com/hyperframes/blob/main/docs/guides/rendering.mdx) · [Filtros FFmpeg](https://ffmpeg.org/ffmpeg-filters.html)

## Caché e invalidación

La clave de una capa incluye el código y dependencias transitivas, propiedades canonizadas, duración y FPS, resolución, tokens, fuentes, activos, perfiles y versiones de motor, navegador y herramientas relevantes. Excluir el inicio global si el adapter recibe solo tiempo de escena. La clave de la escena añade los hashes de capas, orden, posiciones y receta de composición. La clave del máster añade la secuencia de escenas, audio, subtítulos, política de color y perfil de exportación. Mover una escena puede reutilizar sus frames y regenerar el montaje. Cambiar una fuente invalida solo los elementos que la usen. Distinguir caché de proxy y de máster.

Renderizar en staging por intento y verificar hash, manifiesto y estado de reserva antes de publicar. Compartir resultados por hash, nunca sobrescribir un artefacto aprobado y evitar que la limpieza borre archivos referenciados. Un trabajo abortado queda reanudable por capas válidas. Medir el costo de disco de PNG antes de adoptarlo para material largo.

## Control de calidad y audio futuro

- **Puertas automáticas.** Verificar decodificación completa, dimensiones, FPS de presentación, recuento exacto de frames, timestamps, perfil de color, resolución de activos y presencia de audio requerido. Validar duración de la mezcla PCM a nivel de muestra antes de codificar AAC. En entrega, comprobar el desfase con una tolerancia inicial de un frame y tener en cuenta el *encoder delay*. El fixture incluye destello y tono en puntos conocidos al comienzo y al final.
- **Calidad perceptual.** Revisar clipping, nivel LUFS y true peak según el perfil acordado. Objetivo inicial de prueba de −16 LUFS integrados y techo de −1 dBTP, configurable para la plataforma de destino. Usar alertas de silencio, cuadros negros y cuadros congelados con excepción editorial. Comprobar ortografía, márgenes seguros, legibilidad, mezcla y contraste sobre fondos claro y oscuro. Comparar frames de referencia y revisar las diferencias que afecten al diseño. [ffprobe](https://ffmpeg.org/ffprobe.html) · [FFmpeg loudnorm](https://ffmpeg.org/ffmpeg-filters.html#loudnorm)
- **Entrega de QA.** Guardar el informe estructurado, un proxy, hojas de contacto, versión de timeline y referencias a los hallazgos por escena y frame. Una revisión humana confirma decisiones creativas y excepciones.
- **Fish Speech y Whisper.** Adaptadores locales futuros mediante trabajos separados. Fish Speech recibe el texto y un preset autorizado y registra WAV, versión y parámetros, sujetos a derechos de voz y licencia de código y pesos. Whisper recibe audio local y publica segmentos con tiempos y archivos SRT/VTT. Guardar los tiempos contra la pista fuente y convertirlos al reloj del timeline al montar. Ambos quedan desacoplados de MCP y de las suscripciones de los agentes. Validar instalación, memoria, GPU o CPU y licencia del release seleccionado. [Fish Speech](https://github.com/fishaudio/fish-speech) · [Licencia](https://github.com/fishaudio/fish-speech/blob/main/LICENSE) · [Whisper](https://github.com/openai/whisper)
