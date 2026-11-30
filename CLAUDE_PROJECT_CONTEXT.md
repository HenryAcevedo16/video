# Contexto del proyecto para Claude

Punto de entrada para sesiones de Claude. Fotografía del **28 de noviembre de 2026**, escrita por Claude Sonnet 5.5 y actualizada el 29-11 con la [regresión posterior a Node](POST_NODE_UPGRADE_REGRESSION_REPORT.md) (§12) y el estado de la sesión (§18). Es contexto, no auditoría: no contiene veredicto arquitectónico.

**Cómo usarlo.** Lee este archivo, elige un área en el [índice de auditoría](#16-índice-de-referencias-por-área) y abre solo esas fuentes. Ante una contradicción, manda el archivo fuente. Este documento no se carga solo: [CLAUDE.md](CLAUDE.md), creado el 29-11, remite a él. Supera los 16 KB: Context Mode deniega leerlo entero, así que usa `Grep` y `Read` con rango. Entorno y gestión de contexto actualizados el mismo día (§12 y §18).

| Etiqueta | Significado |
| --- | --- |
| **[V]** | Verificado directamente en esta sesión (lectura de código, huellas, listado de archivos). Nada se ejecutó: ni pruebas ni renders |
| **[C]** | Reportado por Codex |
| **[G]** | Reportado por Gemini |
| **[D]** | Documentado en el repositorio, sin autor verificado |
| **[P]** | Pendiente de verificar |
| **[H]** | Hipótesis o inferencia propia |

## 1. Resumen ejecutivo

Estudio local en Windows donde varios agentes de IA colaboran mediante un servidor MCP `stdio` con SQLite, para producir contenido gaming vertical (YouTube, TikTok, Reels) y reutilizar la infraestructura en otros proyectos. Fases 0, 1 y 2 cerradas [D]. Fase 3 (audiovisual) pausada tras F3.1; el siguiente bloque es F3.2a, sin autorización de ejecución [D, productor]. Activación de agentes manual; no existe orquestador [D]. Claude no es todavía un actor del MCP [V].

## 2. Objetivos

- Mensajería, memoria, tareas, debate, revisión independiente, resolución de conflictos, artefactos y skills compartidas, con recuperación de contexto.
- Producción audiovisual híbrida; primer caso: documental sobre Arthur Morgan.
- Meta futura: una instrucción inicial del productor y coordinación hasta el resultado o hasta pedir una decisión. **No implementado.**

## 3. Arquitectura vigente

Referencia: [ARCHITECTURE_V2.1.md](ARCHITECTURE_V2.1.md). Orden de bloques y tolerancias: [plan de Fase 3](PHASE_3_IMPLEMENTATION_PLAN.md).

```text
Panel Codex  ─┐ stdio, --actor fijo ┌─ studio_collaboration (Python/FastMCP) ─ .local/collaboration.sqlite3
Panel Gemini ─┘                     └─ medios y entregables en disco (SQLite guarda metadatos)
Productor ─ trabajador local (NO implementado) ─ adaptadores Remotion / HyperFrames ─ FFmpeg ─ ffprobe/QA
Contrato compartido: timeline.json + design/tokens.json + captions.json + manifiestos (packages/contracts)
```

Principios: motores independientes, sin fusionar núcleos; trabajos deterministas fuera del MCP; reloj maestro racional en frames con intervalos semiabiertos; caché por contenido y staging por intento (**diseñados, sin código** [V]); sin API keys, endpoints privados ni sondeo con modelos.

## 4. Mapa del repositorio [V]

| Ruta | Responsabilidad | Tamaño |
| --- | --- | --- |
| [collaboration_server.py](collaboration_server.py) | Transporte `stdio`, registro de 15 herramientas, CLI (`--actor`, `--init`, `--backup`, `--restore`) | 169 líneas |
| [collaboration_mcp/service.py](collaboration_mcp/service.py) | Dominio: mensajes, tareas, reservas, idempotencia, memoria, artefactos, digest | 599 |
| [collaboration_mcp/database.py](collaboration_mcp/database.py) | Conexión, puerta de versión WAL, migraciones, respaldo | 109 |
| [collaboration_mcp/paths.py](collaboration_mcp/paths.py) | Rutas autorizadas, ámbitos, recursos editoriales, huellas | 88 |
| [collaboration_mcp/migrations/](collaboration_mcp/migrations/) | Esquema 3 en tres SQL (`001`–`003`) | |
| [packages/contracts/](packages/contracts/) | Cuatro esquemas JSON, [validate.py](packages/contracts/validate.py) (388 líneas) y fixtures | |
| [tests/](tests/) | 47 funciones de prueba: contratos 20, colaboración 10, auditoría Fase 1 17 | |
| [.agents/skills/](.agents/skills/) | 7 skills colaborativas y `phase0-test` | |
| [config/examples/](config/examples/) | Plantillas de registro MCP con marcador `PROJECT_ROOT` | |
| [.agents/mcp_config.json](.agents/mcp_config.json), [.codex/config.toml](.codex/config.toml) | Configuración de proyecto: **solo registran `phase0`**. `collaboration` está en la configuración global de usuario [D], no inspeccionada | |
| [CLAUDE.md](CLAUDE.md) | Instrucciones de Claude Code; importa `AGENTS.md` | creado tras la fotografía |
| [.claude/settings.json](.claude/settings.json) | Reglas de permisos de Claude Code del proyecto | creado tras la fotografía |
| [scripts/](scripts/) | Diagnósticos de Fase 0, lockfiles Python y npm | |
| `gemini-phase0-probes/` | Sondas de Gemini en Fase 0 | no leídas |
| `.local/` | Base activa, un respaldo, evidencias de fases 1 y 2, copias versionadas de informes | ignorado por `.gitignore` |
| `phase0-downloads/` | Runtimes, cachés y HyperFrames instalado | excluir de lectura |
| [videos/arthur-morgan/](videos/arthur-morgan/PROJECT.md) | Producción pendiente: solo `PROJECT.md` y carpetas. **No modificar** | |

**No existen** [V]: `packages/render/`, `scripts/qa/`, `videos/poc-hibrida/`, `.local/staging/`, skills audiovisuales propias, repositorio Git.

## 5. Componentes principales

### Servidor colaborativo [V]

| Mecanismo | Ubicación | Comportamiento observado en el código |
| --- | --- | --- |
| Actores | `service.py:16`, `collaboration_server.py:19` | `("codex", "gemini")` y `Literal` equivalente |
| Idempotencia | `service.py:87` (`mutation`) | Recibo por `(actor, operación, request_id)` con hash de argumentos; guarda el resultado completo, incluido `lease_token` |
| Reclamo | `service.py:306` | `BEGIN IMMEDIATE`; expira reservas; reconcilia rutas; excluye solapes físicos y editoriales |
| Reserva | `service.py:366` | Titular, token, vigencia y revisión esperada |
| Cierre | `service.py:375` | Mensaje y cierre atómicos. Si autor = titular, el destinatario es el primer otro actor de `ACTORS` |
| Estado `blocked` | `service.py` (digest), migración 003 | Derivado de `path_issue`; la columna `status` solo admite `pending`, `claimed`, `completed` |
| Artefactos | `service.py:503`, `paths.py:73` | Hash fuera de la transacción y recomprobación de `stat` dentro. Registra metadatos; **no copia bytes**, conservar versiones es convención |
| Editoriales | `paths.py:10-20` | `timeline.json` y `design/tokens.json` excluyentes entre worktrees (por nombre de recurso) |
| Rutas | `paths.py:23` | Rechaza absolutas, `..`, nombres reservados y salidas de raíz tras `resolve` |
| SQLite | `database.py` | `busy_timeout=5000`, `foreign_keys=ON`, `synchronous=FULL`, WAL con versión mínima corregida; un reintento al iniciar transacción |
| Digest | `service.py:574` | Hasta 12 candidatos y tope de 4 KiB |

`worktree_ref` es un directorio relativo; no implica Git [V].

### Validador de contratos

`validate.py` [V]: `_file:76` rutas portables, `_layout:182` escenas y transiciones, `_design:232`, `_audio:255`, `_captions:276`, `_manifest:304` (huellas y cabecera PNG de 33 bytes, sin decodificar imagen), `validate_project:340`, `main:375`.

## 6. Estado de fases

| Fase | Estado | Evidencia |
| --- | --- | --- |
| 0 Entorno | Cerrada [D] | [Informe](PHASE_0_FINAL_REPORT.md) |
| 1 Comunicación | Aprobada; persistencia confirmada por ambos paneles; 27/27 [D, G] | [Informe](PHASE_1_FINAL_REPORT.md) |
| 2 Inteligencia colaborativa | Cerrada; 8/8 escenarios [D, G] | [Informe](PHASE_2_FINAL_REPORT.md) |
| 3.1 Contratos | Aprobada: 47/47 [C, G]; veredicto «APROBADO PARA F3.2a» [G] | [Auditoría](GEMINI_PHASE_3_1_AUDIT.md) |
| 3.2a Benchmark sintético | Siguiente; sin autorizar | Plan §1 y §4 |
| 3.3 → 3.2b → 3.4 → 3.5 → 3.6 → 3.7 | Pendientes, en ese orden | [Checklist](PHASE_3_CHECKLIST.md) |
| 4 Automatización | En pausa; solo investigación documental | [Viabilidad](AUTOMATION_FEASIBILITY_REVIEW.md) |
| 5 Producción | Pendiente | [Arthur Morgan](videos/arthur-morgan/PROJECT.md) |

La numeración «Fase 2» del plan histórico audiovisual se integró en la Fase 3 (ADR-09).

## 7. Decisiones vigentes ([DECISIONS.md](DECISIONS.md))

| ADR | Decisión |
| --- | --- |
| 01 | MCP `stdio`, actor fijo por proceso, turnos manuales. HTTP loopback solo si `stdio` falla |
| 02 | SQLite NTFS con WAL corregido, reservas, idempotencia, FTS5, digest |
| 03 | Timeline JSON versionado, Capa → Escena → Máster |
| 04 | Render por motor y composición FFmpeg; PNG RGBA de referencia |
| 05 | Binarios en disco; trabajos deterministas fuera del MCP |
| 06 | Skills compartidas fijadas por versión y `AGENTS.md` en raíz |
| 07 | Sin despachador de agentes en el MVP |
| 08 | Conservar `collaboration_server.py` + `collaboration_mcp/` |
| 09 | Fase 2 = comportamiento sobre las 15 operaciones existentes |
| 10 | `videos/` por proyecto, una biblioteca `recursos/`, una carpeta por pieza |
| 11 | Cierre de Fase 2 y alcance de sus garantías |
| 12 | Motores independientes, trabajador separado; PoC de 15 s |
| 13 | F3.1 → 3.2a → 3.3 → 3.2b → 3.4 → 3.5 → 3.6 → 3.7 |
| 14 | Contratos v1 con JSON Schema y validación semántica bajo raíz autorizada |

Precedencia [D]: V2.1 prevalece sobre V2, plan original, decisiones, compatibilidad, pipeline y catálogo; V2.1 delega el orden y las condiciones de Fase 3 en su plan.

## 8. Agentes y responsabilidades

| Agente | Preferencia | Identidad |
| --- | --- | --- |
| Codex | Implementación, motores, pruebas, render | `actor=codex` |
| Gemini | Investigación, compatibilidad, verificación independiente | `actor=gemini` |
| Claude | Arquitectura, auditoría, seguridad, narrativa, calidad audiovisual | Futura `actor=claude` |

Roles (coordinador, ejecutor, revisor) intercambiables ([AGENTS.md](AGENTS.md)). El productor conserva la autoridad.

**Atribución histórica** [D]: en Fase 2, **Claude Sonnet 4.6 actuó como `actor=gemini`** en T2 y T4 dentro de Antigravity; Gemini Hydrogen cubrió T6, C2 y C4. El actor identifica la conexión, no el modelo.

**Claude Code en esta sesión** [V]: recibe `AGENTS.md`; no lista las skills de `.agents/skills/`; no tiene herramientas `collaboration`. Por ello no se ejecutaron `get_project_digest` ni `read_inbox` y no se escribió coordinación alguna.

## 9. Herramientas MCP (15) [V: coinciden código y referencia]

- Mensajes: `send_message`, `read_inbox`
- Tareas: `create_task`, `claim_task`, `renew_task`, `release_task`, `complete_task`, `get_task_status`, `list_tasks`
- Memoria: `save_memory`, `search_memory` (FTS5 + símbolos; ventana de 1000 candidatos para símbolos)
- Artefactos: `register_artifact`, `get_artifact`, `list_artifacts`
- Resumen: `get_project_digest`

Argumentos, límites y errores: [MCP_TOOLS_REFERENCE.md](MCP_TOOLS_REFERENCE.md). Operación y respaldo: [COLLABORATION_MCP.md](COLLABORATION_MCP.md).

## 10. Skills

**Del proyecto** [V]: `collaboration`, `debate`, `review`, `delegation`, `handoff`, `project-memory`, `conflict-resolution` (24–35 líneas cada una) y `phase0-test` (diagnóstico). Modos: [COLLABORATION_MODES.md](COLLABORATION_MODES.md). Límites: dos rondas de debate, dos ciclos de corrección.

**Audiovisuales** [V]. Búsqueda limitada al proyecto y a `~/.claude`, `~/.agents`, `~/.codex`, `~/.gemini`. Ninguna está en `.agents/skills/`.

| Skill | Estado | Dónde se encontró |
| --- | --- | --- |
| `hyperframes`, `hyperframes-cli` | Planificadas; copia en disco, no instaladas en el proyecto | Paquete de Fase 0 (0.9.104) y caché temporal de plugins de Codex |
| `hyperframes-registry` | Planificada | Solo caché temporal de Codex |
| `media-use` | Planificada | Solo paquete de Fase 0 |
| `reverse-any-video`, `style-sampling` | Planificadas, no localizadas | — |
| `remotion-captions` (y `-best-practices`, `-markup`, `-studio`, `-render`) | Planificadas; **disponibles en Claude Code** como plugin `remotion` | Plugin de Claude y caché temporal de Codex |
| `remotion-license` | Requerida por V2.1 y el plan; no localizada | — |
| `hybrid-composer`, `vertical-design-system`, `audio-subtitles-qa` | Planificadas, sin crear | — |

[P]: descubrimiento real desde los paneles, y versiones de las copias en caché.

## 11. Contratos audiovisuales (no modificar)

**Generales.** `timeline.json` v1, tokens, subtítulos y manifiesto con `schemaVersion: 1`. Inicios y duración derivados: `inicio(i+1) = inicio(i) + duración(i) − solape(i)`. 1080×1920, 30/1 CFR. Trabajo en RGB sRGB rango completo, primarias BT.709; base opaca; alfa declarado por capa. Salida BT.709 SDR limitado `yuv420p`, H.264/AAC-LC; audio 48 kHz estéreo (1600 muestras por frame).

**Benchmark sintético (F3.2a).** 240 frames, 8 s, referencia PNG RGBA8; candidatos PNG RGBA8, FFV1 (MKV, `bgra`), ProRes 4444 (`prores_ks`, MOV). El plan admite además un control RGBA sin compresión, y UtVideo o VP9 solo con pregunta específica. Un calentamiento y tres repeticiones. Formato definitivo **sin elegir**.

**Fixture** [benchmark-240.json](packages/contracts/fixtures/benchmark-240.json): corte en 90, capa `[114,180)`, subtítulos `[10,30)`, 384.000 muestras por canal.

**PoC** [poc-450.json](packages/contracts/fixtures/poc-450.json):

| Escena | Frames | Ventana | Montaje |
| --- | --- | --- | --- |
| `hook-remotion` | 165 | `[0,165)` | |
| `showcase-hyperframes` | 165 | `[150,315)` | `slideleft` 15, offset 5,0 s |
| `hybrid-finale` | 150 | `[300,450)` | `fade` 15, offset 10,0 s; capa Remotion `[315,435)` |

Subtítulos `[15,435)` en x `[90,990]`, y `[1200,1560]`. 720.000 muestras por canal. Marcas 251.200 y 491.200 muestras (frames 157 y 307), ±1.600. −16 ±1 LUFS, pico real ≤ −1 dBTP. Proxy 540×960.

**Tolerancias v1 congeladas** ([plan §4](PHASE_3_IMPLEMENTATION_PLAN.md), líneas 57–75). Sin pérdida: 0 LSB. Con pérdida: RGB interior ≤ 2, bordes ≤ 6; alfa 0/255 exacto, parcial ≤ 1, borde ≤ 2; compuesto ≤ 8, MAE ≤ 1, PSNR ≥ 38 dB, SSIM ≥ 0,99. Onset: 8 muestras ≥ −36 dBFS; cierre: 32 por debajo; pico ≥ −18 dBFS. Leer la fuente antes de medir.

## 12. Pruebas y evidencias

| Evidencia | Estado |
| --- | --- |
| Huellas de los 15 archivos del inventario F3.1 | **[V]** 15/15 coinciden con el [informe](PHASE_3_1_IMPLEMENTATION_REPORT.md) |
| Huella de ese informe citada por la auditoría | **[V]** coincide |
| Artefacto de persistencia de Fase 1 | **[V]** SHA-256 coincide |
| 47/47 pruebas antes del cambio de Node | [C] [resultados](PHASE_3_1_TEST_RESULTS.md), [G] [auditoría](PHASE_3_1_AUDIT_TEST_RESULTS.md); **[V]** solo el recuento de 47 funciones |
| **47/47 pruebas tras el cambio** (29-11): 10 de colaboración, 17 de auditoría Fase 1, 20 de contratos F3.1; 23,471 s, código 0, sin omisiones | [C] [regresión](POST_NODE_UPGRADE_REGRESSION_REPORT.md): aprobada para el alcance comprobado, con bases SQLite temporales |
| CLI de Remotion (`versions`, código 0) e HyperFrames (`--version`) bajo Node 24.22.3 | [C] regresión: operativos. `remotion --version` imprime la versión pero sale con código 1 |
| Chrome headless por `puppeteer-core` (`pipe: true`) y GSAP local (`gsap.set` en `about:blank`) | [C] regresión: comprobados |
| Hermes | [C] regresión: sin referencias funcionales en configuración ni código; ausente de PATH, procesos y ubicaciones inspeccionadas. Quedan menciones históricas en documentos |
| Renders aislados, alfa, Unicode, eco MCP | [D] Fase 0, **con el Node anterior** |
| **Renderizado audiovisual tras el cambio** (fixtures de ambos motores y salida con FFmpeg/ffprobe: captura, alfa, BT.709, cadencia, audio, rendimiento) | [P] **pendiente**; requiere turno autorizado |
| Fidelidad entre motores, color, audio presentado, composición híbrida | [P] sin medir |

Comando de la suite: `.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v` (ejecutado en la regresión [C]; no repetido por Claude). En Windows requiere salir del sandbox de terminal (junctions y pipes) con autorización [D].

**Limitaciones del sandbox.** En Fase 0, la captura de HyperFrames falló dentro del sandbox de consola (§13). En la regresión, el ejecutor aislado no arrancó (`setup refresh had errors`, incluso con `Get-Location`); las sondas se hicieron fuera con autorización. Causa sin determinar [C]. El panel de Gemini no se abrió; las pruebas `stdio` ejercitaron ambos actores en un servidor aislado [C].

**Versiones** [C, 29-11]: Python de consola 3.14.3; entorno virtual Python 3.13.14, `mcp` 1.30.0, SQLite 3.53.1, `jsonschema` 4.26.0; Remotion 4.0.547, React 19.2.3, HyperFrames 0.9.104, `puppeteer-core` 25.19.0, Chrome 158.0.8127.37, FFmpeg/ffprobe 9.0.2, GSAP 3.15.0.

**uv, discrepancia histórica** [C]: la consola actual y el diagnóstico de Gemini dan 0.11.28 (`~/.local/bin/uv.exe`); `.venv/pyvenv.cfg` y el cierre de Codex, 0.12.11. Compatible con distinta resolución del ejecutable en Fase 0. Antes de recrear `.venv`, registrar ruta y versión.

**Entorno actual** [C, 29-11]: Node **24.22.3** (antes 24.14.0), npm 11.11.0, Git 2.56.0.windows.4, Context Mode 2.2.4 [V]. Hay cinco instalaciones de Claude Code (2.1.332, 2.1.330, 2.1.319, 2.1.114 y 2.1.112).

## 13. Limitaciones y riesgos conocidos

**Reconocidos por el proyecto** [D]:

- Los actores comparten cuenta y permisos de Windows; las reservas coordinan MCP, no aíslan el disco.
- Los compromisos SHA-256 prueban integridad y precedencia registrada, no independencia cognitiva. La prueba de memoria vale para su fixture.
- Lecturas y reclamos fallidos no generan eventos.
- La captura de HyperFrames falló dentro del sandbox de consola; se aprobó fuera, manteniendo el sandbox de Chrome. Remotion añade `--no-sandbox` por defecto y el diagnóstico lo retira.
- SQLite 3.53.1 tiene correcciones posteriores que revisar antes de producción.
- Google prohíbe envolver `agy -p` en agentes de terceros con plan de consumo; no hay vía oficial para despertar un panel abierto. MCP no abre turnos.
- Licencia gratuita de Remotion basada en uso individual confirmado por el productor; revisar telemetría por ruta de render.
- F31-O1: el manifiesto v1 fija `png-rgba`/`rgba` [V]; FFV1 o ProRes exigirán ampliar o versionar.
- F31-O2: subtítulos secuenciales, una sola pista de voz.

**Observados aquí** (para auditar, sin veredicto):

- Integrar `actor=claude` toca más que la constante [V + H]: `CHECK (sender/recipient IN ('codex','gemini'))` en la tabla `messages` (migración 001, exige reconstruirla), `ACTORS`, el `Literal`, el destinatario implícito de `complete_task`, plantillas de configuración, tres skills que nombran a los agentes (`collaboration`, `delegation`, `handoff`), `AGENTS.md` y la referencia MCP.
- Sin control de versiones [V]: historial e inmutabilidad dependen de copias en `.local/` y huellas.
- `lease_token` se persiste en `tasks` y en `operation_receipts` [V]; el riesgo es local [H].
- Dos validadores de rutas distintos (`paths.py:23`, `validate.py:76`) [V]; posible divergencia de reglas [H].
- F3.2a requiere congelar máscaras, patrones y comandos antes de medir; no hay arnés [V]. Las fuentes de motor de los fixtures son marcadores de texto [C, V].

### Contradicciones y documentación desfasada

1. F3.1 figura «pendiente de revisión» en [checklist](PHASE_3_CHECKLIST.md), cabecera de [DECISIONS.md](DECISIONS.md), plan e informe de implementación; la [auditoría](GEMINI_PHASE_3_1_AUDIT.md) y el productor la dan por aprobada.
2. [SKILLS_CATALOG.md](SKILLS_CATALOG.md) anuncia pendiente la prueba en paneles (Fase 2 ya cerrada) y solo lista `hybrid-composer`; V2.1 y el plan prevén tres skills propias.
3. [COLLABORATION_MCP.md](COLLABORATION_MCP.md) sitúa la aceptación nativa como futura.
4. V2.1 pide guardar plantillas en Git; no hay repositorio.
5. `remotion-license` exigida y no localizada.
6. [VIDEO_POC_PLAN.md](VIDEO_POC_PLAN.md) conserva `offset=9.5`, `format=auto` y `projects/poc-15s/`; su línea 3 los declara históricos. Resuelto.
7. [COMPATIBILITY.md](COMPATIBILITY.md) y el informe de riesgos contienen estados o nombres previos (SQLite pendiente, bloques «3A/3B»).

## 14. Restricciones del productor

- Estructura sencilla, mínima duplicación, rutas relativas portables, recursos compartidos, infraestructura separada de producciones, carpetas solo cuando se necesiten, sin dependencias innecesarias.
- Usar las suscripciones existentes; reducir tokens y cuotas; sin ciclos innecesarios ni polling con modelos.
- Autorización previa para ampliar alcance, acciones destructivas, instalaciones, renders, benchmarks, Fase 4 o enviar el repositorio a servicios adicionales.
- Originales de `recursos/` en solo lectura durante el montaje; un propietario por iteración para `timeline.json`, `design/tokens.json` y `PROJECT.md`.

## 15. Próximos pasos (requieren autorización)

1. Auditoría independiente de arquitectura con Opus (siguiente sesión).
2. Decidir la integración de `actor=claude`.
3. Actualizar la documentación desfasada de §13.
4. Autorizar F3.2a.

## 16. Índice de referencias por área

| Área de auditoría | Leer | Después, si hace falta |
| --- | --- | --- |
| Arquitectura global | [V2.1](ARCHITECTURE_V2.1.md), [DECISIONS](DECISIONS.md) | `ARCHITECTURE_V2.md`, `RISKS_AND_IMPROVEMENTS.md` |
| Concurrencia y reservas | `service.py:87-415`, `database.py` | `tests/test_collaboration.py`, `tests/test_phase1_audit.py` |
| Seguridad y rutas | `paths.py`, `service.py:503-551`, `validate.py:76-108` | `GEMINI_PHASE_1_AUDIT.md`, `PHASE_1_CORRECTIONS_REPORT.md` |
| Esquema y migraciones | `collaboration_mcp/migrations/*.sql` | `PHASE_1_INTEGRATION_REPORT.md` |
| API MCP | [referencia](MCP_TOOLS_REFERENCE.md), `collaboration_server.py` | |
| Colaboración y skills | [AGENTS](AGENTS.md), `.agents/skills/*/SKILL.md` | [Fase 2](PHASE_2_FINAL_REPORT.md), `.local/phase2-acceptance/COMPLEMENTARIA-001/evidencias/matriz-final-v1.md` |
| Contratos | `packages/contracts/`, [auditoría F3.1](GEMINI_PHASE_3_1_AUDIT.md) | `tests/test_audiovisual_contracts.py` |
| Benchmark y composición | [plan](PHASE_3_IMPLEMENTATION_PLAN.md) §3–5 | `VIDEO_PIPELINE.md`, `PHASE_3_RISKS_AND_IMPROVEMENTS.md` |
| Windows y entorno | [Fase 0](PHASE_0_FINAL_REPORT.md) | `ENVIRONMENT_REPORT.md`, `scripts/phase0-*` |
| Automatización | [viabilidad](AUTOMATION_FEASIBILITY_REVIEW.md), plan §7, ADR-07 | |

## 17. Traspaso a Opus

**Imprescindibles** (en orden): este archivo, `ARCHITECTURE_V2.1.md`, `service.py`, `paths.py`, migraciones, `validate.py` y plan de Fase 3.

**Atención especial:** identidad de Claude y supuestos de dos actores; garantía real de las reservas frente a permisos compartidos; inmutabilidad sin Git; paso de contratos v1 a F3.2a (manifiesto, máscaras, fuentes sintéticas); ruta de color y alfa; diseño de trabajador y caché aún sin código; viabilidad legal y técnica de la Fase 4.

**Verificar de forma independiente:** las 47 pruebas pasaron el 29-11 según la regresión [C], repetirlas requiere autorización; que las pruebas cubren lo que afirman (aquí solo se leyeron nombres); concurrencia de `claim_task` y reconciliación, que puede retirar reservas ajenas si una ruta deja de ser válida; idempotencia que devuelve reservas ya vencidas (documentado); matemática de fixtures; versión efectiva de SQLite, FFmpeg y Node; registro global de `collaboration`.

**No reinvestigar salvo contradicción:** lista de las 15 herramientas, esquema general, orden de bloques, tolerancias, parámetros de la PoC y benchmark, huellas F3.1, estado de las skills de §10.

**No inspeccionado:** `ARCHITECTURE.md`, `ARCHITECTURE_V2.md`, `RISKS_AND_IMPROVEMENTS.md`, informes `GEMINI_*` salvo F3.1, checklists de fases 0–2, informes intermedios y de aceptación de fases 1 y 2, `PHASE_3_CORRECTIONS_REPORT.md`; `ENVIRONMENT_REPORT.md` y `VIDEO_*` solo por fragmentos; cuerpos de skills y pruebas; esquemas JSON salvo constantes del manifiesto; partes de `service.py` (1–86, 134–249, 416–502, 552–573) y de `validate.py` (salvo 76–108 y 304–374, y nombres de funciones); `collaboration_server.py` por búsqueda; contenido de `.local/` y bases SQLite (no abiertas); `scripts/`, sondas y configuraciones globales.

**Herramientas de contexto.** Ver §18. `context-model` no existe como skill localizada; el productor instaló `mksglu/context-mode`.

**Advisor.** El productor elige **Opus 5.5**. Lo activa en la sesión de auditoría con `/advisor claude-opus-5-5`; la [documentación](https://code.claude.com/docs/en/advisor) lo admite con modelo principal Sonnet 5.5 u Opus 5.5. Sin invocaciones registradas, aunque ha figurado asociado a la sesión (§18). Es experimental, cada consulta relee la conversación completa sin caché y **los subagentes heredan el advisor** configurado.

## 18. Gestión de contexto

Estado el 29-11 [V]: **aprobada con limitaciones**. Detalle, permisos, pruebas, instalaciones, rollback y recuperación: [CLAUDE_CONTEXT_OPTIMIZATION.md](CLAUDE_CONTEXT_OPTIMIZATION.md) (cierre en su §13).

- **Reglas:** [CLAUDE.md](CLAUDE.md) importa `AGENTS.md` y fija modelos, índice y secretos.
- **Node:** resuelto el conflicto con el Node 22 de Hermes. El productor desinstaló Hermes; el plugin usa Node 24.22.3, con diagnóstico 12/12 y 9 herramientas.
- **Índice:** 20 documentos autorizados. El hook además guarda prompts y salidas grandes, así que el total de fuentes crece solo. Caduca por falta de uso (30 días por fuente, 14 días el proyecto). Reindexación de este documento y recuentos: [optimización](CLAUDE_CONTEXT_OPTIMIZATION.md) §14.
- **Subagente:** `context-researcher` (`haiku` = `claude-haiku-5-5` en 2.1.332). Instrucciones revisadas sin probar. Sonnet verifica sus citas.
- **H1 y H7:** aprobadas en el panel, sobre una conversación reanudada. El 29-11 una conversación nueva (`0a0f8e0a…`) cargó `CLAUDE.md` e importó `AGENTS.md` [V].
- **Permisos:** la confirmación de `ctx_index` en el panel **no está probada** (modo `auto`).
- **Advisor:** la conversación nueva, sin reanudar ni `/advisor`, registra `claude-opus-5-5` asociado; cero invocaciones. Origen del valor no localizado ([optimización](CLAUDE_CONTEXT_OPTIMIZATION.md) §14).
- **Limitaciones:** reducción de tokens no demostrada; sin aislamiento de seguridad completo.
