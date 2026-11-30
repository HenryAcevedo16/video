# Estudio audiovisual multiagente

**Estado** · Diseño propuesto para revisión · 28 de noviembre de 2026

Esta versión amplía [ARCHITECTURE.md](ARCHITECTURE.md) e incorpora la [revisión de Gemini](GEMINI_REVIEW.md). Codex y Gemini trabajan desde sus paneles de Antigravity IDE. Comparten mensajes, tareas, memoria, archivos y skills. Un proceso local de producción convierte un guion técnico en una línea de tiempo JSON y genera un video que puede contener escenas completas y capas de ambos motores. La producción híbrida dentro del presupuesto actual depende de verificar la elegibilidad de Remotion antes de integrarlo. [Compatibilidad y licencias](COMPATIBILITY.md)

## Componentes y responsabilidades

```text
Codex y Gemini en Antigravity IDE
  │ MCP stdio, un proceso Python por cliente
  ▼
Coordinación Python ── SQLite local ── registro de medios y trabajos
                                           │
             Archivos de proyecto ─────────┤
             Timeline JSON, diseño, medios │
                                           ▼
                Trabajador local Python, sin modelo ni permiso de despachar agentes
                           │ trabajos tipados e instantáneas inmutables
                           ▼
             Node.js/TypeScript ─┬─ adaptador Remotion (React/TSX)
                                └─ adaptador HyperFrames (HTML/CSS/JS)
                                           │ escenas, capas y muestras de revisión
                                           ▼
                          FFmpeg/ffprobe → montaje, QA y exportación
```

