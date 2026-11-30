# Plan de Prueba de Concepto (PoC) — Video Vertical Híbrido de 15 s

**Nota de vigencia de F3.1.** Este documento conserva las recetas y rutas del borrador como evidencia histórica. Para implementar, prevalece [V2.1](ARCHITECTURE_V2.1.md) y el [plan vigente de Fase 3](PHASE_3_IMPLEMENTATION_PLAN.md). En el segundo `xfade` encadenado el offset válido es **10,0 s** sobre el acumulado. `offset=9.5` quedó obsoleto. Usar `overlay=format=rgb:alpha=straight` y `repeatlast=0` en vez de `format=auto`. Aplicar una conversión explícita de transferencia sRGB a BT.709, matriz, primarias y rango mediante una ruta comprobada con `zscale`. El ejemplo con `scale` aislado no cubre la transferencia. `projects/poc-15s/` es una ruta histórica. El proyecto futuro aislado queda en `videos/poc-hibrida/`, con proxy vertical **540×960** y sin cambios en Arthur Morgan.

**Formato:** `1080x1920` (9:16 vertical) · **FPS:** `30` (`30/1` CFR) · **Duración exacta:** `15.000 s` (`450 frames`)  
**Perfil de color:** `SDR BT.709` (`yuv420p`, rango `tv`) · **Audio:** Estéreo `48 kHz`, AAC-LC `192 kbps`  
**Motores:** Remotion (React/TSX) + HyperFrames (HTML/CSS/GSAP) + FFmpeg `9.0.2`

---

## 1. Arquitectura temporal de la PoC (450 frames con transiciones)

Para validar **transiciones con solapamiento** (`xfade` de 15 frames = `0.50 s` cada una) manteniendo una duración maestra exacta de **450 frames**, las tres escenas se renderizan con un total bruto de `480 frames` (`480 - 15 - 15 = 450`):

```text
Frames máster:  0 ────────── 150 ── 165 ────────── 300 ── 315 ────────── 450
Escena 1 (Remotion, 165f):  [====== 0..165 ======]
                                  \xfade 15f/
Escena 2 (HyperFrames, 165f):      [====== 0..165 ======]
                                                \xfade 15f/
Escena 3 Base (HyperFrames, 150f):               [===== 0..150 =====]
Escena 3 Capa (Remotion RGBA, 120f):                 [=== 15..135 ===]  (z=10)
Subtítulos animados (global, 420f):   [============ 15..435 ============]  (z=20)
Audio voz (48 kHz, 720,000 smp):      [Frase 1]   [Frase 2]   [Frase 3]
Audio música (ducking):         [=========================================]
Audio SFX transiciones:                     ^ (f=157)       ^ (f=307)
```

### Desglose de escenas y capas

| Escena | Ventana máster | Render motor | Motor y formato intermedio | Contenido visual y objetivo técnico |
| :--- | :--- | :--- | :--- | :--- |
| **1. `hook-remotion`** | `[0, 165)` *(corte útil hasta 150)* | `165 frames` | **Remotion** (`PNG RGBA` 1080×1920, opaca) | Gancho vertical: fondo degradado de marca desde `design/tokens.json`, título cinético con `spring()`, contador/badge y marcador discreto de frame `0` (borde/esquina opcional en perfil QA) para validar primer frame. |
| **2. `showcase-hyperframes`** | `[150, 315)` *(útil 165..300)* | `165 frames` | **HyperFrames** (`png-sequence` 1080×1920, opaca) | Bloque editorial HTML/CSS/GSAP (`data-width="1080" data-height="1920" data-fps="30"`): 2 tarjetas deslizantes con tipografía local `@font-face` idéntica a Escena 1 y barra de progreso temporal sincronizada a `data-duration="5.5"`. |
| **3. `hybrid-finale`** | `[300, 450)` | `150 frames` | **Híbrida (2 capas)** | **Capa `z=0` (HyperFrames, opaca, 150f):** panel de cierre con fondo animado y bloque CTA en zona segura central.<br>**Capa `z=10` (Remotion, transparente `alpha=straight`, 120f en `[15, 135)` de escena = `[315, 435)` máster):** *lower-third* / insignia de verificación con sombra suave semitransparente y micro-gráfica animada flotando sobre la escena HyperFrames. |
| **Capa global `captions`** | `[15, 435)` *(420 frames)* | `420 frames` | **Remotion `@remotion/captions`** (`PNG RGBA` transparente) *(y comparativa opcional con FFmpeg `libass` `.ass`)* | Subtítulos animados palabra por palabra (`createTikTokStyleCaptions`) en la zona segura vertical (`y: 1260..1540 px`, evitando la barra inferior de UI móvil `y > 1600 px` y cabecera `y < 220 px`). |

