# Auditoría técnica independiente — Fase 1 (MCP de colaboración)

**Auditor:** Gemini (auditor técnico independiente)  
**Fecha:** 28 de noviembre de 2026  
**Alcance:** Implementación de Fase 1 realizada por Codex (`collaboration_server.py`, paquete `collaboration_mcp/`, migraciones SQL, `COLLABORATION_MCP.md`, plantillas en `config/examples/` y suite `tests/test_collaboration.py`), contrastada frente a `ARCHITECTURE_V2.1.md`, `ARCHITECTURE_V2.md`, `IMPLEMENTATION_PLAN.md`, `DECISIONS.md`, `COMPATIBILITY.md` y `AGENTS.md`.

---

## Veredicto

**APROBADO CON CORRECCIONES.**

La base técnica implementada por Codex (transporte MCP `stdio` UTF-8/LF, aislamiento estricto de identidad `--actor`, SQLite 3.53.1 en modo WAL con `BEGIN IMMEDIATE`, `busy_timeout=5000`, `foreign_keys=ON`, `synchronous=FULL`, migraciones versionadas, acuses e idempotencia por `request_id`, FTS5 parametrizado y validación anti-TOCTOU/anti-traversal en artefactos) es sólida y no presenta bloqueantes **CRÍTICOS**. Sin embargo, existen **2 hallazgos de severidad ALTO** y **3 de severidad MEDIO** que requieren corrección o definición explícita antes de dar por cerrada la Fase 1 e iniciar la Fase 2.

---

## Inventario de archivos de referencia

