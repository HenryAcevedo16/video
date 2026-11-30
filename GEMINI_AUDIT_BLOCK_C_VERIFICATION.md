# Verificación independiente · Bloque C (Arquitectura audiovisual)

- **Verificador:** Gemini Hydrogen (conversación nueva independiente: `221ea22f-2243-4513-9ad1-ddaa55604e04`)
- **Fecha:** 29 de noviembre de 2026
- **Documento auditado:** [`CLAUDE_AUDIT_BLOCK_C.md`](file:///E:/proyectos/redes/CLAUDE_AUDIT_BLOCK_C.md)
  - **Tamaño verificado en disco:** `51 360` bytes (coincide exactamente)
  - **SHA-256 verificado en disco:** `38ba42e6b10de2afd862abfd5e25f2520b27e7a3c832efd9107cca65050dd18e` (coincide exactamente)
- **Encargo de referencia:** [`ENCARGO_VERIFICACION_BLOQUE_C.md`](file:///E:/proyectos/redes/ENCARGO_VERIFICACION_BLOQUE_C.md)
  - *Nota:* `ENCARGO_BLOQUE_C.md` no existe en la raíz del proyecto (como ya declaró Claude en `§2`).

| Ámbito | Veredicto de Claude | Veredicto independiente (Gemini) |
| --- | --- | --- |
| Arquitectura audiovisual propuesta | REQUIERE CORRECCIONES | **REQUIERE CORRECCIONES** |
| Contratos F3.1 | APROBADO CON LIMITACIONES | **APROBADO CON LIMITACIONES** |
| Preparación de F3.2a | APROBADO CON LIMITACIONES | **APROBADO CON LIMITACIONES** |
| Composición híbrida | REQUIERE CORRECCIONES | **REQUIERE CORRECCIONES** |
| Producción real | BLOQUEADO | **BLOQUEADO** |
| **Global** | **REQUIERE CORRECCIONES** | **REQUIERE CORRECCIONES** |

---

## 1. Resumen ejecutivo

La auditoría de Claude sobre el Bloque C es técnicamente sólida, precisa en sus diagnósticos de esquemas y código, y exacta en su aritmética de color, audio y almacenamiento. Tras contrastar los **23 hallazgos (`C-001` a `C-023`)** contra los contratos, scripts, informes y documentación oficial externa, se **confirman 22 hallazgos**, se **confirma parcialmente 1 (`C-011`)** y no se refuta ni queda sin verificar ninguno.

**Coincidencias principales:**
1. Los contratos **v1 (F3.1)** son correctos para la PoC vertical de 15 s (450 frames) y el banco de 8 s (240 frames), pero **insuficientes para producción real**: solo admiten `1080×1920` a `30/1` FPS (`C-001`), no expresan `props`, recortes ni transformaciones (`C-002`), no permiten pistas de video nativas (`C-003`) y carecen de metadatos de derechos (`C-009`).
2. **F3.2a** requiere congelar antes de medir las conversiones explícitas de matriz/rango en ProRes 4444, el fixture unificado con gradientes/bordes/sombras y la implementación concreta de SSIM (`C-005`), además de definir los valores esperados de color de salida (`C-004`).
3. **Producción real está bloqueada**: no existen adaptadores, compositor FFmpeg, trabajador local, ingesta normalizada ni matriz de derechos aprobada.

**Matices y discrepancias principales:**
1. **`C-011` (Segundo motor — decisión abierta):** se confirma que F3.3 exige hoy dos adaptadores (ADR-13) sin un caso medido que demuestre que Remotion no basta; sin embargo, la preferencia provisional de ChatGPT de mantener **dos adaptadores mínimos** listos para uso selectivo (sin obligación de usar ambos en cada pieza) es una alternativa arquitectónica válida frente a diferir el segundo adaptador a `F3.3b`. La decisión corresponde al productor.
2. **Aritmética `C-004` y `C-008`:** los cálculos de Claude son exactos (`32 → 17/44` y `128 → 115/135` en RGB `0–255` completo; `298,6 GB` para 20 min `1080p30` RGBA8), pero conviene explicitar que `17/44/115/135` son códigos RGB full-range (no Y legal `16–235`) y que `298,60 GB` equivale a `278,09 GiB` frente a `213,2 GiB` libres.
3. **Licencias y skills (`V8`):** esta verificación cierra la investigación documental externa pendiente de Remotion (v4 vs v5.0), HyperFrames (`Apache-2.0`), GSAP (`Standard License` gratuita tras Webflow salvo herramientas competidoras), FFmpeg GPL v3 + patentes H.264/AAC, Chrome for Testing, fuentes OFL, Fish Speech (código BSD-3 vs pesos bajo Fish Audio Community/Research License) y política oficial de Rockstar/Take-Two.

| Clasificación | Cantidad | IDs |
| --- | ---: | --- |
| **CONFIRMADO** | **22** | C-001, C-002, C-003, C-004, C-005, C-006, C-007, C-008, C-009, C-010, C-012, C-013, C-014, C-015, C-016, C-017, C-018, C-019, C-020, C-021, C-022, C-023 |
| **PARCIALMENTE CONFIRMADO** | **1** | C-011 |
| **REFUTADO** | **0** | — |
| **NO VERIFICABLE** | **0** | — |
| **Total** | **23** | |

---

## 2. Integridad, alcance y método

- **Integridad:** verificado con `Get-FileHash -Algorithm SHA256` y `Get-Item` sobre `CLAUDE_AUDIT_BLOCK_C.md` (`51 360` bytes, `38ba42e6b10de2afd862abfd5e25f2520b27e7a3c832efd9107cca65050dd18e`).
- **Independencia contextual:** conversación nueva (`221ea22f-2243-4513-9ad1-ddaa55604e04`).
- **Alcance ejecutado (solo lectura / puro en memoria):**
  - Lectura directa de documentos rectores, planes, informes de Fase 0–3, auditorías A/B, `packages/contracts/*`, `tests/test_audiovisual_contracts.py`, `scripts/phase0-media.mjs`, `scripts/phase0-hyperframes.mjs`, `scripts/phase0-remotion/*`, manifiestos/licencias en `phase0-downloads/hyperframes/` y `scripts/phase0-remotion/node_modules/`.
  - Diagnósticos de solo lectura: `ffmpeg -h encoder=prores_ks|ffv1|png` y `-filters`.
  - Comprobaciones puras en memoria con `.\.venv\Scripts\python.exe -B`: ejecución de `validate.validate_project` sobre `poc-450.json` y `benchmark-240.json`, aritmética de transferencia sRGB/BT.709/gamma 2.4, muestreo racional `30000/1001` y cotas RGBA8.
  - Consultas web públicas oficiales para licencias, políticas y skills.
- **No ejecutado (por restricción del encargo):** renders, benchmarks, suites de pruebas, FFmpeg de procesamiento, instalaciones, descargas, cambios de código/contratos, Git, acceso a DB de producción o credenciales.

---

## 3. Fuentes locales y oficiales consultadas

- **Locales:** [`AGENTS.md`](file:///E:/proyectos/redes/AGENTS.md), [`CLAUDE.md`](file:///E:/proyectos/redes/CLAUDE.md), [`ARCHITECTURE_V2.1.md`](file:///E:/proyectos/redes/ARCHITECTURE_V2.1.md), [`DECISIONS.md`](file:///E:/proyectos/redes/DECISIONS.md), [`PHASE_3_IMPLEMENTATION_PLAN.md`](file:///E:/proyectos/redes/PHASE_3_IMPLEMENTATION_PLAN.md), [`PHASE_3_CHECKLIST.md`](file:///E:/proyectos/redes/PHASE_3_CHECKLIST.md), [`PHASE_3_1_IMPLEMENTATION_REPORT.md`](file:///E:/proyectos/redes/PHASE_3_1_IMPLEMENTATION_REPORT.md), [`PHASE_3_1_TEST_RESULTS.md`](file:///E:/proyectos/redes/PHASE_3_1_TEST_RESULTS.md), [`GEMINI_PHASE_3_1_AUDIT.md`](file:///E:/proyectos/redes/GEMINI_PHASE_3_1_AUDIT.md), [`GEMINI_PHASE_3_REVIEW.md`](file:///E:/proyectos/redes/GEMINI_PHASE_3_REVIEW.md), [`PHASE_3_CORRECTIONS_REPORT.md`](file:///E:/proyectos/redes/PHASE_3_CORRECTIONS_REPORT.md), [`PHASE_3_RISKS_AND_IMPROVEMENTS.md`](file:///E:/proyectos/redes/PHASE_3_RISKS_AND_IMPROVEMENTS.md), [`PHASE_0_FINAL_REPORT.md`](file:///E:/proyectos/redes/PHASE_0_FINAL_REPORT.md), [`ENVIRONMENT_REPORT.md`](file:///E:/proyectos/redes/ENVIRONMENT_REPORT.md), [`COMPATIBILITY.md`](file:///E:/proyectos/redes/COMPATIBILITY.md), [`POST_NODE_UPGRADE_REGRESSION_REPORT.md`](file:///E:/proyectos/redes/POST_NODE_UPGRADE_REGRESSION_REPORT.md), [`VIDEO_PIPELINE.md`](file:///E:/proyectos/redes/VIDEO_PIPELINE.md), [`SKILLS_CATALOG.md`](file:///E:/proyectos/redes/SKILLS_CATALOG.md), [`GEMINI_AUDIT_BLOCK_A_VERIFICATION.md`](file:///E:/proyectos/redes/GEMINI_AUDIT_BLOCK_A_VERIFICATION.md), [`GEMINI_AUDIT_BLOCK_B_VERIFICATION.md`](file:///E:/proyectos/redes/GEMINI_AUDIT_BLOCK_B_VERIFICATION.md), [`videos/arthur-morgan/PROJECT.md`](file:///E:/proyectos/redes/videos/arthur-morgan/PROJECT.md), [`packages/contracts/`](file:///E:/proyectos/redes/packages/contracts/validate.py), [`tests/test_audiovisual_contracts.py`](file:///E:/proyectos/redes/tests/test_audiovisual_contracts.py), [`scripts/phase0-media.mjs`](file:///E:/proyectos/redes/scripts/phase0-media.mjs), [`scripts/phase0-hyperframes.mjs`](file:///E:/proyectos/redes/scripts/phase0-hyperframes.mjs), [`scripts/phase0-remotion/`](file:///E:/proyectos/redes/scripts/phase0-remotion/verify.mjs), [`phase0-downloads/hyperframes/package.json`](file:///E:/proyectos/redes/phase0-downloads/hyperframes/package.json).
- **Oficiales externas (consultadas el 29 de noviembre de 2026):** `remotion.dev` (términos, telemetría, skills), `github.com/remotion-dev/skills`, `github.com/heygen-com/hyperframes`, `gsap.com` (Standard License), `ffmpeg.org/legal.html`, `policies.google.com/terms` / Chrome for Testing, `openfontlicense.org` / `sil.org`, `github.com/fishaudio/fish-speech`, `rockstargames.com` (Policy on posting copyrighted material).

---

## 4. Verificación individual de los 23 hallazgos (`C-001` a `C-023`)

*Naturaleza:* `RD` = restricción deliberada de v1 · `DP` = defecto respecto al plan vigente · `EP` = extensión necesaria para producción. *Puerta:* último hito antes del cual debe resolverse.

| ID | Estado | Naturaleza | Evidencia directa (archivo y líneas) | Sev. / Prio. / Puerta | Certeza | Solución mínima / Alternativa / Dep. A-B |
| --- | --- | --- | --- | --- | --- | --- |
| **C-001** | **CONFIRMADO** | RD / EP | `timeline.schema.json:18-50`, `manifest.schema.json:32-64` fijan `1080×1920` y `30/1`. `ARCHITECTURE_V2.1.md:26`. | Alto / P2 / Antes de F3.3 | Alta | Perfiles enumerados v2 (`1080×1920`, `1920×1080`, `30/1`, `60/1`). Alt.: declarar primera entrega solo vertical. Dep.: decisión formatos. |
| **C-002** | **CONFIRMADO** | RD / EP | `timeline.schema.json:263-362` (`additionalProperties: false`) rechaza `props`, `sourceInFrame`, posición y mezcla. | Alto / P2 / Antes de F3.3 | Alta | Contratos v2 con `props` tipados, recorte fuente y transformaciones solo en media nativa. Alt.: JSON de datos como recurso con huella. Dep.: C-007. |
| **C-003** | **CONFIRMADO** | EP | `validate.py:210-212` exige `kind == "engine-source"` en toda capa/base; `timeline.schema.json:109` admite `video` sin metadatos ni uso en capas. | Alto / P2 / Decidir antes de F3.3; implementar antes de F3.4 | Alta | Añadir `sourceType: "media"` procesada por FFmpeg con recorte, FPS, color y audio. Alt.: clips precompuestos fuera del motor. Dep.: C-002, C-018, C-004. |
| **C-004** | **CONFIRMADO** | DP | `phase0-media.mjs:96-108` y `verify.mjs:52-62` solo validan etiquetas BT.709. Cálculo verificado: RGB `32→16.57/43.63`, `128→115.33/134.62` (en 0–255). | Alto / P2 / Antes de F3.4 (parches en F3.2a) | Alta (carencia) / Media (efecto) | Definir objetivo visual (sRGB→BT.709 vs BT.1886), valores esperados por parche y comparar 3 rutas. Alt.: posponer cambio de transferencia hasta medir. Dep.: V3/V8. |
| **C-005** | **CONFIRMADO** | DP | `phase0-media.mjs:83` codifica ProRes sin matriz/rango explícitos; `PHASE_3_IMPLEMENTATION_PLAN.md:47,53,59,63,70` exige congelar máscaras, gradientes y SSIM antes de medir. | Medio / P2 / Antes de F3.2a | Alta | «Paso 0» F3.2a con protocolo congelado (§6 de este informe). Alt.: limitar primer banco a PNG y FFV1. Dep.: B-005. |
| **C-006** | **CONFIRMADO** | IP / DP | `verify.mjs:12,38-39` y `phase0-hyperframes.mjs:18-19` usan Chrome del sistema; `index.tsx:10` Arial; `phase0-downloads/hyperframes/package.json` `^0.9.104`; `dist/vendor/npm/` tiene `gsap@3.14.2` y `3.15.0`. | Alto / P2 / Antes de F3.3 | Alta | Fijar Chrome for Testing, fuentes locales por huella, lockfile en raíz y versión única de GSAP. Alt.: registrar versión efectiva y rechazar si cambia. Dep.: A-004, A-019. |
| **C-007** | **CONFIRMADO** | DP | `validate.py:304-319` y `manifest.schema.json` no capturan árbol de código, lockfile, `timelineSha256`, versiones ni formatos no-PNG (`F31-O1`). `ARCHITECTURE_V2.1.md:54`. | Alto / P2 / Antes de F3.3 | Alta | Manifiesto v2 con bloque de entorno, `timelineSha256`, hash de árbol de fuentes y lockfile. Alt.: desactivar caché hasta implementarlo. Dep.: C-006, A-004. |
| **C-008** | **CONFIRMADO** | DP | Cálculo verificado: 20 min `1080p30` RGBA8 = `298,60 GB` (`278,09 GiB`) > `213,2 GiB` libres (`ENVIRONMENT_REPORT.md:29`). `ARCHITECTURE_V2.1.md:54`. | Alto / P2 / Antes de F3.4 | Media-alta | Segmentación con handles, PNG solo con alfa real, presupuesto de disco y GC por referencias. Alt.: limitar duración y capas hasta medir. Dep.: C-005, C-007. |
| **C-009** | **CONFIRMADO** | DP | `timeline.schema.json:114-159` rechaza campos de licencia (`additionalProperties: false`). `PHASE_3_IMPLEMENTATION_PLAN.md:31` exige derechos. | Alto / P2 / Antes de producción real | Alta | Registro de derechos por proyecto + puerta de aprobación del productor (`B-014`). Alt.: hoja de proyecto revisada antes de publicar. Dep.: B-005, B-014. |
| **C-010** | **CONFIRMADO** | IP | `POST_NODE_UPGRADE_REGRESSION_REPORT.md:5,95` (sin renders tras Node 24.22.3). `phase0-media.mjs:56-135` usa 64×112 plano y filtros separados. | Medio / P2 / Antes de F3.3 | Alta | Repetir diagnósticos de Fase 0 con autorización + probar grafo combinado completo. Alt.: primer hito de F3.3. Dep.: B-005. |
| **C-011** | **PARCIALMENTE CONFIRMADO** | DP / Decisión | `PHASE_3_IMPLEMENTATION_PLAN.md:13` exige 2 adaptadores (ADR-13) sin caso medido que justifique 2.º motor. *Matiz:* mantener 2 adaptadores mínimos selectivos es opción válida de ChatGPT. | Medio / P2 / Antes de F3.3 | Media | Decisión del productor entre diferir 2.º adaptador a `F3.3b` o construir 2 mínimos selectivos. Dep.: ADR-13. |
| **C-012** | **CONFIRMADO** | DP | `PHASE_3_IMPLEMENTATION_PLAN.md:15-18` deja worker/PoC al final y coteja skills después con el worker (`GEMINI_PHASE_3_REVIEW.md:80-81`). | Medio / P2 / Antes de F3.3 | Media | Adelantar corte extremo a extremo mínimo tras primer adaptador. Alt.: mantener orden con prueba E2E mínima tras F3.4. Dep.: C-011, ADR-13. |
| **C-013** | **CONFIRMADO** | RD / EP | `timeline.schema.json:434-540` solo admite `voice, music, sfx` con `gainDb` fijo; sin fundidos, ducking ni LUFS; `validate.py:154-170` solo WAV PCM. | Medio / P2 / Antes de F3.4 | Alta | Añadir rol `gameplay`, envolventes, parámetros de ducking y objetivos LUFS/TP por perfil. Alt.: premezcla externa registrada como pista única. Dep.: C-018. |
| **C-014** | **CONFIRMADO** | RD / EP | `validate.py:259-266,287-301` usa frames del máster; `captions.schema.json` sin idioma, límites ni SRT/VTT (`F31-O2`). | Medio / P2 / Antes de producción real | Alta | Anclaje relativo a escena/pista en v2, idioma y exportación SRT/VTT. Alt.: herramienta determinista de desplazamiento. Dep.: C-002. |
| **C-015** | **CONFIRMADO** | RD / EP | `design.schema.json:84-115` tiene un solo `safeArea`; `tokens.json:24-29` fija caja de subtítulos; sin sombras, bordes ni radios. | Medio / P2 / Antes de F3.3 | Alta | Separar zonas seguras por plataforma de cajas de contenido. Alt.: extensiones por motor fuera de equivalencia. Dep.: C-001. |
| **C-016** | **CONFIRMADO** | DP | `PHASE_3_IMPLEMENTATION_PLAN.md:38,70` no define profundidad de trabajo, dithering, posición de croma ni filtro de submuestreo. | Medio / P2 / Antes de F3.4 | Media | Fijar formato efectivo del grafo, croma, dithering y parches de degradado/texto fino. Alt.: subir profundidad solo si medición falla. Dep.: C-004. |
| **C-017** | **CONFIRMADO** | DN | `ARCHITECTURE_V2.1.md:13` y `PHASE_3_IMPLEMENTATION_PLAN.md:41-43` sin esquema de trabajo, máquina de estados ni aislamiento de Node/FFmpeg. | Medio / P1 / Antes de F3.6 | Alta | CLI primero con contrato de trabajo, kill de árbol de procesos, límites y staging. Alt.: CLI manual por el productor. Dep.: A-004, A-012, B-005. |
| **C-018** | **CONFIRMADO** | DN | `VIDEO_PIPELINE.md:46` define ingesta sin contrato ni scripts para VFR/CFR, 60→30, color de captura, audio 48 kHz ni proxies. | Medio / P2 / Antes de producción real | Alta | Contrato de ingesta con `ffprobe` y derivado normalizado con huella. Alt.: captura con parámetros fijos validados. Dep.: C-003, C-007. |
| **C-019** | **CONFIRMADO** | EP | Ningún contrato enlaza `guiones/`, `investigacion/`, IDs de escena en `timeline.json` y fuentes. | Medio / P2 / Antes de producción real | Alta | IDs de escena compartidos + tabla afirmación–fuente en `guiones/`. Alt.: convención en ficha de tarea (`B-003`). Dep.: B-003, B-006. |
| **C-020** | **CONFIRMADO** | DN | `.agents/skills/` solo tiene las 7 skills de Fase 2 + `phase0-test`; ninguna skill audiovisual está instalada ni auditada. | Medio / P2 / Antes de F3.5 | Media | Instalar conjunto mínimo (§9 de este informe) tras auditar scripts/licencia/red. Alt.: guías de referencia sin instalar. Dep.: C-011, B-005. |
| **C-021** | **CONFIRMADO** | DN | Licencias dispersas; faltaba verificar GSAP, Fish Speech, Rockstar/Take-Two, FFmpeg patentes y Chrome. | Medio / P2 / Antes de producción real | Alta (cubierto en §8) | Usar matriz verificada (§8) y decidir voz/entidad del productor. Alt.: voz humana con consentimiento escrito. Dep.: productor. |
| **C-022** | **CONFIRMADO** | IV / EP | `validate.py:97-106,144-145` recalcula SHA-256 de todos los activos en cada validación. | Bajo / P3 / Antes de F3.4 | Media | Caché `(path, size, mtime_ns) → sha256` en previsualización; hash completo obligatorio en entrega. Alt.: mantener hash completo. Dep.: A-018. |
| **C-023** | **CONFIRMADO** | IV (Doc) | `poc-450.json:160-186` usa `.txt` marcadores (`PHASE_3_1_IMPLEMENTATION_REPORT.md:36`). | Info / P3 / Sin bloqueo | Alta | Sustituir por composiciones/fuentes reales en F3.3. Dep.: C-006. |

---

## 5. Contrastes técnicos obligatorios (`V1`–`V9`)

### V1. Contratos y formatos
- **Coexistencia v1/v2:** mantener intactos `timeline.schema.json` v1 y `validate.py` para `benchmark-240.json` y `poc-450.json` (regresión aprobada). Introducir `schemaVersion: 2` en paralelo para producción.
- **Mínimo viable v2 (documental y reels):**
  - **Perfiles:** `vertical-1080x1920-30`, `horizontal-1920x1080-30`, y opcionalmente `60/1` (`horizontal-1920x1080-60`) o `30000/1001` solo si una fuente o entrega lo exige, manteniendo reloj racional `{num, den}` sin sobreingeniería. Distinguir explícitamente `sourceFps` (en `assets[].metadata.video`) de `canvas.fps` (salida).
  - **Capas y fuentes:** distinguir `sourceType: "engine"` (`props` tipados validados por esquema de plantilla) y `sourceType: "media"` (video/imagen nativo con `sourceInFrame`, `sourceOutFrame` o `durationFrames`, `crop`, `position/scale`, `blendMode` acotado).
  - **Audio y tiempos:** rol `gameplay` adicional a `voice/music/sfx`; anclaje de audio y subtítulos relativo a `sceneId` (o `trackId`) con desplazamiento en frames, manteniendo cálculo de muestras desde origen.

### V2. Arquitectura y motores
| Criterio | A. Remotion + FFmpeg | B. HyperFrames + FFmpeg | C. Híbrida fija | D. Selección por escena + FFmpeg |
| --- | --- | --- | --- | --- |
| **Mantenimiento** | Bajo (1 runtime React/TSX) | Bajo-medio (CLI 0.9.x, HTML/GSAP) | Alto (2 runtimes + paridad tokens) | Medio (1 habitual, 2.º bajo demanda) |
| **Calidad y reutilización** | Alta (componentes tipados, `@remotion/captions`) | Alta en tipografía/CSS (por medir a escala) | Alta | Alta |
| **Windows y determinismo** | Chrome for Testing + `renderFrames`/CLI, sandbox activo | Puppeteer + perfil temporal por intento, fuera sandbox consola | Doble superficie de navegador | Igual que el motor usado |
| **Capacidades documentadas** | Composición React por frame nativo | Timeline GSAP pausada + `seek` | Ambas | Ambas si se habilitan |

- **Contraste Claude vs. ChatGPT:** Claude propone diferir el 2.º adaptador hasta que una escena lo justifique (`F3.3b`); ChatGPT prefiere tener **ambos adaptadores básicos operativos** sin obligar a usar ambos en cada pieza. Ambos enfoques convergen en **Arquitectura D** (selección por escena + FFmpeg para video nativo y montaje). No se declara ganador por rendimiento sin benchmark.
- **GSAP:** limitarlo a **HyperFrames** es una **regla práctica útil** para evitar un segundo reloj en Remotion (donde `useCurrentFrame()` es determinista por diseño), aunque no es una imposibilidad técnica si se usa `gsap.timeline({paused:true}).seek(frame/fps)` probado frame a frame. La decisión final queda abierta al productor.

### V3. F3.2a y color
- **Aritmética verificada (RGB full `0–255`):**
  - Código sRGB `32` (`c = 32/255 ≈ 0.12549`, luz lineal sRGB `L ≈ 0.01444`):
    - Aplicando **OETF BT.709** (`4.5·L` para `L < 0.018`): `16.57` (**17**).
    - Aplicando **gamma inversa 2.4** (`L^(1/2.4)`): `43.63` (**44**).
  - Código sRGB `128` (`c = 128/255 ≈ 0.50196`, `L ≈ 0.21586`):
    - Aplicando **OETF BT.709** (`1.099·L^0.45 - 0.099`): `115.33` (**115**).
    - Aplicando **gamma inversa 2.4**: `134.62` (**135**).
  - *Nota crítica:* estos valores son en **RGB full-range (`0–255`)**, no en luma legal **Y (`16–235`)** (donde sRGB `32` bajo BT.709 OETF da `Y = 30.23` y `128` da `Y = 115.05`). **Etiquetar** (`-color_trc bt709`) sin transformar valores deja los códigos sRGB intactos; **transformar** con `zscale` (`transferin=iec61966-2-1:transfer=709:range=limited`) cambia los valores numéricos. Si la pantalla objetivo sigue EOTF BT.1886 (~gamma 2.4), la curva de cámara BT.709 comprime/altera sombras respecto a la vista previa sRGB del navegador: debe decidirse el objetivo visual y validarse con parches en reproductores objetivo.
- **Mezcla y alfa:** la mezcla en espacio sRGB (`overlay=format=rgb:alpha=straight`) reproduce el comportamiento CSS/Canvas del navegador, pero difiere físicamente de la mezcla lineal en bordes y fundidos. El alfa premultiplicado requiere `unpremultiply` antes de `alpha=straight`, lo que en 8 bits cuantiza errores en alfa bajo (`1–15`).
- **Candidatos verificados en build local FFmpeg `9.0.2`:**
  - `png`: `rgba` (8 bits, sin pérdida).
  - `ffv1`: `bgra` (8 bits, sin pérdida, confirmado en `-h encoder=ffv1`).
  - `prores_ks`: `yuva444p10le` (10 bits YUVA, con pérdida, confirmado en `-h encoder=prores_ks`; requiere declarar matriz/rango explícitos ida y vuelta).
- **Propuesta de protocolo congelado F3.2a (sin ejecutar):**
  - Fixture determinista: `240` frames (`8 s`, `1080×1920`, `30/1` CFR), `384 000` muestras PCM 48 kHz por canal, `corte` en frame `90`, incluyendo: parches sólidos (neutros + saturados), gradiente 256 niveles, bordes finos 1 px, sombras suaves, RGB oculto con `alpha=0` y marcador temporal visible por índice de frame.
  - Máscaras fijas por ROI (interior sólido, alfa parcial `1–15 / 16–63 / 64–254`, borde/gradiente, fondo `alpha=0`) y composición sobre `#FFFFFF` y `#0A0A0A`.
  - Métricas: filtros `ssim`/`psnr` de FFmpeg documentados sobre ROI; errores por banda de alfa; `1` calentamiento + `>=3` repeticiones calientes reportando mediana, disco y RAM pico cuando sea fiable.
  - *Revisión de umbrales:* `Δ <= 2 LSB` (salto máx. en gradiente) y `Δ <= 3 LSB` (parches sólidos en entrega H.264 `yuv420p`) son adecuados para parches uniformes, pero en **bordes finos y croma 4:2:0** la submuestreo introduce error mayor; mantener separados el banco de **intermedios** (F3.2a), la **entrega H.264** (F3.4) y la **comparación de motores** (F3.2b).

### V4. Reproducibilidad y escalado
- **Entorno y versiones:** fijar `package-lock.json` en raíz (o `packages/render/`), versión única de GSAP, fuentes locales por SHA-256 y binario de **Chrome for Testing** fijado (evitando auto-actualizaciones del Chrome de sistema).
- **Caché e invalidación:** separar huella de receta (timeline canonizado + árbol de fuentes/imports + lockfile + tokens + entorno efectivo) de huella de contenido. Para previsualización puede usarse caché `(path, size, mtime_ns) → sha256`, pero la **entrega y promoción** exigen SHA-256 completo del contenido.
- **Disco y segmentos (`C-008`):** `1920×1080×4` a `30 FPS` = `248,832 MB/s` (`~14,93 GB` / `13,90 GiB` por minuto; `298,60 GB` / `278,09 GiB` en 20 min por capa sin comprimir). Aunque PNG comprime, un documental largo requiere **render/composición por segmentos con handles** para transiciones, PNG RGBA solo en capas con transparencia real y limpieza segura por conteo de referencias.
- **Repetibilidad:** distinguir repetibilidad bit-a-bit en el mismo entorno (mismo Chrome/OS/GPU-off) de tolerancia perceptual entre entornos distintos.

### V5. Audio, subtítulos e ingesta
- **Reloj racional:** fórmula `_sample_at` (`round(frame * 48000 * den / num)`) verificada para `30000/1001`: frames `1, 2, 1001` → muestras **`1602, 3203, 1 603 202`** (exacto).
- **AAC priming:** mantener la regla de medir `PTS` / `Skip Samples` / `discard_padding` en el decodificador de referencia sin restar dos veces.
- **Ingesta y mezcla:** normalizar VFR a CFR en ingesta (`ffprobe` + derivado con huella), audio a PCM 48 kHz; añadir rol `gameplay`, fundidos, ducking y objetivos de sonoridad/true peak **por perfil** (p. ej. redes verticales vs YouTube largo, sin imponer un único LUFS universal).
- **Subtítulos y caso largo:** validar glifos españoles (`áéíóúüñ¿¡€`), corte de línea, velocidad de lectura y zonas seguras por perfil; en largos, verificar marcas periódicas de inicio/medio/fin y uniones de segmentos sin deriva ni clics.

### V6. Worker, seguridad y colaboración
- **CLI primero:** iniciar con CLI (`render <job.json>`) ejecutada manualmente por el productor con concurrencia `1`; diferir un MCP audiovisual a cuando exista autorización verificable (`B-005`).
- **Seguridad y Windows:** el sandbox de Chrome **no** aísla Node.js ni FFmpeg (que corren con permisos del usuario de Windows), y una skill es solo instrucción, no frontera de seguridad. Exigir instantáneas validadas, directorio staging acotado, sin red por defecto, límites de tiempo/disco y cancelación real del árbol de procesos (`taskkill /T /F` + cierre de handles antes de promover).
- **Dependencias A/B:** `A-004` (Git local), `A-016` (validadores ruta), `A-019` (manifiestos) y `B-003` (ficha) bloquean antes de F3.3; `A-008` (linaje artefactos) y `A-018` (hash asíncrono) antes de F3.4; `A-012` (límites) antes de F3.6; `A-009` (ámbito por pieza), `B-006` y `B-014` (revisión y derechos) antes de producción. Mantener `B-005` (autorización manual verificable) antes de F3.2a.

### V7. Derechos y narrativa
- **Registro por proyecto:** un `assets-rights.json` por proyecto (`videos/<proyecto>/`) evita duplicar licencias en cada `timeline.json` y permite que los fixtures sintéticos (`packages/contracts/fixtures/`) no queden bloqueados por reglas de producción. Campos mínimos: `assetId`, ruta, SHA-256, origen/fecha, titular/autor, licencia/política, usos permitidos (monetización/terceros), restricciones/atribución, derivado de y estado (`pendiente / aprobado / excluido`).
- **Trazabilidad Arthur Morgan (propuesta mínima, sin redactar guion):**
  - Convención de IDs de escena: `<pieza>-s<NN>-<slug>` (ej. `p1-s01-contexto`, `r1-s01-gancho`).
  - Tabla afirmación–fuente en `guiones/<pieza>-fuentes.md`: `| Claim ID | Escena ID | Afirmación verificable | Fuente primaria (URL/libro/archivo) | Fecha consulta | Estado revisión |`.

### V8. Investigación oficial de licencias y skills

#### Matriz de licencias y costes verificada
| Componente | Versión / Alcance | Licencia / Términos verificados | Condiciones clave, telemetría y costes | Fuente oficial y fecha (29 nov 2026) |
| --- | --- | --- | --- | --- |
| **Remotion** | `4.0.547` (y cambios v5.0) | **Remotion License** (Free License vs Company License). `@remotion/captions` es MIT. | Free License: individuo, empresa ≤3 empleados, sin ánimo de lucro o evaluación (incluye uso comercial). ≥4 empleados o SaaS/productos automatizados: Company License de pago. En **v5.0**, telemetría obligatoria para *Automators*; `free-license` en web/SSR instrumentado envía evento; `renderFrames()` local sin key no envía automáticamente. | [remotion.dev/docs/terms](https://www.remotion.dev/docs/terms), [telemetry](https://www.remotion.dev/docs/telemetry) (2026-11-29) |
| **HyperFrames** | `0.9.104` | **Apache-2.0** (en `package.json`; falta archivo `LICENSE` en el paquete npm instalado). | Uso local gratuito (CLI, preview, render). Funciones alojadas/cloud/catálogo quedan fuera. Telemetría desactivable con `HYPERFRAMES_NO_TELEMETRY=1` y `DO_NOT_TRACK=1`. | [github.com/heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) (2026-11-29) |
| **GSAP** | `3.14.2` / `3.15.0` (en HyperFrames) | **GSAP Standard License** (propietaria, gratuita). | Gratuita para uso comercial y clientes (incluidos plugins antes de pago tras adquisición por Webflow). **Restricción principal:** prohibido construir herramientas/constructores visuales no-code que compitan con Webflow. | [gsap.com/standard-license](https://gsap.com/standard-license) (2026-11-29) |
| **FFmpeg** | `9.0.2-full_build` (`gyan.dev`) | **GPL v3** (por `--enable-gpl --enable-version3`, incluye `libx264`). | Uso local permitido sin redistribución. Si se redistribuye el binario, obliga a cumplir GPL v3. **Patentes:** H.264 y AAC están cubiertos por patentes de terceros; FFmpeg no otorga licencia de patentes (sin conclusión jurídica universal). | [ffmpeg.org/legal.html](https://ffmpeg.org/legal.html) (2026-11-29) |
| **Chrome / Chromium** | Chrome `158.0.8127.37` / Chrome for Testing | **Google Terms of Service + Chrome Additional Terms** (componentes base BSD/open-source). | Chrome for Testing está diseñado explícitamente para automatización sin auto-updates; sujeto a los Términos de Chrome. No usar para navegación general. | [policies.google.com/terms](https://policies.google.com/terms) (2026-11-29) |
| **Fuentes** | Por elegir | Según familia (recomendado **SIL OFL 1.1**). | OFL 1.1 permite uso comercial, broadcast y render en video sin pago ni atribución en pantalla; si se redistribuye el archivo `.ttf/.otf`, debe acompañarse del texto OFL y copyright. | [openfontlicense.org](https://openfontlicense.org) (2026-11-29) |
| **Fish Speech** | Futuro adaptador TTS | Código **BSD-3-Clause**; pesos bajo **Fish Audio Community License** (y **Research License** en checkpoints como S2-Pro). | Community License permite uso comercial limitado solo bajo umbral de ingresos anual y prohíbe servicios alojados sin acuerdo; Research License prohíbe uso comercial. Requiere consentimiento explícito si clona voz humana. Hardware GPU/VRAM local o pago API si se usa nube. | [github.com/fishaudio/fish-speech](https://github.com/fishaudio/fish-speech) (2026-11-29) |
| **Rockstar / Take-Two** | Gameplay RDR2 (Arthur Morgan) | **Policy on posting copyrighted Rockstar Games material**. | Permite gameplay/playthroughs **no comerciales** (no paywalls, no venta directa, no promoción de productos externos). Prohíbe spoilers de finales/cutscenes aisladas y TV/espectáculos internos aislados. **Música con copyright:** riesgo de Content ID/desmonetización por discográficas. Monetización en YouTube es tolerada en la práctica pero **no garantizada** por el texto literal de la política. | [rockstargames.com](https://www.rockstargames.com) (2026-11-29) |

*Nota sobre costes:* el flujo local no requiere claves API ni nube para renderizar, pero **no es de coste cero** (hardware CPU/GPU/disco, posibles licencias de fuentes/música/voz y licencias de software si cambia el tamaño del equipo o entidad).

#### Catálogo de skills verificado
| Nombre propuesto | Existencia y tipo real | Repositorio / Origen oficial | Observación (red, scripts, dependencias) | Recomendación |
| --- | --- | --- | --- | --- |
| `remotion-best-practices` | **Real** (skill raíz / router) | `remotion-dev/skills` (GitHub) | Agrupa reglas modulares (`rules/`) y sub-skills. Existe plugin oficial de Remotion. | **Necesaria** (motor por defecto, F3.5) |
| `remotion-markup`, `remotion-render`, `remotion-captions`, `remotion-studio`, `remotion-license` | **Reales** (sub-skills / guías modulares de `remotion-dev/skills`) | `remotion-dev/skills` / `npx remotion skills add` | Cubren TSX, render, `@remotion/captions`, Studio y licencia. `remotion-license` es informativa. | Instalar subconjunto mínimo (`best-practices`, `markup`, `render`, `captions`) en F3.5 |
| `hyperframes`, `hyperframes-cli` | **Reales** (Core Skills) | `heygen-com/hyperframes` | Reglas de composición HTML/GSAP y CLI (`lint/preview/render`). | **Solo si se habilita 2.º motor** |
| `hyperframes-registry`, `media-use`, `reverse-any-video`, `style-sampling` | **Reales** (skills/catálogo oficial de HyperFrames) | `heygen-com/hyperframes` | `registry` y `media-use` implican acceso a catálogo/red o servicios externos. | **Aplazar / excluir del núcleo local** |
| `hybrid-composer`, `vertical-design-system`, `audio-subtitles-qa` | **Propuestas propias** (no existen aún) | `.agents/skills/` (a crear) | Renombrar `vertical-design-system` a `design-system` (o por perfil) y limitar `hybrid-composer` a planificación (el trabajo pesado es del CLI/worker). | **Necesarias** en F3.5 tras estabilizar interfaces |

### V9. Secuencia y pruebas
- **ADR-13 vigente:** `F3.1 → F3.2a → F3.3 → F3.2b → F3.4 → F3.5 → F3.6 → F3.7`.
- **Propuesta Claude §11:** `F3.2a → F3.1b (contratos v2) → F3.3a (1 adaptador) → F3.4a (corte E2E mínimo) → [F3.3b + F3.2b condicionales] → F3.4 → F3.6 (worker CLI) → F3.5 (skills) → F3.7 (PoC 450f + corto horizontal)`.
- **Evaluación:** la secuencia de Claude corrige tres problemas reales del plan actual: (1) completa v2 antes de codificar adaptadores, (2) adelanta una prueba E2E mínima (`F3.4a`) antes de construir todo el sistema, y (3) coloca `F3.6` (worker) antes de `F3.5` (skills). La única bifurcación abierta para el productor es si en `F3.3` se implementa **1 adaptador + 2.º condicional** (Claude) o **2 adaptadores mínimos selectivos** (preferencia de ChatGPT). Conservar la **PoC 450 frames / 15 s** como hito de aceptación híbrida real si ambos motores están activos. No se modifica ADR-13 en este turno.
- **Las 14 pruebas de Claude (§12):** todas son pertinentes y cubren las brechas detectadas; la **Prueba 1** y **Prueba 2** (parches) corresponden a F3.2a, **Pruebas 3–6** a F3.3, **Prueba 7** a F3.2b, **Pruebas 8–11** a F3.4, **Prueba 12** a F3.6, **Prueba 13** a F3.7 y **Prueba 14** a producción.

---

## 6. Protocolo F3.2a propuesto (para aprobación previa)

1. **Congelado previo:** SHA-256 de scripts generadores, fixture `240` frames (`8 s`, `1080×1920`, `30/1` CFR), `384 000` muestras PCM 48 kHz, máscaras ROI y comandos FFmpeg exactos (incluyendo `zscale`/matriz/rango explícitos en ida y vuelta para `prores_ks yuva444p10le`).
2. **Patrones obligatorios:** parches sólidos (neutros + saturados), gradiente de 256 niveles, líneas/bordes de 1 px, sombra con alfa suave, `alpha=0` con RGB no nulo (`[208,96,32]`) e índice de frame impreso.
3. **Ejecución:** 1 calentamiento + 3 repeticiones calientes por candidato (`PNG RGBA8`, `FFV1 bgra`, `ProRes 4444 yuva444p10le`), registrando mediana, dispersión, bytes/archivos en disco y memoria pico.
4. **Criterios de rechazo:** cualquier pérdida en PNG/FFV1 (`Δ > 0`), salto > 2 LSB en gradiente ProRes, contribución > 0 de `alpha=0` sobre `#FFFFFF`/`#0A0A0A`, desorden/duplicado temporal o matriz/rango no declarados. Separar este banco del test de entrega H.264 (`Δ <= 3 LSB` en parches sólidos) y de F3.2b.

---

## 7. Decisiones pendientes del productor

1. Confirmar formatos definitivos de `videos/arthur-morgan/` (Partes 1 y 2 y reels).
2. Elegir entre **1 adaptador por defecto + 2.º condicional** (Claude) o **2 adaptadores mínimos selectivos** (ChatGPT) bajo Arquitectura D.
3. Autorizar modificación de **ADR-13** para adoptar la secuencia revisada (`F3.2a → F3.1b → F3.3a → F3.4a → ...`).
4. Aprobar objetivo de color de salida y reproductores de referencia (V3).
5. Autorizar ejecución de F3.2a (tras congelar protocolo) y revalidación de renders bajo Node `24.22.3`.
6. Autorizar descarga de Chrome for Testing fijado, fuentes locales OFL y conjunto mínimo de skills.
7. Definir origen de voz (humana vs modelo local) y titularidad/entidad jurídica efectiva para confirmar elegibilidad de licencias.

---

## 8. Limitaciones

- Verificación estática, documental y de aritmética pura en memoria; no se ejecutaron renders, benchmarks, suites ni FFmpeg de procesamiento.
- No se accedió a la base de datos de producción `.local/`, credenciales ni `ENCARGO_BLOQUE_C.md` (ausente en la raíz).
- Las tolerancias de bordes finos bajo `yuv420p` y el rendimiento real de los motores quedan sujetos a medición tras autorización de F3.2a/F3.2b.
