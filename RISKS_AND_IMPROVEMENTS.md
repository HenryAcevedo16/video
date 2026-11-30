# Registro de Riesgos y Mejoras Recomendadas

**Contexto:** Análisis preventivo previo a la Fase 0 para el estudio audiovisual multiagente (Codex + Gemini en Antigravity IDE sobre Windows, sin API Keys).  
**Documentos base:** [ARCHITECTURE_V2.md](file:///e:/proyectos/redes/ARCHITECTURE_V2.md), [COMPATIBILITY.md](file:///e:/proyectos/redes/COMPATIBILITY.md), [VIDEO_PIPELINE.md](file:///e:/proyectos/redes/VIDEO_PIPELINE.md) y [VIDEO_POC_PLAN.md](file:///e:/proyectos/redes/VIDEO_POC_PLAN.md).

---

## 1. Matriz de riesgos técnicos y operativos

### A. Entorno Windows, SQLite y MCP

| ID | Riesgo | Impacto / Probabilidad | Señal de detección | Mitigación / Acción preventiva |
| :--- | :--- | :--- | :--- | :--- |
| **R-01** | **Intérprete Python ausente o apuntando a alias `WindowsApps` y SQLite `< 3.51.3`** | **Alto / Alta** *(ya observado en `COMPATIBILITY.md`)* | `python.exe` falla con acceso denegado; `sqlite3.sqlite_version < "3.51.3"`. | Instalar/fijar Python 3.12+ real fuera de `WindowsApps`, crear `.venv` en ruta corta sin tildes y verificar `sqlite3.sqlite_version >= 3.51.3` + `FTS5` en Fase 0. Si la distro trae SQLite `< 3.51.3` sin backport del fallo *WAL-reset*, actualizar el DLL `sqlite3` o limitar temporalmente escrituras a un solo proceso (Streamable HTTP) hasta resolverlo. |
| **R-02** | **Corrupción de `stdio` MCP en Windows por `\r\n` o `cp1252`** | **Alto / Media** | Cuelgues silenciosos del cliente MCP o mojibake en `á`, `ñ`, `€`. | Reconfigurar explícitamente `sys.stdin` y `sys.stdout` con `encoding="utf-8"` y `newline="\n"` antes de arrancar `FastMCP`, y enviar todo log a `stderr`. Validar en Fase 0 con cadena de prueba `áñ€🎬`. |
| **R-03** | **Antigravity IDE no descubre `.agents/mcp_config.json` o la extensión de Codex falla en Open VSX** | **Alto / Media** | El panel de Gemini no lista las herramientas o Codex no carga `.codex/config.toml`. | En Fase 0, comprobar exactamente si el IDE lee `.agents/mcp_config.json`, `~/.gemini/config/mcp_config.json` o un plugin en `.agents/plugins/<nombre>/`. Para Codex, confirmar si el proyecto está marcado como `trusted` y si su sandbox permite escribir en `.local/`. |
| **R-04** | **Rutas absolutas de Windows filtradas en Git** | **Medio / Alta** | Configuraciones locales rotas al clonar o mover de carpeta. | Mantener plantillas en `config/examples/` y generar los archivos con rutas absolutas localmente mediante script de bootstrap, excluyéndolos en `.gitignore`. |

### B. Producción audiovisual (Remotion + HyperFrames + FFmpeg)

| ID | Riesgo | Impacto / Probabilidad | Señal de detección | Mitigación / Acción preventiva |
| :--- | :--- | :--- | :--- | :--- |
| **R-05** | **Desvío cromático (BT.601 vs BT.709) y halos de alfa en `overlay`** | **Alto / Alta** | Rojos/verdes apagados entre escenas o borde oscuro/blanco alrededor de rótulos y sombras. | Forzar `overlay=format=auto:alpha=straight` (o mezcla en espacio `rgb`/`gbrap`) y realizar una **única** conversión explícita `sRGB full -> BT.709 tv` al final antes de `libx264`. Validar toda capa transparente sobre fondo blanco y negro. |
| **R-06** | **Explosión de disco e inodos en NTFS usando PNG RGBA en piezas > 30 s** | **Alto / Alta** | Miles de archivos por render, caché lenta y saturación de SSD. | Usar PNG RGBA como referencia en la PoC de 15 s, pero medir en Fase 2/3 **ProRes 4444** (`yuva444p10le`) y **FFV1 (`yuva444p`/`bgra`)** en contenedor único para sustituir PNG en producción recurrente. |
| **R-07** | **Inestabilidad de WebM VP9 con alfa en Windows** | **Medio / Media** | `ffprobe` o `overlay` trata la pista WebM como opaca (`yuv420p`). | No depender de WebM como formato intermedio con alfa en Windows; reservarlo solo para entrega web tras verificación visual positiva. |
| **R-08** | **Desfase entre transiciones (`xfade`), audio y subtítulos animados** | **Alto / Media** | Duración final distinta de `450 frames`, subtítulos adelantados en Escenas 2–3 o corte abrupto de voz en transiciones. | Calcular `durationFrames` considerando solapamientos (`sum(scenes) - sum(xfades)`), generar silenciadores base en el grafo de audio, validar muestras PCM antes de AAC y compensar *encoder delay* AAC en QA. |
| **R-09** | **Inconsistencia visual o de fuentes entre Remotion e HyperFrames** | **Medio / Media** | Fuentes distintas por fallback del sistema o curvas de animación desincronizadas. | Prohibir fuentes de red/Google Fonts remotas; empaquetar `.woff2`/`.ttf` locales bajo `design/fonts/`, usar curvas `cubic-bezier` equivalentes en hitos clave y comparar frames de referencia. |

### C. Multiagente, suscripciones y licencias

| ID | Riesgo | Impacto / Probabilidad | Señal de detección | Mitigación / Acción preventiva |
| :--- | :--- | :--- | :--- | :--- |
| **R-10** | **Agotamiento rápido de cuotas de 5 horas / semanales en ChatGPT o Google AI** | **Alto / Media** | Respuestas bloqueadas por límite de cuota a mitad de una sesión de edición. | Mantener el *digest* en `<= 4 KiB`, adjuntar proxies `540x960` en lugar de frames `1080x1920`, usar FFmpeg `libass` como alternativa de bajo coste a capas RGBA cuando aplique y mantener prohibido el polling con LLM. |
| **R-11** | **Elegibilidad de licencia de Remotion** | **Alto / Baja-Media** | Equipo > 3 personas o uso como servicio automatizado para terceros. | Confirmar en Fase 0 que el uso permanece dentro de *Free License* (individual o `<= 3` personas, sin servicio SaaS automatizado). Documentar la telemetría de `@remotion/licensing`. Si no aplica *Free License*, activar plan B basado solo en HyperFrames (Apache 2.0) + FFmpeg. |
| **R-12** | **Conflictos en Git o pisado de `timeline.json` entre ambos agentes** | **Medio / Media** | Dos tareas modifican el mismo contrato o tokens simultáneamente. | Aplicar `scope_paths` estricto en SQLite + `worktree_ref`, asignar un único propietario por iteración a `timeline.json` y `tokens.json`, y validar cambios en `revision` antes de hacer *merge*. |
| **R-13** | **Scripts o telemetría oculta al instalar skills externas** | **Medio / Media** | Skills oficiales con instrucciones hacia servicios cloud o llamadas de red no deseadas. | Inspeccionar por `diff` cada `SKILL.md` y carpeta `scripts/` de `remotion-dev/skills` y `heygen-com/hyperframes` antes de fijarlas en `.agents/skills/`. |

---

## 2. Mejoras concretas recomendadas antes de implementar (V2.1)

1. **Actualizar `VIDEO_PIPELINE.md` con el esquema completo de PoC:**
   - Añadir sección `transitions[]` (con `type`, `durationFrames`, `fromSceneId`, `toSceneId`) y regla matemática de validación con solapamiento.
   - Añadir sección `captions` (fuente de tiempos `@remotion/captions` o `.ass`, zona segura vertical `1080x1920` y modo de render `remotion-rgba` vs `ffmpeg-libass`).
   - Corregir la receta de FFmpeg para especificar `overlay=format=auto:alpha=straight` (compositing en RGB), conversión única sRGB → BT.709 `tv`, cama de audio base (`anullsrc`) y *ducking* (`sidechaincompress`).
2. **Completar `SKILLS_CATALOG.md`:**
   - Incluir `remotion-captions` dentro del bloque oficial de Remotion y listar explícitamente las *Core Skills* de HyperFrames (`hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `reverse-any-video`, `style-sampling`), marcando cuáles aplican al flujo local.
   - Añadir las skills propias `vertical-design-system` y `audio-subtitles-qa`.
3. **Añadir perfil intermedio FFV1 / ProRes 4444 en `COMPATIBILITY.md` y `ADR-04`:**
   - Evaluar en Fase 2–3 `ProRes 4444` y `FFV1` con alfa como sustitutos de secuencias PNG en renders largos para evitar cuellos de botella de E/S en Windows NTFS.
4. **Alinear `IMPLEMENTATION_PLAN.md`:**
   - Integrar la PoC vertical de **15 segundos (`1080x1920` @ 30 FPS, 450 frames)** definida en [VIDEO_POC_PLAN.md](file:///e:/proyectos/redes/VIDEO_POC_PLAN.md) como criterio de aceptación de Fase 3, manteniendo el fixture técnico de 8s (o integrándolo como prueba unitaria de Fase 2).
   - Definir explícitamente el plan de contingencia de Fase 0 para Python real y SQLite `>= 3.51.3` en Windows.
