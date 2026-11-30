# Revisión técnica independiente — Arquitectura V2

**Revisor:** Gemini (Arquitecto senior de sistemas multiagente, ingeniero de software y especialista en producción audiovisual programática)  
**Fecha:** 28 de noviembre de 2026  
**Documentos revisados:** [ARCHITECTURE.md](file:///e:/proyectos/redes/ARCHITECTURE.md), [GEMINI_REVIEW.md](file:///e:/proyectos/redes/GEMINI_REVIEW.md), [ARCHITECTURE_V2.md](file:///e:/proyectos/redes/ARCHITECTURE_V2.md), [IMPLEMENTATION_PLAN.md](file:///e:/proyectos/redes/IMPLEMENTATION_PLAN.md), [DECISIONS.md](file:///e:/proyectos/redes/DECISIONS.md), [COMPATIBILITY.md](file:///e:/proyectos/redes/COMPATIBILITY.md), [VIDEO_PIPELINE.md](file:///e:/proyectos/redes/VIDEO_PIPELINE.md) y [SKILLS_CATALOG.md](file:///e:/proyectos/redes/SKILLS_CATALOG.md).  
**Documentos complementarios:** [VIDEO_POC_PLAN.md](file:///e:/proyectos/redes/VIDEO_POC_PLAN.md) · [RISKS_AND_IMPROVEMENTS.md](file:///e:/proyectos/redes/RISKS_AND_IMPROVEMENTS.md).

---

## 1. Veredicto ejecutivo y clasificación de propuestas

La versión 2 elaborada por Codex supone un salto cualitativo importante respecto a [ARCHITECTURE.md](file:///e:/proyectos/redes/ARCHITECTURE.md): corrige prácticamente todas las observaciones críticas de [GEMINI_REVIEW.md](file:///e:/proyectos/redes/GEMINI_REVIEW.md) (separación entre plano de coordinación MCP y trabajador determinista de medios, SQLite en WAL con versión corregida de *WAL-reset*, `BEGIN IMMEDIATE`, `scope_paths`, `release_task`, registro de artefactos por hash, `AGENTS.md`, exclusión de API keys y de polling con LLM).

La arquitectura es **viable como base de producción**, pero **requiere ajustes puntuales antes de implementar** en cuatro frentes concretos:
1. **Color, alfa, transiciones y subtítulos en FFmpeg** ([VIDEO_PIPELINE.md](file:///e:/proyectos/redes/VIDEO_PIPELINE.md)), para garantizar fidelidad cromática sRGB → BT.709, composición sin halos en `1080x1920`, soporte de transiciones con solapamiento (`xfade`) y subtítulos animados.
2. **Almacenamiento de intermedios con alfa**, evaluando tempranamente ProRes 4444 / FFV1 frente al alto costo en disco e inodos de secuencias PNG RGBA.
3. **Inexactitudes menores en [SKILLS_CATALOG.md](file:///e:/proyectos/redes/SKILLS_CATALOG.md)** (nombres exactos de *Core Skills* de HyperFrames y ausencia de `remotion-captions` / `@remotion/transitions`).
4. **Bloqueantes de Fase 0 en Windows** ya detectados en [COMPATIBILITY.md](file:///e:/proyectos/redes/COMPATIBILITY.md) (ausencia de intérprete Python real fuera de `WindowsApps`, verificación de SQLite `>= 3.51.3`, ruta real de `mcp_config.json` en Antigravity IDE y elegibilidad de *Free License* de Remotion).

### Tabla de clasificación de propuestas

| ID / Área | Propuesta en la documentación V2 | Clasificación | Sustento técnico |
| :--- | :--- | :--- | :--- |
| **P01 · Plano de control y trabajador** | Separar coordinación MCP (Python + SQLite) de un trabajador local de medios determinista, sin LLM ni acceso a credenciales (`ARCHITECTURE_V2.md`, `ADR-05`, `ADR-07`). | **Aprobada** | Desacopla turnos cortos de IA de renders largos; evita consumir cuotas de suscripción y permite continuar renders con el IDE cerrado. |
| **P02 · Contrato editorial** | `timeline.json` (Capa → Escena → Máster), instantáneas inmutables y `design/tokens.json` compartido (`VIDEO_PIPELINE.md`, `ADR-03`). | **Requiere cambios** | El contrato base es sólido, pero hoy solo modela escenas contiguas (`concat`). Para soportar **transiciones** (`xfade` con solapamiento), **subtítulos animados** y formato vertical `1080x1920` (zonas seguras móviles) debe ampliarse el esquema antes de Fase 2. |
| **P03 · Interoperabilidad por render separado + FFmpeg** | Renderizar cada motor por separado y componer en FFmpeg con PNG RGBA como referencia y ProRes 4444 condicional (`COMPATIBILITY.md`, `ADR-04`). | **Aprobada** | Es la vía más estable y reproducible hoy para combinar Remotion (React/TSX) e HyperFrames (HTML/CSS/GSAP) sin acoplar sus relojes internos. |
| **P04 · Captura conjunta en un navegador** | Ejecutar ambos runtimes dentro de un único navegador (`@remotion/player` / PR #214 de HyperFrames) queda fuera del MVP como investigación opcional (`COMPATIBILITY.md`). | **No viable** *(para producción actual)* | El PR #214 de `heygen-com/hyperframes` fue cerrado sin merge y no existe contrato oficial de sincronización frame a frame ni captura conjunta publicada. |
| **P05 · Composición `overlay` y perfil de color FFmpeg** | Componer PNG RGBA con `overlay` (`eof_action`, `repeatlast`), `concat` y entregar `yuv420p` BT.709 (`VIDEO_PIPELINE.md`). | **Requiere cambios** | `overlay` en FFmpeg usa `format=yuv420` por defecto (degrada bordes de texto/gráficos antes de mezclar) y sin conversión explícita sRGB → BT.709 (`scale`/`zscale` + `tv` range) hay riesgo de desvío de color frente a salidas RGB de Chromium. |
| **P06 · Intermedios alternativos a PNG RGBA** | Mantener PNG RGBA como referencia y habilitar ProRes 4444 tras pruebas; considerar VP9 con alfa (`VIDEO_PIPELINE.md`). | **Requiere cambios** | Correcto priorizar PNG como referencia y probar ProRes 4444 (`yuva444p10le`/`yuva444p12le`), pero en Windows debe desaconsejarse WebM VP9 como intermedio fiable de alfa (bugs documentados de fallback opaco) y añadir **FFV1 (`yuva444p`/`bgra`)** como alternativa sin pérdida de un solo archivo. |
| **P07 · Reloj único de audio y QA automático** | Reloj maestro 48 kHz en muestras enteras, `ffprobe`, `-16 LUFS`, `-1 dBTP` y marcas de destello/tono (`VIDEO_PIPELINE.md`). | **Requiere cambios** | Faltan: compensación explícita de *encoder delay* AAC en la aserción de ±1 frame del MP4 final, generación explícita de silencio base para pistas desplazadas, *sidechain ducking* voz/música e integración de subtítulos animados (`@remotion/captions` o `libass`). |
| **P08 · Caché por hash y staging por intento** | Claves de caché por capa (excluyendo `startFrame` global), escena y máster; staging por intento y reconciliación de huérfanos (`VIDEO_PIPELINE.md`, `ARCHITECTURE_V2.md`). | **Aprobada** | Excelente diseño: permite reutilizar escenas/capas entre reordenamientos del timeline y protege contra fallos a mitad de render. |
| **P09 · MCP `stdio` dual y configuración** | Dos procesos `FastMCP` `stdio` con `--actor` fijo, UTF-8/LF sin BOM, `.codex/config.toml` en proyecto `trusted` y verificación de ruta Gemini (`ARCHITECTURE_V2.md`, `ADR-01`). | **Aprobada** | Incorpora correctamente el control de streams en Windows y la verificación en Fase 0 entre `.agents/mcp_config.json`, `~/.gemini/config/mcp_config.json` y plugin local. |
| **P10 · Persistencia SQLite (WAL corregido + FTS5 + artefactos + jobs)** | WAL con SQLite `>= 3.51.3` (o backport del fallo de WAL-reset), `BEGIN IMMEDIATE`, `busy_timeout=5000`, `FTS5`, `scope_paths`, `release_task`, `artifacts` y `media_jobs` (`ARCHITECTURE_V2.md`, `ADR-02`). | **Requiere cambios** | El diseño es excelente, pero depende de que Python en Windows incluya SQLite `>= 3.51.3` (o backport). Como aún no hay intérprete Python real validado en esta estación, debe definirse el plan de contingencia en Fase 0 si el Python instalado trae SQLite `< 3.51.3`. |
| **P11 · Colaboración, debate, revisión y `AGENTS.md`** | Reglas compartidas en `AGENTS.md`, roles disjuntos, `debate` máx. 2 rondas y `revision` por escena/frame/artefacto (`ARCHITECTURE_V2.md`, `IMPLEMENTATION_PLAN.md`). | **Aprobada** | Reduce colisiones de edición y protege la cuota de tokens mediante *digest* acotado (4 KiB) y referencias por ID/proxy. |
| **P12 · Catálogo de Skills compartidas y `hybrid-composer`** | Descubrimiento en `.agents/skills/<nombre>/SKILL.md`, skills oficiales de Remotion/HyperFrames y skill propia `hybrid-composer` (`SKILLS_CATALOG.md`, `ADR-06`). | **Requiere cambios** | La estrategia compartida es correcta, pero la lista de HyperFrames omite sus *Core Skills* exactas (`hyperframes-registry`, `media-use`, `reverse-any-video`, `style-sampling`), la de Remotion omite `remotion-captions` y faltan skills de `audio-subtitles-qa` y `vertical-design-system`. |
| **P13 · Política de suscripciones, licencias y presupuesto** | Cero API keys, cero polling LLM, revisión de *Free License* de Remotion y HyperFrames Apache 2.0 (`COMPATIBILITY.md`, `ADR-07`). | **Requiere cambios** | Debe documentarse explícitamente la telemetría de `@remotion/licensing` (presente incluso con `free-license`), la restricción de 3 integrantes / uso no-SaaS de Remotion y la incompatibilidad de envolver `agy -p` en planes de consumo. |
| **P14 · Plan de implementación por fases (Fases 0–4)** | Fases progresivas con fixture técnico de 8s (240 frames) y pruebas de alfa/concurrencia (`IMPLEMENTATION_PLAN.md`). | **Requiere cambios** | Alinear el hito de aceptación con la **PoC vertical de 15s (`1080x1920`, 450 frames, 30 FPS)** incluyendo transiciones y subtítulos animados, y resolver antes el bloqueo de Python/SQLite en Windows. |
| **P15 · Automatización con polling LLM o binarios en SQLite/MCP** | Polling cron frecuente con bandeja vacía en Antigravity App o envío de binarios multimedia por MCP (`ARCHITECTURE_V2.md`, `DECISIONS.md`). | **No viable** | Desperdicia ventanas de cuota de 5h/semanales y satura el contexto de los modelos. |

---

## 2. Revisión detallada por dominio

### 2.1 Producción audiovisual (Remotion + HyperFrames + FFmpeg)

1. **Interoperabilidad y composición híbrida PNG RGBA:**
   - **Remotion** (`@remotion/renderer` / `npx remotion render`) soporta exportación de frames PNG RGBA con fondo transparente (`--image-format=png`), ProRes 4444 (`--codec=prores --prores-profile=4444 --pixel-format=yuva444p10le`) y `--color-space=bt709` (predeterminado desde Remotion 5.0, recomendando `png` para mayor precisión cromática).
   - **HyperFrames** (`heygen-com/hyperframes`, Apache 2.0) utiliza atributos declarativos (`data-width`, `data-height`, `data-fps`, `data-start`, `data-duration`) sobre HTML/CSS/GSAP y exporta `png-sequence`, `mov` (ProRes 4444 con alfa `yuva444p12le` por defecto salvo que se fuerce otro perfil sin alfa como `hq`/`422`), `webm` y `mp4` mediante `npx hyperframes render`.
   - **Punto crítico de transparencia en FFmpeg (`VIDEO_PIPELINE.md`):** El filtro `overlay` de FFmpeg opera por defecto en `format=yuv420`, lo que submuestrea la croma del canal RGBA *antes* de calcular la mezcla alfa, generando bordes borrosos o halo de color alrededor de tipografía vertical fina. Además, si una capa tiene sombras suaves renderizadas sobre fondo transparente en Chromium, debe validarse empíricamente si la salida es `alpha=straight` o `alpha=premultiplied` sobre fondos claro y oscuro, y forzar `overlay=format=auto:alpha=straight` (o `format=rgb`/`gbrap`).
   - **Consistencia de color (sRGB → BT.709):** Ambas herramientas capturan desde Chromium en sRGB rango completo (`0–255`). En FFmpeg, convertir PNG RGB a `yuv420p` sin especificar explícitamente matriz y rango provoca con frecuencia conversión implícita BT.601 en lugar de BT.709. Es obligatorio incluir una única etapa de conversión al final del grafo de vídeo antes de `libx264` (`scale=in_range=full:out_color_matrix=bt709:out_range=tv` o `zscale`, más metadatos `-color_primaries bt709 -color_trc bt709 -colorspace bt709`).
2. **Almacenamiento y eficiencia frente a PNG RGBA:**
   - En `1080x1920` a `30 FPS`, un frame PNG RGBA descomprimido ocupa `8.29 MB` en memoria y típicamente entre `0.5 MB` y `3.5 MB` en disco. Una pieza corta de 15s (450 frames) con 3 capas puede consumir `0.7–2.5 GB` y miles de archivos en NTFS; un vídeo de 3 minutos superaría decenas de gigabytes y degradaría la E/S de Windows.
   - **Mejora recomendada:** Mantener `png-sequence` como formato de verificación/referencia en Fase 0–2 y habilitar **ProRes 4444** (`yuva444p10le` / `yuva444p12le`) o **FFV1 (`yuva444p` / `bgra`)** como formato intermedio compacto de un solo archivo en Fase 3. Descartar WebM VP9 para alfa en Windows salvo verificación positiva explícita, ya que el propio repositorio de HyperFrames ha documentado casos en Windows donde WebM cae a `yuv420p` opaco.
3. **Transiciones, subtítulos, audio y consistencia visual:**
   - **Transiciones:** `VIDEO_PIPELINE.md` pospone las transiciones tras el MVP (`concat`), pero nuestra PoC de 15s las exige. Usar `xfade` (vídeo) y `acrossfade` o cama continua + SFX (audio) reduce la duración total según el solapamiento; el esquema de `timeline.json` debe soportar explícitamente `transitions[]` y calcular `master.durationFrames = sum(scenes) - sum(overlaps)`.
   - **Subtítulos animados:** `VIDEO_PIPELINE.md` solo contempla Whisper generando SRT/VTT para alinear tiempos. Para subtítulos animados profesionales en vertical (`1080x1920`), existen dos vías complementarias ya disponibles con la pila verificada:
     - **Vía A (máxima flexibilidad visual):** `@remotion/captions` (`createTikTokStyleCaptions`) renderizado como capa transparente PNG RGBA / ProRes 4444.
     - **Vía B (coste de disco mínimo y máxima velocidad):** FFmpeg `libass` (`.ass` con etiquetas `\kf`, `\t`, `\move`, `\fad`). Verificamos localmente que `ffmpeg 9.0.2-full_build` incluye `--enable-libass`, `--enable-libfreetype`, `--enable-libfribidi` y `--enable-libharfbuzz`.
   - **Consistencia visual entre motores:** Compartir `design/tokens.json` y fuentes locales evita divergencias gruesas, pero un `spring()` físico de Remotion no equivale matemáticamente a una curva Bézier/GSAP de HyperFrames, y el subpixel anti-aliasing de texto puede variar ligeramente. La regla propuesta en `VIDEO_PIPELINE.md` de comparar poses en frames de referencia es acertada y debe completarse definiendo `cubic-bezier` compartidos para cortes clave y bloqueando toda carga remota de fuentes (`@font-face` y `staticFile()` locales únicamente).

---

### 2.2 Sistema multiagente (MCP, SQLite, Skills y concurrencia)

1. **Integración MCP y configuración:**
   - El diseño en [ARCHITECTURE_V2.md](file:///e:/proyectos/redes/ARCHITECTURE_V2.md) corrige los riesgos detectados en V1: actor derivado del argumento de arranque (`--actor codex|gemini`), configuración explícita de `UTF-8` y `LF` sin BOM en `stdio` Windows, y verificación empírica en Fase 0 de la ubicación efectiva de `mcp_config.json` en Antigravity IDE (`~/.gemini/config/mcp_config.json` vs `.agents/mcp_config.json` vs plugin en `.agents/plugins/`).
   - Se verificó localmente `codex.cmd --version` → `0.172.0`, `Node v24.14.0`, `npm 11.11.0` y `FFmpeg/ffprobe 9.0.2-full_build`. Sigue pendiente confirmar en Fase 0 el intérprete Python real (fuera de `WindowsApps`) y el estado de la extensión de Codex dentro de Antigravity IDE (Open VSX vs `.vsix` oficial).
2. **Memoria persistente, gestor de tareas y concurrencia:**
   - El modelo `threads/messages/receipts` + `tasks/dependencies/events` + `memory/revisions` + `artifacts` + `media_jobs` cubre el ciclo de vida completo con garantías sólidas (idempotencia, prevención de ciclos DAG, `scope_paths`/`worktree_ref`, digest de 4 KiB y reconciliación de artefactos huérfanos).
   - **Advertencia sobre SQLite `3.51.3`:** Se verificó en `sqlite.org` que el fallo de *WAL-reset* existió realmente entre las versiones `3.7.0` y `3.51.2` y fue corregido en `3.51.3` (13 de marzo de 2026, con backports oficiales puntuales como `3.44.6` y `3.50.7`). La exigencia de Codex de comprobar `sqlite3.sqlite_version` en Fase 0 es correcta; si el intérprete Python instalado en Windows empaqueta una versión anterior sin backport, habrá que actualizar el runtime/SQLite DLL antes de habilitar concurrencia multi-proceso en producción.
   - **Falta un bloqueo optimista sobre ediciones compartidas:** Aunque `scope_paths` rechaza solapamientos de tareas en el mismo árbol, conviene documentar claramente en `AGENTS.md` qué archivos son de un solo propietario lógico por fase (especialmente `timeline.json` y `design/tokens.json`) para evitar conflictos de fusión en Git cuando ambos editan en worktrees separados.

---

### 2.3 Evaluación de Skills (`SKILLS_CATALOG.md`)

1. **Skills oficiales de Remotion (`remotion-dev/skills`):**
   - Verificado en el repositorio oficial: existen `remotion-best-practices`, `remotion-markup`, `remotion-studio`, `remotion-render`, `remotion-license` y **`remotion-captions`** (este último **omitido** en [SKILLS_CATALOG.md](file:///e:/proyectos/redes/SKILLS_CATALOG.md) y fundamental para subtítulos sincronizados con `@remotion/captions`, además de las referencias de transiciones en `remotion-markup` / `@remotion/transitions`).
2. **Skills oficiales de HyperFrames (`heygen-com/hyperframes`):**
   - Verificado en el repositorio oficial: el conjunto *Core Skills* incluye **`hyperframes`**, **`hyperframes-cli`**, **`hyperframes-registry`**, **`media-use`**, **`reverse-any-video`** y **`style-sampling`**, además de las *on-demand* `slideshow`, `figma` y `remotion-to-hyperframes`. [SKILLS_CATALOG.md](file:///e:/proyectos/redes/SKILLS_CATALOG.md) solo nombra explícitamente `hyperframes`, `hyperframes-cli` y `remotion-to-hyperframes`; conviene inventariar el conjunto exacto y revisar cuáles requieren acceso a red o servicios externos antes de habilitarlas.
3. **Evaluación de `hybrid-composer` y skills adicionales necesarias:**
   - `hybrid-composer` está bien planteada y **no duplica** `remotion-*` ni `hyperframes*`, pues se centra en orquestar `timeline.json`, asignar motores por capa, reutilizar caché y solicitar trabajos al worker.
   - **Skills adicionales recomendadas (sin duplicar existentes):**
     - `vertical-design-system`: reglas de composición `1080x1920`, márgenes seguros para UI de TikTok/Reels/Shorts, jerarquía tipográfica móvil y contraste de tokens compartidos.
     - `audio-subtitles-qa`: convenciones de mezcla (`-16 LUFS`, `-1 dBTP`, *ducking*), alineación por muestras a 48 kHz, generación/validación de subtítulos animados (`.ass` o JSON `@remotion/captions`) y lectura de informes `ffprobe`/`loudnorm`.
     - *(Opcional en Fase 4)* `tts-asr-local`: protocolo de uso de Fish Speech y Whisper locales con verificación de derechos de voz y tiempos contra la pista fuente.

---

### 2.4 Costes, licencias y compatibilidad con Windows

1. **Cero API Keys y protección de cuotas:**
   - El diseño cumple al 100% el objetivo de no usar API Keys ni llamadas de modelo dentro del worker audiovisual.
   - Las suscripciones (ChatGPT Plus/Pro/Business y Google AI Pro/Ultra) operan con **bolsas unificadas y ventanas de 5 horas + topes semanales**. El límite de 4 KiB del *digest*, la prohibición de polling con LLM y el uso de proxies `540x960` (para vertical) / hojas de contacto protegen eficazmente ambas cuotas.
2. **Licencias de software:**
   - **HyperFrames:** Apache 2.0 en CLI, motor y skills locales. Totalmente compatible con uso comercial o interno sin costo.
   - **Remotion:** Código visible bajo licencia propia:
     - **Free License:** gratuita para individuos (uso personal o comercial), organizaciones sin ánimo de lucro y equipos/empresas de **hasta 3 personas**, con todas las capacidades de CLI/render local habilitadas (`licenseKey: "free-license"` cuando el paquete lo requiera).
     - **Company License (`Remotion for Creators` o `Remotion for Automators`):** obligatoria si el equipo supera 3 personas o si el sistema evoluciona a un producto SaaS / *prompt-to-video* automatizado ofrecido a terceros.
     - **Telemetría:** `@remotion/licensing` envía eventos técnicos mínimos de render (IP, dominio, entorno dev/prod, tipo video/still; sin contenido), aunque nunca bloquea un render si falla la conexión. Debe quedar documentado en [COMPATIBILITY.md](file:///e:/proyectos/redes/COMPATIBILITY.md).
   - **FFmpeg:** `ffmpeg 9.0.2-full_build-www.gyan.dev` está compilado con `--enable-gpl --enable-version3`; válido para uso interno de producción, teniendo presente la licencia GPLv3 si algún día se redistribuyeran binarios.
3. **Dependencias innecesarias a evitar en MVP:**
   - No instalar todavía Fish Speech, Whisper, PyTorch/CUDA, `codex app-server` ni `@remotion/player` embebido en HyperFrames hasta validar la PoC base de 15s (Fase 0–3).
   - No instalar paquetes redundantes de servidor web HTTP para MCP mientras `stdio` supere las pruebas de Fase 0 en Windows.