---

## 2. Transiciones, audio y subtítulos

1. **Transiciones (`xfade`):**
   - **Transición 1 (`[150, 165)`):** `xfade=transition=slideleft:duration=0.5:offset=5.0` entre Escena 1 (Remotion) y Escena 2 (HyperFrames).
   - **Transición 2 (`[300, 315)`):** `xfade=transition=fade:duration=0.5:offset=9.5` entre Escena 2 (HyperFrames) y Escena 3 compuesta (HyperFrames + Remotion).
   - *Regla de contrato:* Para la PoC se actualiza `timeline.json` incorporando `transitions[]` explícito de modo que `450 = 165 + 165 + 150 - 15 - 15`.
2. **Audio de prueba (Reloj maestro `48 kHz` estéreo, `720,000 muestras`):**
   - **Narración (`voice`):** 3 locuciones cortas pregrabadas o sintéticas locales en `WAV PCM 16/24-bit 48 kHz` (`~3.8 s` por escena, ubicadas en `[15, 135)`, `[175, 290)` y `[320, 430)`), con silencio limpio durante las transiciones para evitar solapamiento de voz.
   - **Música de fondo (`music`):** Pista estéreo `48 kHz` libre de derechos de `15.0 s`, con `fade-in` de `0.3 s`, `fade-out` de `0.8 s` y atenuación automática por *sidechaincompress* (`-10 dB` aprox. cuando habla la narración).
   - **Efectos (`sfx`):** Dos *whoosh* cortos (`0.35 s`) posicionados exactamente en las muestras `round(157 / 30 * 48000) = 251,200` y `round(307 / 30 * 48000) = 491,200` (centro de ambas transiciones) para medir alineación audiovisual objetiva.
3. **Subtítulos animados:**
   - Archivo maestro de tiempos `captions.json` (esquema `@remotion/captions` derivado de la locución de prueba).
   - **Ruta principal:** Renderizado como capa PNG RGBA independiente en Remotion para validar también texto cinético con alfa sobre ambos motores.
   - **Benchmark comparativo:** Exportación paralela a `.ass` renderizada con el filtro `ass=` de FFmpeg `9.0.2` (`--enable-libass` disponible localmente) para medir diferencia de tiempo y almacenamiento.

---

## 3. Flujo de ejecución en FFmpeg y división multiagente

### Pipeline FFmpeg de referencia (conceptual para implementación posterior)

1. **Pre-composición Escena 3 (híbrida):**
   - Leer secuencia base HyperFrames (`0..149`) y secuencia transparente Remotion (`0..119`, desplazada `+15 frames` con `itsoffset 0.5` o `setpts=PTS+15/30/TB`).
   - Mezclar en espacio RGB sin submuestreo previo: `[base][layer]overlay=0:0:format=auto:alpha=straight:eof_action=pass:enable='between(n,15,134)'`.
2. **Concatenación con transiciones entre escenas:**
   - Normalizar cada escena a `fps=30`, `1080x1920`, `format=gbrp` / `rgb24` y `setpts=PTS-STARTPTS`.
   - Encadenar `[s1][s2]xfade=...[s12]; [s12][s3]xfade=...[v_scenes]`.
3. **Superposición global de subtítulos + conversión única sRGB → BT.709:**
   - `[v_scenes][subs]overlay=0:0:format=auto:alpha=straight:eof_action=pass:enable='between(n,15,434)'`
   - Conversión única: `scale=in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p`.
4. **Mezcla de audio y mux final:**
   - Mezcla de `voice` + `music` (con *sidechaincompress*) + `sfx` sobre cama `anullsrc` de `15.000 s` (`720,000 muestras`), normalización a `-16 LUFS` / `-1 dBTP` (`loudnorm` en dos pasadas o límite controlado) y exportación `libx264` (`-crf 18`, `-color_primaries bt709 -color_trc bt709 -colorspace bt709`, `-movflags +faststart`) + `aac` `192k` `48000 Hz`.

