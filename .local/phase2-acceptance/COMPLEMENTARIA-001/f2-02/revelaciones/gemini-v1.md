# F2-02 · Propuesta técnica independiente · Gemini Hydrogen (C2)

- **Actor MCP:** `gemini`
- **Modelo:** Gemini Hydrogen
- **Turno:** C2
- **Nonce privado (anti-adivinanza):** `9f4c2a7e81d04b63a5e91c7d3b208f64`

## 1. Pregunta común y escenario evaluado

Intercambio local de una capa sintética SDR de **240 frames a 30 FPS y 1080×1920** (8 s), con transparencia (alfa 0, parcial y 1) sobre fondos claro y oscuro, entre **Remotion** y **HyperFrames**.

## 2. Supuestos explícitos y estado experimental

- **Estado de comprobación en estación:** en C2 **no se han ejecutado renders ni pruebas locales** de Remotion, HyperFrames ni FFmpeg. Por tanto, ninguna opción se declara disponible en la estación hasta comprobarla; todas las evaluaciones de soporte de códecs, tiempos y tamaños son **hipótesis técnicas** basadas en el formato, distinguidas de las propiedades estructurales deterministas.
- **Requisitos del caso:** preservación sin pérdida (o sin degradación observable) de RGB y canal alfa en rango SDR (BT.709 / sRGB), correspondencia exacta 1:1 de los 240 frames (`0..239`) y diagnóstico reproducible ante fallos.

## 3. Comparación de alternativas

| Criterio | Opción A: Secuencia PNG RGBA (8-bit o 16-bit) | Opción B: Intermedio de vídeo sin pérdida con alfa (p. ej. FFV1 `bgra`/`yuva444p` en MKV o ProRes 4444 en MOV) | Opción C: Vídeo RGBA sin compresión (raw AVI/MOV) |
| --- | --- | --- | --- |
| **Compatibilidad Remotion ↔ HyperFrames** | **Alta (hipótesis):** ambos motores operan sobre frames discretos e integración con Chromium/FFmpeg; PNG RGBA es universal en web/canvas y FFmpeg. | **Media (hipótesis):** depende de que ambos motores y el build local de FFmpeg soporten el mismo códec, contenedor y pixel format con alfa (p. ej. `yuva444p10le` o `bgra`). | **Media-baja (hipótesis):** pesado en I/O y propenso a diferencias de cabecera/endianness o *stride* entre lectores. |
| **Fidelidad de alfa y color** | **Muy alta (estructural):** sin submuestreo cromático (4:4:4 RGBA completo), sin artefactos temporales; requiere fijar explícitamente alfa *straight* vs *premultiplied* y perfil sRGB/BT.709. | **Alta si es RGB/4:4:4 sin pérdida (hipótesis):** FFV1 `bgra` conserva RGBA exacto; `yuva444p` introduce conversión RGB↔YUV que puede causar redondeos ±1 LSB; ProRes 4444 es *visually lossless* (no matemáticamente sin pérdida). | **Exacta en bits (estructural)** si no hay conversión de espacio de color, pero requiere etiquetado explícito. |
| **Correspondencia frame a frame** | **Determinista (estructural):** 240 archivos numerados (`frame_0000.png`..`frame_0239.png`) eliminan deriva de PTS, CFR/VFR y errores de *seek*. | **Dependiente de muxer/demuxer (hipótesis):** un PTS inicial desplazado o redondeo de `time_base` a 30 FPS puede desfasar un frame. | **Media (hipótesis):** depende del contenedor y cabecera de FPS. |
| **Diagnóstico de fallos** | **Óptimo:** cualquier frame defectuoso (alfa 0/parcial/1) se inspecciona directamente como imagen individual y se compara píxel a píxel. | **Menor:** requiere decodificar o extraer frames con FFmpeg para aislar un frame concreto. | **Bajo:** difícil de inspeccionar directamente en herramientas estándar. |
| **Rendimiento de renderizado** | **Hipótesis:** mayor coste de I/O (240 archivos + compresión DEFLATE por frame), pero fácilmente paralelizable frame a frame sin dependencia temporal. | **Hipótesis:** menor número de operaciones de sistema de archivos (1 archivo), pero codificación secuencial o por GOP. | **Hipótesis:** mínimo CPU de compresión, alto cuello de botella de escritura en disco. |
| **Almacenamiento (240 frames 1080×1920)** | **Hipótesis:** ~1,9 GB sin comprimir (8-bit RGBA); con PNG en capa sintética con zonas uniformes/alfa 0, típicamente mucho menor (decenas a pocos cientos de MB). | **Hipótesis:** menor que raw; FFV1 suele comprimir bien capas sintéticas y mantiene un único archivo manejable. | **Estructural:** ~1,99 GB fijos (`240 × 1080 × 1920 × 4` bytes para 8-bit RGBA). |
| **Windows, FFmpeg y reproducción local** | **Alta (hipótesis):** compatible con FFmpeg (`image2`), navegadores y visores nativos de Windows; la reproducción fluida a 30 FPS requiere ensamblar preview o usar reproductor de secuencias. | **Media-alta (hipótesis):** `ffplay`/VLC reproducen MKV/MOV directamente, pero los visores nativos de Windows no siempre decodifican FFV1 o ProRes 4444 con alfa. | **Baja:** mala reproducibilidad en reproductores estándar de Windows. |
| **Reproducibilidad y mantenimiento** | **Muy alta:** formato estable, fácil de versionar/hashear por frame o manifiesto, independiente de cambios de muxer. | **Media:** acoplado a versión y flags exactos de FFmpeg/códec. | **Baja:** formato poco práctico para mantenimiento continuo. |

## 4. Opción principal recomendada

Para el **primer fixture de aceptación (240 frames, 30 FPS, 1080×1920 SDR con alfa)** se propone como opción principal una **secuencia de imágenes PNG RGBA (8-bit sin pérdida, alfa *straight* explícito, perfil SDR sRGB/BT.709)**, indexada de `0000` a `0239`.

**Justificación:** prioriza la reproducibilidad, la correspondencia exacta frame a frame sin ambigüedades de contenedor/PTS y el diagnóstico inmediato de alfa (0, parcial y 1) sobre fondos claro y oscuro, manteniendo simplicidad operativa en Windows y compatibilidad directa tanto con motores web/DOM (Remotion/HyperFrames) como con FFmpeg.

## 5. Prueba mínima que podría invalidar la opción principal

Ejecutar una ronda piloto real con la capa sintética de 240 frames (exportar desde motor A → importar en motor B → componer sobre fondo `#FFFFFF` y `#000000`) y comprobar si ocurre cualquiera de las siguientes condiciones de invalidación:
1. **Inconsistencia de alfa o color:** diferencias > 1 LSB en canales RGB o alfa (p. ej. por doble premultiplicación de alfa o cambio de matriz sRGB/BT.709) detectadas en zonas de alfa parcial sobre fondo claro/oscuro.
2. **Desajuste de rendimiento/almacenamiento en Windows:** si el tiempo de escritura/lectura de 240 PNGs o su tamaño en disco supera el umbral operativo frente a un único intermedio FFV1 `bgra` en MKV comprobado localmente en la misma estación.