- **IDE y suscripciones.** Inicio de sesión oficial con la cuenta de Google en Antigravity y ChatGPT en la extensión. Los turnos se inician manualmente. MCP publica, consulta y confirma el trabajo en ambos sentidos. Las notificaciones y el *sampling* quedan fuera del despacho. Autenticación y facturación las gestiona cada cliente. [MCP de Google](https://antigravity.google/docs/mcp?tab=ide) · [MCP de Codex](https://learn.chatgpt.com/docs/extend/mcp?surface=cli) · [Autenticación de Codex](https://learn.chatgpt.com/docs/auth)
- **MCP y coordinación.** Un servidor lógico FastMCP con dos procesos `stdio`. `--actor codex|gemini` fija el actor fuera del payload de las herramientas. El SDK debe emitir JSON-RPC UTF-8 con un LF por mensaje, sin BOM ni mensajes de diagnóstico en `stdout`. Inspeccionar primero cómo abre los streams la versión fijada del SDK y configurar su transporte si hace falta. Probar permisos efectivos sobre `.venv`, `.local/` y los medios desde ambos paneles. [SDK MCP](https://github.com/modelcontextprotocol/python-sdk) · [Transporte MCP](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)
- **Configuración.** Codex usa `.codex/config.toml` solo en un proyecto de confianza, o `~/.codex/config.toml`. En Gemini, contrastar `.agents/mcp_config.json` con el archivo que abre *View raw config* y con `~/.gemini/config/mcp_config.json`. El plugin local de proyecto queda como alternativa oficial pendiente de prueba. Versionar plantillas portables y resolver la ruta absoluta de `python.exe` y del almacén en cada máquina. [Descubrimiento de Antigravity](https://antigravity.google/docs/customization-discovery/) · [Plugins de Antigravity](https://antigravity.google/docs/plugins)
- **Trabajador de medios.** El operador inicia un proceso separado que reclama trabajos tipados `preview`, `render`, `compose`, `export` y `qa`, renueva su reserva y registra progreso. Ejecuta adaptadores versionados con argumentos estructurados en un directorio de trabajo aislado. Las herramientas MCP solo crean y consultan solicitudes. El trabajador admite entradas registradas bajo raíces del proyecto y ejecutables preconfigurados. No hay shell, SQL libre, rutas de credenciales ni llamadas a un modelo en esta interfaz. Limitar capacidad y tamaño de salida, conservar avisos y detener los subprocesos del trabajo al cancelar.
- **Contrato entre módulos.** JSON Schema compartido valida timeline, tokens, especificación de trabajos y manifiestos. TypeScript traduce un snapshot fijo a composición Remotion o proyecto HyperFrames. Ambos materializan el mismo diseño desde `design/tokens.json` y las mismas fuentes locales comprobadas. El montaje final y el reloj de audio pertenecen a FFmpeg. [Contrato audiovisual](VIDEO_PIPELINE.md)

## Datos, transacciones y archivos

| Entidad | Operaciones MCP y reglas |
| --- | --- |
| Hilos, mensajes y acuses | `send_message`, `list_messages`, `ack_messages`, `get_thread_state`. Dos direcciones, acuse por destinatario, cursor, autor fijo, referencias a tarea y artefactos. |
| Tareas, dependencias y eventos | `create_task`, `list_tasks`, `claim_task`, `renew_task`, `release_task`, `update_task`. Dependencias acíclicas, reservas con vencimiento, revisión esperada y transiciones auditadas. `scope_paths` y `worktree_ref` se verifican al reclamar y al cambiar el alcance. Solapamientos de escritura en el mismo árbol se rechazan. |
| Memoria y revisiones | `put_memory`, `get_memory`, `search_memory`, `get_project_digest`. FTS5 para texto y etiquetas, con `LIKE` parametrizado como respaldo y aviso de capacidad reducida. Resúmenes paginados y acotados por proyecto. |
| Artefactos y linaje | `register_artifact`, `list_artifacts`, `get_artifact`. Metadatos con proyecto, autor, tarea, tipo, ruta relativa, SHA-256, bytes, MIME, versión, estado (`draft`, `review`, `approved`, `superseded`), referencia a entradas y ficha `ffprobe`. Secuencias como manifiesto ordenado de fotogramas. |
| Trabajos de render y QA | `enqueue_media_job`, `get_media_job`, `list_media_jobs`, `cancel_media_job`. El proceso separado mantiene su propia reserva y máquina de estados, independiente de las tareas de agente. |

SQLite vive en NTFS local. Usar WAL desde el inicio de las pruebas concurrentes con SQLite corregido para el fallo documentado de WAL-reset (`3.51.3` o posterior, o *backport* oficial aplicable). Verificar `sqlite3.sqlite_version` y FTS5 en la distribución elegida. Configurar `busy_timeout=5000` y `foreign_keys=ON` por conexión, `synchronous=NORMAL` para la base operativa y `BEGIN IMMEDIATE` para escrituras cortas. `NORMAL` puede perder transacciones recientes tras una pérdida de energía. Evaluar `FULL` si la durabilidad de ese historial es un requisito. Las migraciones se ejecutan antes de arrancar los clientes y el respaldo usa la API en línea de SQLite. [SQLite WAL](https://sqlite.org/wal.html) · [API de respaldo](https://sqlite.org/backup.html)

Los binarios viven en disco. Las referencias son relativas a una raíz identificada y se validan tras resolver enlaces y *junctions*. Los agentes intercambian IDs, rutas, extractos y proxies pequeños. La publicación valida y materializa un archivo inmutable bajo su hash antes de confirmar el registro en SQLite. Si el proceso se interrumpe entre disco y BD, la reconciliación detecta archivos huérfanos. El cierre de una tarea y su mensaje de entrega se confirman juntos. Reintentos de mutaciones idempotentes recuperan el resultado original. Un trabajador con reserva vencida puede dejar staging, pero solo el titular de la reserva vigente puede publicar un resultado.

## Flujo de agentes y presupuesto

- **Colaboración.** Los agentes acuerdan un brief, reclaman escenas o capas en rutas disjuntas y entregan versiones a montaje. **Debate.** Cada agente publica su propuesta con evidencia y un máximo inicial de dos rondas. **Revisión.** El segundo agente inspecciona una revisión concreta y registra hallazgos por escena, frame y artefacto. El operador resuelve discrepancias que afecten la entrega.
- Mantener `AGENTS.md` en la raíz para normas del repositorio y usar `.agents/skills/` para procedimientos. Adjuntar manifiestos, hojas de contacto y fragmentos de transcripción con timecodes. El digest inicial tiene un límite propuesto de 4 KiB por consulta. Ampliar con paginación y pedir evidencia puntual. Los archivos que un cliente lea podrán entrar en el contexto de su proveedor. [Catálogo de skills](SKILLS_CATALOG.md)
- Sin sondeo con LLM ni compra automática de créditos. Consultar la cuota en las superficies oficiales de cada producto. Las ventanas dependen del plan efectivo. Un futuro observador consulta una transacción o señal local sin LLM, y solo evalúa un turno Codex cuando hay trabajo elegible, con techo por hora, pausa por cuota y una sesión dedicada. El trabajador audiovisual sí puede consumir su cola sin agente y continuar al cerrar el IDE. [Cuotas de Codex](https://learn.chatgpt.com/docs/pricing) · [Planes de Antigravity](https://antigravity.google/docs/plans)

## Estructura propuesta

```text
AGENTS.md                         # Normas compartidas en la implementación
.agents/skills/                   # Skills propias y oficiales fijadas
config/examples/                  # Plantillas de MCP para ambos clientes
src/studio_mcp/                   # FastMCP, dominio, worker y migraciones SQLite
packages/contracts/              # Esquemas JSON y tipos
packages/render/                 # CLI TypeScript, adaptadores y montaje FFmpeg
projects/demo/
  timeline.json
  design/tokens.json
  scenes/remotion/               # Composiciones React/TSX
  scenes/hyperframes/             # Composiciones HTML/CSS/JS
tests/fixtures/                   # Muestras pequeñas con derechos claros
.local/                          # SQLite, medios, staging, caché, proxies, exportaciones
```

Versionar contratos, timeline, tokens y fuentes de composición. Excluir medios pesados, configuraciones locales, caché y credenciales. La variante MCP Streamable HTTP se documenta como opción futura en [DECISIONS.md](DECISIONS.md). Las pruebas y entregas se ordenan en [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md).