### Reparto de trabajo entre Codex y Gemini (en Antigravity IDE)

| Agente | Ámbito de escritura exclusivo | Tareas y entregables en MCP |
| :--- | :--- | :--- |
| **Codex** | `packages/contracts/`, `packages/render/src/remotion/`, `projects/poc-15s/scenes/remotion/`, `packages/render/src/ffmpeg/` | Actualizar esquema `timeline.json` (con `transitions[]` y `captions`), implementar Escena 1, capa RGBA Escena 3, capa `@remotion/captions` y grafo FFmpeg. |
| **Gemini** | `projects/poc-15s/design/tokens.json`, `packages/render/src/hyperframes/`, `projects/poc-15s/scenes/hyperframes/`, `scripts/qa/` | Definir tokens verticales `1080x1920` y fuentes locales, implementar Escena 2 y base de Escena 3 en HyperFrames, y ejecutar revisión visual/métrica cruzada. |
| **Operador** | Estación local y aprobaciones finales | Lanzar turnos en paneles, ejecutar trabajador de medios local, revisar proxy `540x960` y resolver discrepancias tras máx. 2 rondas de debate. |

---

## 4. Criterios de aceptación medibles de la PoC

| Categoría | Criterio medible | Método de verificación | Umbral de aprobación |
| :--- | :--- | :--- | :--- |
| **Integridad temporal y FPS** | Duración total y tasa de cuadros constantes | `ffprobe -count_frames -show_streams` | Exactamente `450` frames de vídeo, `r_frame_rate = 30/1`, `avg_frame_rate = 30/1`, duración `15.000 s ± 0.033 s`. |
| **Geometría y color** | Resolución vertical y perfil SDR BT.709 | `ffprobe` + inspección de muestras | `width = 1080`, `height = 1920`, `pix_fmt = yuv420p`, `color_space = bt709`, `color_primaries = bt709`, `color_transfer = bt709`, `color_range = tv`. |
| **Transparencia híbrida (alfa)** | Ausencia de halos y recorte limpio en Escena 3 | Prueba de la capa Remotion sobre fondo blanco (`#FFFFFF`) y negro (`#0A0A0A`) + `ffprobe` | Píxeles semitransparentes (`0 < alpha < 255`) en bordes de sombra/tipografía; cero franjas oscuras/blancas visibles en frames `315`, `360` y `420`. |
| **Transiciones** | Continuidad en `[150, 165)` y `[300, 315)` | Hojas de contacto de frames `148..167` y `298..317` | Sin frames negros, congelados ni saltos bruscos fuera del intervalo de 15 frames de cada `xfade`. |
| **Consistencia visual** | Coincidencia de paleta y tipografía entre motores | Comparación de píxeles en regiones de texto/marca en frames `75` (Remotion) y `225` (HyperFrames) | Misma familia/peso tipográfico renderizada; desviación RGB en colores sólidos de `tokens.json` `<= 3/255` tras compresión `libx264`. |
| **Subtítulos y zonas seguras** | Legibilidad móvil vertical y sincronía | Superposición de plantilla de márgenes (`y < 220` y `y > 1600` libres) + timestamps | 100% de subtítulos dentro de `y ∈ [1200, 1560]`, `x ∈ [90, 990]`; desfase palabra-audio `<= 1 frame` (`33.3 ms`). |
| **Audio y sincronización** | Reloj `48 kHz`, sonoridad y cero clipping | `ffprobe` audio + filtro `ebur128` + `volumedetect` sobre PCM pre-AAC y MP4 final | Muestra PCM exacta `720,000`; `integrated = -16.0 ± 1.0 LUFS`; `true_peak <= -1.0 dBTP`; SFX pico dentro de `±1 frame` respecto a frames `157` y `307` (descontando *encoder delay* AAC). |
| **Caché e idempotencia** | Reutilización selectiva de renders | Re-render cambiando solo un texto de Escena 3 | Escena 1 y Escena 2 reportan `cache_hit = true` (`0` renders lanzados); solo Escena 3 y composición final se regeneran. |
| **Coste y uso de planes** | Cero API keys y render sin turnos de IA | Auditoría de configuración y logs del worker | `0` variables/llamadas API externas en worker; ejecución completa del render sin abrir turnos adicionales en Codex ni Gemini. |