| Archivo solicitado | Estado | Observación |
| :--- | :--- | :--- |
| [collaboration_server.py](file:///e:/proyectos/redes/collaboration_server.py) | Presente | Punto de entrada CLI y servidor FastMCP `stdio` (11 herramientas). |
| [COLLABORATION_MCP.md](file:///e:/proyectos/redes/COLLABORATION_MCP.md) | Presente | Guía operativa, comandos de inicialización/respaldo y flujo básico. |
| [tests/test_collaboration.py](file:///e:/proyectos/redes/tests/test_collaboration.py) | Presente | 10 pruebas automatizadas (8 de dominio + 2 de transporte `stdio`). |
| [ARCHITECTURE_V2.1.md](file:///e:/proyectos/redes/ARCHITECTURE_V2.1.md) | Presente | Referencia consolidada vigente. |
| [IMPLEMENTATION_PLAN.md](file:///e:/proyectos/redes/IMPLEMENTATION_PLAN.md) | Presente | Plan de fases 0–4. |
| [DECISIONS.md](file:///e:/proyectos/redes/DECISIONS.md) | Presente | ADRs 01–07. |
| [COMPATIBILITY.md](file:///e:/proyectos/redes/COMPATIBILITY.md) | Presente | Matriz de compatibilidad y licencias. |
| [AGENTS.md](file:///e:/proyectos/redes/AGENTS.md) | Presente | Normas compartidas del estudio. |
| `PHASE_1_IMPLEMENTATION_REPORT.md` | **No existe** | Registrado como hallazgo `AUD-03` (MEDIO). |
| `PHASE_1_CHECKLIST.md` | **No existe** | Registrado como hallazgo `AUD-03` (MEDIO). |
| `MCP_TOOLS_REFERENCE.md` | **No existe** | Registrado como hallazgo `AUD-03` (MEDIO). |

---

## Hallazgos clasificados

### Resumen por severidad

| ID | Severidad | Dominio | Resumen |
| :--- | :--- | :--- | :--- |
| **AUD-01** | **ALTO** | Tareas / `worktree_ref` | Un `worktree_ref` eliminado del disco en una tarea pendiente o reclamada envenena `claim_task()` global y bloquea la cola para tareas válidas. |
| **AUD-02** | **ALTO** | Contrato MCP / Artefactos y Tareas | Faltan herramientas MCP de consulta (`get_artifact`, `list_artifacts`, `list_tasks`) y renovación (`renew_task`) previstas en V2/V2.1 y necesarias para `AGENTS.md`. |
| **AUD-03** | **MEDIO** | Documentación | No existen `PHASE_1_IMPLEMENTATION_REPORT.md`, `PHASE_1_CHECKLIST.md` ni `MCP_TOOLS_REFERENCE.md`. |
| **AUD-04** | **MEDIO** | Tareas / Exclusión editorial | Omitir `worktree_ref` usando ruta prefijada (`arbol-b/timeline.json`) evade la exclusión mutua de `EDITORIAL_FILES`. |
| **AUD-05** | **MEDIO** | Memoria compartida / FTS5 | `search_memory` solo busca frases contiguas y omite símbolos/emojis (`€`, `🎬`) en tokenización `unicode61`, sin respaldo `LIKE`. |
| **AUD-06** | **BAJO** | Transporte MCP / Validación | FastMCP ignora silenciosamente parámetros adicionales (`sender`, `author`, `actor`) en lugar de rechazarlos por esquema (sin éxito de suplantación). |
| **AUD-07** | **BAJO** | Estructura / Cobertura | Diferencia de ruta respecto a `src/studio_mcp/` propuesto en V2 y brechas en `tests/test_collaboration.py` (cubiertas por la auditoría). |

---

### Detalle de hallazgos

#### `AUD-01` [ALTO] — Envenenamiento de `claim_task()` por `worktree_ref` eliminado o inválido
- **Archivos afectados:** [collaboration_mcp/service.py](file:///e:/proyectos/redes/collaboration_mcp/service.py#L210-L260) (`effective_scopes`, `claim_task`).
- **Descripción:** Al reclamar sin `task_id` (`claim_task()`), el servidor recorre `candidates` ordenados por prioridad descendente y llama a `self.effective_scopes(db, row)` (línea 251), y si la tarea candidata tiene ámbitos, también llama a `self.effective_scopes(db, other)` para **todas** las tareas con `status='claimed'` (líneas 253-255). Dentro de `effective_scopes`, si `worktree_ref` ya no existe en disco, `project_path(self.root, row["worktree_ref"], must_exist=True)` lanza `ValueError("Project path could not be resolved")`. Esto aborta la llamada completa de `claim_task()` e impide reclamar cualquier otra tarea válida de la cola.
- **Evidencia reproducible:** Verificado en `AuditDomainTests.test_deleted_worktree_poisons_global_claim_queue` ([tests/test_phase1_audit.py](file:///e:/proyectos/redes/tests/test_phase1_audit.py)). Tras crear una tarea con `priority=100, worktree_ref="wt-gone"` y borrar el directorio `wt-gone`, la llamada `gemini.claim_task()` lanza `ValueError` y no alcanza la tarea válida `"Live task"` (`priority=1`).
- **Recomendación:**
  1. En `claim_task()`, aislar errores de resolución de `worktree_ref`/`scope_paths` en candidatos para saltar la tarea rota (o exponer una herramienta de cancelación/invalidación de tareas obsoletas) sin abortar otras candidatas válidas.
  2. Cuando el error ocurra sobre una tarea `claimed` ya existente, evitar que bloquee tareas con ámbitos en otros árboles o permitir limpieza tras vencimiento.

#### `AUD-02` [ALTO] — Herramientas MCP faltantes respecto a `ARCHITECTURE_V2.md`, `ARCHITECTURE_V2.1.md` y `AGENTS.md`
- **Archivos afectados:** [collaboration_server.py](file:///e:/proyectos/redes/collaboration_server.py#L33-L103), [collaboration_mcp/service.py](file:///e:/proyectos/redes/collaboration_mcp/service.py).
- **Descripción:** `collaboration_server.py` expone 11 herramientas (`send_message`, `read_inbox`, `create_task`, `claim_task`, `complete_task`, `release_task`, `get_task_status`, `save_memory`, `search_memory`, `register_artifact`, `get_project_digest`). Sin embargo:
  - `AGENTS.md` establece: *"Guarda los medios en disco. Registra la ruta y huella desde la reserva vigente, conserva la versión entregada y comparte su ID en el resumen de cierre"* y *"Lee la evidencia de la revisión exacta antes de comentar una entrega"*. No existen `get_artifact` ni `list_artifacts` (incluidas en `ARCHITECTURE_V2.md`, mantenido como base por `ARCHITECTURE_V2.1.md`), por lo que el agente revisor no puede consultar por MCP la ruta, versión, tamaño, `task_revision`, `sha256` ni metadatos de un `artifact_id` recibido en un mensaje.
  - Tampoco existe `list_tasks`: `get_project_digest` solo devuelve hasta 12 tareas `pending` sin bloqueo dentro de 4 KiB, impidiendo listar tareas `claimed`, bloqueadas o `completed` sin conocer previamente su ID.
  - Tampoco existe `renew_task`, por lo que un agente en una operación prolongada no puede renovar su reserva sin liberarla (`release_task`) y arriesgar pérdida de exclusividad.
- **Evidencia:** Inspección directa de `create_server()` en [collaboration_server.py](file:///e:/proyectos/redes/collaboration_server.py#L33-L103) y validación `set(listed)` en [tests/test_collaboration.py](file:///e:/proyectos/redes/tests/test_collaboration.py#L284-L286).
- **Recomendación:** Implementar al menos `get_artifact`, `list_artifacts`, `list_tasks` y `renew_task` antes de iniciar la Fase 2 (o documentar formalmente su alcance y sustitución si el productor decide diferirlo).

#### `AUD-03` [MEDIO] — Documentación de cierre y referencia de Fase 1 inexistente
- **Archivos afectados:** Raíz del repositorio.
- **Descripción:** Tres documentos especificados en la lista de referencia de auditoría no existen en el repositorio: `PHASE_1_IMPLEMENTATION_REPORT.md`, `PHASE_1_CHECKLIST.md` y `MCP_TOOLS_REFERENCE.md`.
- **Evidencia:** Listado completo de archivos en raíz y subdirectorios `collaboration_mcp/`, `tests/` y `config/`.
- **Recomendación:** Crear los tres documentos reflejando exactamente el esquema SQLite, las herramientas reales, sus parámetros, errores y criterios verificados en la estación Windows.

#### `AUD-04` [MEDIO] — Evasión de exclusión mutua en `EDITORIAL_FILES` al omitir `worktree_ref`
- **Archivos afectados:** [collaboration_mcp/service.py](file:///e:/proyectos/redes/collaboration_mcp/service.py#L15) y [L218-L224](file:///e:/proyectos/redes/collaboration_mcp/service.py#L218-L224).
- **Descripción:** `effective_scopes` evalúa la coincidencia contra `EDITORIAL_FILES = ("timeline.json", "design/tokens.json")` comparando `relative = canonical.relative_to(tree).as_posix()`. Si un agente usa `worktree_ref="arbol-a", scope_paths=["timeline.json"]` y el otro omite `worktree_ref` usando `scope_paths=["arbol-b/timeline.json"]`, `overlaps("arbol-b/timeline.json", "timeline.json")` retorna `False` y ambas tareas se reclaman simultáneamente.
- **Evidencia reproducible:** Verificado en `AuditDomainTests.test_editorial_exclusion_bypass_when_worktree_ref_omitted` ([tests/test_phase1_audit.py](file:///e:/proyectos/redes/tests/test_phase1_audit.py)).
- **Recomendación:** Normalizar o detectar `timeline.json` y `design/tokens.json` también cuando se referencian bajo un prefijo de subcarpeta/worktree sin `worktree_ref`, o documentar/validar explícitamente el uso de `worktree_ref` para worktrees.

#### `AUD-05` [MEDIO] — Limitaciones de búsqueda Unicode/símbolos y frase contigua en `search_memory`
- **Archivos afectados:** [collaboration_mcp/service.py](file:///e:/proyectos/redes/collaboration_mcp/service.py#L331-L343), [collaboration_mcp/migrations/002_memory_search.sql](file:///e:/proyectos/redes/collaboration_mcp/migrations/002_memory_search.sql#L6-L10).
- **Descripción:** `search_memory` construye `phrase = '"' + required(query, "query").replace('"', '""') + '"'`. Esto neutraliza eficazmente la inyección SQL y de sintaxis FTS5, pero:
  1. Con el tokenizador `unicode61`, símbolos como `€` o emojis como `🎬` se tratan como separadores: `search_memory("🎬")` y `search_memory("€")` devuelven `[]` aunque el contenido contenga esos caracteres.
  2. La búsqueda queda restringida a frases literales exactas contiguas; términos no adyacentes (p. ej. una palabra de `content` y otra de `source`) no coinciden.
  3. No existe el respaldo `LIKE` parametrizado mencionado en `ARCHITECTURE_V2.md`.
- **Evidencia reproducible:** Verificado en `AuditDomainTests.test_memory_fts5_injection_and_unicode_edge_cases` ([tests/test_phase1_audit.py](file:///e:/proyectos/redes/tests/test_phase1_audit.py)).
- **Recomendación:** Añadir un respaldo `LIKE` parametrizado cuando el query no produzca tokens FTS5 (solo símbolos/emojis) o documentar explícitamente la restricción a palabras/frases alfanuméricas contiguas.

#### `AUD-06` [BAJO] — Parámetros extra no rechazados explícitamente por esquema FastMCP
- **Archivos afectados:** [collaboration_server.py](file:///e:/proyectos/redes/collaboration_server.py#L36-L101).
- **Descripción:** Al invocar herramientas por JSON-RPC `tools/call` con argumentos adicionales no declarados (`sender="gemini"`, `actor="gemini"`, `author="gemini"`), FastMCP ignora las claves extra en lugar de rechazar la petición. **No es posible suplantar la identidad**: la capa `Coordination` fija `sender`/`author` desde `self.actor` (`--actor`), por lo que el registro persistido conserva `"codex"`.
- **Evidencia reproducible:** Verificado en `AuditStdioTests.test_spoofing_parameters_and_invalid_mcp_calls` ([tests/test_phase1_audit.py](file:///e:/proyectos/redes/tests/test_phase1_audit.py)).
- **Recomendación:** Si se desea rechazo estricto de protocolo ante parámetros desconocidos, validar `additionalProperties: false` o usar modelos Pydantic con `extra="forbid"`.

#### `AUD-07` [BAJO] — Desviación menor de directorio fuente y brechas de cobertura en suite original
- **Archivos afectados:** [collaboration_server.py](file:///e:/proyectos/redes/collaboration_server.py), [collaboration_mcp/](file:///e:/proyectos/redes/collaboration_mcp/service.py), [tests/test_collaboration.py](file:///e:/proyectos/redes/tests/test_collaboration.py).
- **Descripción:** `ARCHITECTURE_V2.md` proponía `src/studio_mcp/`, mientras la implementación reside en `collaboration_server.py` + `collaboration_mcp/` (consistente con `COLLABORATION_MCP.md`). Asimismo, `tests/test_collaboration.py` no cubría contención SQLite bajo procesos paralelos, terminación abrupta (`process.kill()`), intentos de suplantación vía JSON-RPC, archivos de 0 bytes ni payloads hostiles de FTS5; estas pruebas fueron añadidas independientemente en [tests/test_phase1_audit.py](file:///e:/proyectos/redes/tests/test_phase1_audit.py).

---

## Evaluación por dominio auditado

### 1. Arquitectura y SQLite
- **Runtime `.venv`:** Verificado CPython `3.13.14` (`MSC v.1944 64 bit`) y SQLite `3.53.1` (`sqlite_source_id`: `2026-05-05 10:34:17 c88b22011a54b4f6fbd149e9f8e4de77658ce58143a1af0e3785e4e6475127e9`), por encima del umbral WAL-reset (`>= 3.51.3`).
- **Transporte `stdio`:** `CollaborationMCP.run_stdio_async` reconfigura `sys.stdin`/`sys.stdout` con `encoding="utf-8", errors="strict", newline="\n"`, sin BOM, y envía `logging` a `stderr`. Comprobado a nivel de bytes sobre el pipe JSON-RPC.
- **SQLite y migraciones:** `Database.connect()` configura `isolation_level=None`, `PRAGMA busy_timeout=5000`, `PRAGMA foreign_keys=ON` y `PRAGMA synchronous=FULL`. `Database.initialize()` activa `WAL` y aplica migraciones numeradas `001` y `002` con `PRAGMA user_version=2`. `write_transaction` utiliza `BEGIN IMMEDIATE` con reintento acotado ante `SQLITE_BUSY`.
- **Respaldo y restauración:** `backup_to` usa apertura exclusiva (`"xb"`), `sqlite3.Connection.backup()`, `PRAGMA integrity_check`, `PRAGMA foreign_key_check` y validación de `user_version`; limpia el archivo destino ante fallo.

### 2. Mensajería
- **Cumplimiento:** Envío bidireccional `codex` <-> `gemini`, acuses idempotentes por destinatario (`WHERE id=? AND recipient=? AND read_at IS NULL`), cursores paginados (`sequence`), `uuid4().hex`, aislamiento de bandeja por `self.actor`, soporte de múltiples `conversation_id`, deduplicación por `(actor, operation, request_id)` con detección de colisión de argumentos, y persistencia tras reinicio y tras caída abrupta.

### 3. Tareas
- **Cumplimiento parcial (ver `AUD-01`, `AUD-02`, `AUD-04`):** Prioridad descendente + antigüedad, dependencias acíclicas (solo se referencian tareas ya existentes + `CHECK (task_id <> dependency_id)`), reservas atómicas con `lease_token` privado (excluido de `task_view` / `get_task_status`), expiración en frontera `expires_at <= now`, recuperación automática de reservas vencidas al reclamar, liberación (`release_task`), validación de `claimed_by == self.actor`, `lease_token` y `expected_revision`, y cierre atómico junto con publicación de mensaje al autor (o al socio si el autor reclamó su propia tarea).

### 4. Memoria compartida
- **Cumplimiento parcial (ver `AUD-05`):** FTS5 con `unicode61 remove_diacritics 2`, reconstrucción en migración `002`, trigger `memory_index_insert`, atribución fija de `author` y `source`, insensibilidad a tildes (`guion` -> `Guión`) e inmunidad verificada contra inyección SQL y operadores FTS5 (`OR`, `NEAR`, `col:term`, `*`, comillas).

### 5. Artefactos y seguridad de rutas
- **Cumplimiento destacado:** `register_artifact` y `collaboration_mcp/paths.py` validan rutas relativas, bloquean `..`, unidades/UNC, nombres reservados Windows y streams alternativos (`:stream`), resuelven enlaces simbólicos y *junctions* con `Path.resolve()`, abren el archivo una sola vez con `os.open`, verifican la ruta final del handle abierto en kernel mediante `GetFinalPathNameByHandleW`, comparan `os.fstat` antes/después del SHA-256 y revalidan `os.samestat` y `(size, mtime_ns)` dentro de `BEGIN IMMEDIATE` antes de insertar metadatos en `artifacts`. No existe almacenamiento binario (`BLOB`) en SQLite.

---

## Recomendación de pasos siguientes

1. Corregir `AUD-01` para que un `worktree_ref` eliminado no bloquee la cola global de `claim_task()`.
2. Añadir `get_artifact`, `list_artifacts`, `list_tasks` y `renew_task` (`AUD-02`), o documentar formalmente su alcance.
3. Redactar los documentos faltantes (`PHASE_1_IMPLEMENTATION_REPORT.md`, `PHASE_1_CHECKLIST.md`, `MCP_TOOLS_REFERENCE.md`) (`AUD-03`).
4. Ajustar la detección de `EDITORIAL_FILES` sin `worktree_ref` (`AUD-04`) y evaluar respaldo `LIKE` en `search_memory` (`AUD-05`).
5. Mantener [tests/test_phase1_audit.py](file:///e:/proyectos/redes/tests/test_phase1_audit.py) en la suite de regresión antes de iniciar la Fase 2.
