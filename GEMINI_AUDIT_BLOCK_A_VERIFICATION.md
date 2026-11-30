# Verificación independiente · Auditoría Global Bloque A

- **Verificador:** `actor=gemini` (**Gemini Hydrogen**)
- **Documento auditado:** [CLAUDE_AUDIT_BLOCK_A.md](CLAUDE_AUDIT_BLOCK_A.md) (23 hallazgos: `A-001` a `A-023`)
- **Veredicto:** **`REQUIERE CORRECCIONES`** *(antes de integrar al tercer agente `claude`; la operación manual actual con dos agentes puede continuar)*

---

## 1. Resumen ejecutivo

La auditoría de Claude sobre el Bloque A es técnicamente rigurosa en el diagnóstico del núcleo MCP (`collaboration_server.py`, `collaboration_mcp/`, migraciones y `.gitignore`). Tras contrastar directamente los **23 hallazgos** contra el código fuente, las pruebas y sondas aisladas propias, se **confirman 21 hallazgos**, se **confirman parcialmente 2** (`A-013` y `A-020`) y no se refuta ninguno por completo, aunque existen discrepancias relevantes en **severidad/prioridad** y en el **alcance de algunas soluciones propuestas**.

La arquitectura actual (**un proceso `stdio` por actor sobre SQLite local en WAL**) es adecuada para tres agentes locales y **debe conservarse**. Sin embargo, la integración de un tercer agente (`claude`) **requiere correcciones previas imprescindibles** en cuatro puntos: (1) reconstrucción segura de `messages` y tabla/fuente única de actores (`A-001`, `A-003`), (2) respaldo previo sin migrar en `--backup` (`A-002`), (3) verificación de raíz/identidad persistente del proyecto en `--actor` (`A-010`) y (4) control de versiones local (`A-004`) junto con pruebas reales de 3 actores (`A-013`).

---

## 2. Alcance y metodología

- **Inspección estática directa:** lectura íntegra de `collaboration_server.py`, `collaboration_mcp/database.py`, `collaboration_mcp/paths.py`, `collaboration_mcp/service.py`, migraciones `001`–`003`, `.gitignore` y secciones relevantes de `tests/test_phase1_audit.py`.
- **Contraste documental:** `AGENTS.md`, `ARCHITECTURE_V2.1.md`, `DECISIONS.md`, `PHASE_1_FINAL_REPORT.md`, `PHASE_2_FINAL_REPORT.md` y `CLAUDE_AUDIT_BLOCK_A.md`.
- **Sondas aisladas de solo lectura / temporales:** ejecución puntual de sondas en memoria/directorio temporal (`A-001`, `A-009`, `A-016`) con `.\.venv\Scripts\python.exe -B`, sin ejecutar la suite completa ni abrir la base de producción `.local/collaboration.sqlite3`.

---

## 3. Fuentes consultadas

- Código: [collaboration_server.py](collaboration_server.py), [database.py](collaboration_mcp/database.py), [paths.py](collaboration_mcp/paths.py), [service.py](collaboration_mcp/service.py), [001_coordination.sql](collaboration_mcp/migrations/001_coordination.sql), [002_memory_search.sql](collaboration_mcp/migrations/002_memory_search.sql), [003_audit_corrections.sql](collaboration_mcp/migrations/003_audit_corrections.sql).
- Pruebas y configuración: [test_phase1_audit.py](tests/test_phase1_audit.py), [.gitignore](.gitignore).
- Documentación: [CLAUDE_AUDIT_BLOCK_A.md](CLAUDE_AUDIT_BLOCK_A.md), [AGENTS.md](AGENTS.md), [ARCHITECTURE_V2.1.md](ARCHITECTURE_V2.1.md), [DECISIONS.md](DECISIONS.md), [PHASE_2_FINAL_REPORT.md](PHASE_2_FINAL_REPORT.md).

---

## 4. Verificación individual de los 23 hallazgos

| ID | Estado | Evidencia directa (archivo y líneas) | Sev. orig. → rec. | Prio. orig. → rec. | Validez de la solución / alternativa más sencilla | Certeza | Limitaciones |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **A-001** | **CONFIRMADO** | `001_coordination.sql:4-5,27`; `database.py:50,78-85`. Sonda propia: `DROP TABLE messages` con `FK=ON` falla (`IntegrityError`); con `FK=OFF` antes de `BEGIN` funciona, pero elimina `inbox_sequence` e `inbox_unread`. | Alto → **Alto** | P0 → **P0** | Válida: desactivar `FK` antes de `BEGIN`, `try/finally` para reactivar, `PRAGMA foreign_key_check` antes de `COMMIT`, recrear índices. *(Defecto real ante 3.er actor).* | Alta | Sonda en directorio temporal, no sobre BD de producción. |
| **A-002** | **CONFIRMADO** | `collaboration_server.py:161-163` llama a `database.initialize()` antes de `if args.backup:`. | Alto → **Alto** | P0 → **P0** | Válida: atender `--backup` antes de `initialize()` y respaldar automáticamente antes de aplicar migraciones pendientes. *(Defecto real).* | Alta | Inspección estática directa. |
| **A-003** | **CONFIRMADO** | `service.py:16,382-384`; `collaboration_server.py:19,95,124`; `001:4-5`. `complete_task` envía a `next(actor for actor in ACTORS if actor != self.actor)`. | Alto → **Alto** | P0 → **P0** | Válida: fuente única de actores (`ACTORS`) + destinatario explícito o notificación múltiple en `complete_task` + actualizar skills. *(Defecto real).* | Alta | Inspección estática. |
| **A-004** | **CONFIRMADO** | `.gitignore:1` contiene solo `.local/`. No existe `.git/` en la raíz. | Alto → **Alto** | P0 → **P0** | Válida: repositorio Git únicamente local con `.gitignore` ampliado y `.gitattributes` (`* -text`). *(Limitación de proyecto).* | Alta | No se inicializó Git. |
| **A-005** | **CONFIRMADO** | `collaboration_server.py:140`; `003:9-20`. `--actor` es declarativo; `task_events` no registra modelo/sesión. | Medio → **Medio** | P1 → **P1** | Válida: mantener `stdio` sin auth criptográfica y añadir metadato opcional de procedencia declarada (`model`/`session`). *(Limitación conocida).* | Alta | Sin acceso a configs privadas. |
| **A-006** | **CONFIRMADO** | `service.py:158-163` filtra `read_inbox` por `WHERE recipient=?`; no existe lectura de enviados ni de hilo compartido. | Medio → **Medio** | P1 → **P1** *(P0 opcional si se exige lectura transversal de hilos desde el día 1)* | Válida: añadir `read_thread` o parámetro de lectura por `conversation_id`/participación sin permitir acuses ajenos ni difusión indiscriminada. *(Limitación funcional).* | Alta | Ver §9 sobre prioridad P0 vs P1. |
| **A-007** | **CONFIRMADO** | `001:17` (`status IN ('pending','claimed','completed')`), sin `cancelled`, `assignee` ni liberación administrativa. | Medio → **Medio** | P1 → **P1** | Válida: `assignee` opcional, estado `cancelled` y liberación administrativa por CLI antes de automatizar. *(Funcionalidad futura).* | Alta | Inspección estática. |
| **A-008** | **CONFIRMADO** | `service.py:555-560` (`get_artifact` solo lee SQLite), `service.py:375-389` (`complete_task` no verifica artefactos ni exige entradas). | Medio → **Medio** | P1 → **P1** | Parcialmente válida: añadir verificación opcional en `get_artifact` y `inputs` en `metadata`; **no** exigir artefacto obligatorio en `complete_task` porque tareas de auditoría/revisión pueden cerrarse sin archivo nuevo. | Alta | Ver V7. |
| **A-009** | **CONFIRMADO** | `paths.py:10-20`; `service.py:283-285,342-345`. Sonda: `videos/p1/reels/r1/timeline.json` colisiona globalmente; `packages/contracts` da `set()` (no ve `fixtures/design/tokens.json` anidado al crear). | Medio → **Medio** | P1 → **P1** | Válida: cualificar recursos editoriales por ruta de pieza (`videos/<proy>/<pieza>/timeline.json`) o ámbito relativo al árbol. *(Defecto de granularidad).* | Alta | Reproducido por sonda. |
| **A-010** | **CONFIRMADO** | `collaboration_server.py:149-161`; `database.py:45-46,67`; `service.py:586`. Arrancar con `--actor` sobre otra raíz crea BD vacía y el digest no identifica proyecto ni esquema. | Medio → **Medio** | P1 → **P0** *(apoyado)* | Válida: exigir BD existente en `--actor` (solo `--init` crea BD) + `project_uid` persistente y `schema_version` en `get_project_digest`. *(Defecto de seguridad operativa).* | Alta | Inspección estática. |
| **A-011** | **CONFIRMADO** | `service.py:449-460`. `memory` es solo inserción; `source` no se valida ni hay revocación estructurada. | Medio → **Medio** | P1 → **P1** | Válida: campo `supersedes` / `retracted` filtrado por defecto antes de automatizar. *(Funcionalidad futura).* | Alta | Inspección estática. |
| **A-012** | **CONFIRMADO** | `service.py:134-139,169-175,375-376,449-451`. Solo valida no-vacío (`required`), sin límite máximo en texto o `metadata`. | Medio → **Medio** | P1 → **P1** | Válida: fijar límites razonables (p. ej. 64 KiB en `content`, 16 KiB en `metadata`) antes de automatizar. *(Defecto de robustez).* | Alta | Inspección estática. |
| **A-013** | **PARCIALMENTE CONFIRMADO** | `test_phase1_audit.py:370-410` (sin barrera de inicio), `:625-681` (kill en reposo), `:334-358` (`--backup` con `keeper` en `BEGIN`, pero sin verificar que `-wal` tenga frames pendientes). | Medio → **Medio** | P1/P0 → **P0 (3 actores/migración) + P1 (concurrencia)** | Confirmadas ausencias de barrera, kill en transacción y pruebas de 3 actores. Matiz: en `:334-358`, `keeper` sí retiene snapshot abierto, aunque falta aserción sobre tamaño de `-wal`. | Alta | Sin ejecutar suite completa. |
| **A-014** | **CONFIRMADO** | `service.py:292-304`. `reconcile_scopes` captura `(ValueError, OSError)` y revoca la reserva (`claimed_by=NULL`) incluso ante un `OSError` transitorio. | Bajo → **Bajo** | P2 → **P2** | Válida: distinguir `ValueError` (escape/redirección -> revocar) de `OSError` transitorio (preservar reserva/ámbitos o fallar sin liberar). *(Defecto menor).* | Alta | Inspección estática. |
| **A-015** | **CONFIRMADO** | `001:83-90`; `service.py:103-107`. `operation_receipts` guarda `result` íntegro (incluido `lease_token` en `claim_task`) sin caducidad. | Bajo → **Bajo** | P3 → **P3** | Válida: prefijos de sesión en `request_id` y purga opcional en mantenimiento. *(Mejora opcional).* | Alta | Inspección estática. |
| **A-016** | **CONFIRMADO** | `paths.py:23-35` vs `validate.py:25,76-84`. Sonda: `project_path(root, 'videos/E:abc')` devuelve `videos/abc` sin error cuando coincide con la unidad de `root`. | Bajo → **Bajo** | P2 → **P2** | Válida: rechazar `:` en cualquier componente en `paths.py` para alinear con `validate.py`. *(Defecto menor sin escape de raíz).* | Alta | Reproducido por sonda. |
| **A-017** | **CONFIRMADO** | `paths.py:23-35` admite `.local`, `.claude`, `collaboration_mcp` como `scope_paths`. | Bajo → **Bajo** | P2 → **P2** | Válida: lista corta de prefijos de infraestructura protegidos salvo autorización explícita. *(Mejora de defensa).* | Alta | Inspección estática. |
| **A-018** | **CONFIRMADO** | `service.py:513,325`. `fingerprint()` y `reconcile_scopes()` corren síncronamente; el hashing de archivos pesados puede bloquear el bucle FastMCP. | Bajo → **Bajo** | P2 → **P2** | Válida: ejecutar `fingerprint()` en hilo (`anyio.to_thread.run_sync`) al tratar medios grandes en Fase 3. *(Limitación futura).* | Media-alta | Sin benchmark de medios grandes. |
| **A-019** | **CONFIRMADO** | `collaboration_server.py:25-32` usa `self._mcp_server`; dependencias en `scripts/phase0-requirements.in` sin manifiesto en raíz. | Bajo → **Bajo** | P2 → **P2** | Válida: referenciar/mantener el lockfile en raíz y pruebas de transporte al actualizar `mcp`. *(Mejora de mantenibilidad).* | Alta | Inspección estática. |
| **A-020** | **PARCIALMENTE CONFIRMADO** | `COLLABORATION_MCP.md:3` y `COMPATIBILITY.md:21` sí tienen desfases; pero `DECISIONS.md:3` y `PHASE_3_CHECKLIST.md:3` reflejaban el estado previo a la auditoría F3.1 de Gemini. | Bajo → **Bajo** | P3 → **P3** | Actualizar solo los documentos realmente desfasados (`COLLABORATION_MCP.md`, `COMPATIBILITY.md`). *(Mejora opcional).* | Alta | Inspección parcial de docs. |
| **A-021** | **CONFIRMADO** | `PHASE_2_FINAL_REPORT.md:43`. El servidor no impide escrituras directas en disco sin reserva vigente. | Info → **Info** | — → **—** | Límite arquitectónico conocido; mitigación mediante `worktrees`/Git y disciplina de reservas. | Alta | — |
| **A-022** | **CONFIRMADO** | `service.py` lanza `ValueError` con texto libre sin códigos de error estables. | Info → **Info** | P3 → **P1** *(antes de automatizar)* | Válida: añadir campo `error_code` estable cuando se prepare automatización (Fase 4). *(Funcionalidad futura).* | Alta | Ver §9. |
| **A-023** | **CONFIRMADO** | `.gitignore` ignora `.local/`; las evidencias T1–T6 y C1–C4 viven allí. | Info → **Info** | P2 → **P2** | Respaldar `.local/` fuera del repo o conservar resúmenes/matrices aprobadas en documentos versionados. *(Limitación conocida).* | Alta | — |

---

## 5. Tabla consolidada de resultados

| Clasificación | Cantidad | IDs |
| --- | ---: | --- |
| **CONFIRMADO** | **21** | A-001, A-002, A-003, A-004, A-005, A-006, A-007, A-008, A-009, A-010, A-011, A-012, A-014, A-015, A-016, A-017, A-018, A-019, A-021, A-022, A-023 |
| **PARCIALMENTE CONFIRMADO** | **2** | A-013, A-020 |
| **REFUTADO** | **0** | — |
| **NO VERIFICABLE** | **0** | — |
| **Total** | **23** | |

---

## 6. Revisión de las propuestas arquitectónicas (V1 a V8)

### V1. Migraciones SQLite (`A-001`, `A-002`)
- **Confirmado:** la reconstrucción de `messages` falla con `IntegrityError` bajo `PRAGMA foreign_keys=ON` cuando existen tareas completadas referenciando `messages(id)`.
- **Manejo de claves foráneas:** `PRAGMA foreign_keys=OFF` debe ejecutarse **fuera** de la transacción (`database.py:78`), envolviendo `write_transaction` en un bloque `try ... finally` que garantice `PRAGMA foreign_keys=ON` incluso ante excepciones. Dentro de la transacción, antes de confirmar `user_version`, ejecutar `PRAGMA foreign_key_check` y fallar si devuelve filas; recrear explícitamente `inbox_sequence`, `inbox_unread` y cualquier índice perdido al reconstruir `messages`, conservando `sequence`, `id` y `read_at`.
- **`--backup` y carreras:** mover el manejo de `--backup` en `collaboration_server.py:159-163` **antes** de `database.initialize()`, validando solo que la BD exista y abriendo con `connect()` sin migrar. Para evitar que un proceso antiguo opere sobre un esquema incompatible tras una migración en caliente, verificar `PRAGMA user_version` al iniciar cada operación de escritura o en `connect()`, rechazando esquemas distintos al esperado del binario.

### V2. Registro de actores (`A-003`, `A-005`)
- Comparativa para un estudio local de 3 agentes (`codex`, `gemini`, `claude`):
  - **Opción A (tabla `actors` con FK):** ofrece integridad referencial en SQLite (`messages`, `tasks`, `task_events`, `memory`, `artifacts`), permite activar/desactivar actores por migración o tabla sin reconstruir `messages` en el futuro, pero requiere migrar/referenciar en varias tablas.
  - **Opción B (lista centralizada `ACTORS` en Python + eliminación de `CHECK` fijo en `messages`):** mucho más simple, coste mínimo, suficiente si todas las escrituras pasan por `collaboration_server.py`. Pierde protección frente a ediciones SQL manuales con typos.
  - **Recomendación equilibrada:** eliminar el `CHECK (sender IN ('codex','gemini'))` en la migración `004` sustituyéndolo por una **tabla `actors(id TEXT PRIMARY KEY, active INTEGER NOT NULL DEFAULT 1)`** (o FK en `messages` + validación centralizada desde `ACTORS` en Python). Mantiene la integridad referencial que prefiere ChatGPT sin complicar `service.py`. Distingue siempre **identidad operativa declarada (`--actor`)** de **identidad autenticada**: en `stdio` local no existe autenticación criptográfica; `--actor` atribuye acciones entre herramientas del mismo usuario de Windows.

### V3. Comunicación entre agentes (`A-006`)
- Para evitar difusión indiscriminada y conservar el aislamiento de bandejas (`read_inbox` sigue devolviendo solo `recipient = self.actor` y los acuses `read_at` siguen restringidos al destinatario real):
  - **Solución mínima compatible:** añadir una operación de solo lectura `read_thread(conversation_id, limit, after)` (o filtro `include_sent=True` / `conversation_id` en un endpoint dedicado) que permita a los participantes autorizados y a un revisor leer mensajes de una conversación específica **sin poder acusar mensajes ajenos**, y añadir un parámetro opcional `notify: list[Actor]` en `complete_task` (por defecto el autor de la tarea si es distinto del ejecutor, evitando `next(...)` arbitrario).

### V4. Identidad del proyecto (`A-010`)
- Un hash calculado sobre el archivo `.sqlite3` cambia en cada escritura (inviable para identificar el proyecto).
- **Solución correcta:** almacenar un **`project_uid` (UUID generado en `--init`)** junto con la raíz canónica en una tabla `project_meta` (o cabecera de BD), exigir en `--actor` que la BD ya exista (no crearla en silencio sin `--init`), y devolver `project_uid`, `project_root` (o nombre) y `schema_version` dentro de `get_project_digest()`. Así los tres paneles comprueban inmediatamente si apuntan al mismo proyecto y esquema.

### V5. Git y reproducibilidad (`A-004`, `A-019`)
- **Git exclusivamente local:** recomendado antes de tocar migraciones o código para el 3.er agente.
- **Exclusiones antes del primer `add`:** `.local/`, `.venv/`, `phase0-downloads/`, `**/node_modules/`, `__pycache__/`, `*.sqlite3*`, `.env*`, `.claude/backups/`, `.claude/settings.local.json`, y medios pesados/`renders` de `videos/`.
- **`.gitattributes` con `* -text`:** **muy recomendable**, porque impide conversiones automáticas CRLF/LF que alterarían el SHA-256 de fixtures, manifiestos y artefactos ya registrados en Fase 2 y F3.1.
- **Ramas y worktrees:** `main` + ramas cortas por tarea; *worktrees* solo en ediciones paralelas de código, ubicados en una carpeta ignorada dentro de la raíz (requisito de `worktree_ref`), manteniendo todos los servidores apuntando a la raíz principal y su misma base `.local/collaboration.sqlite3`.

### V6. Concurrencia y pruebas (`A-013`, `A-014`)
- Las pruebas actuales demuestran exclusión transaccional en SQLite y recuperación ante caída de proceso inactivo, pero **no** demuestran contención simultánea real con barrera de inicio, ni caída en mitad de transacción/migración, ni contenido pendiente en `-wal` antes del respaldo, ni escenarios de 3 actores.
- **Pruebas adicionales propuestas para 3 agentes:** (1) barrera (`multiprocessing.Barrier` o archivo/evento) con 3 procesos reclamando tareas concurrentemente, (2) verificación explícita de que `-wal` tiene tamaño > 0 antes de `--backup`, (3) migración 3→4 sobre BD poblada y prueba de rollback ante fallo inducido, (4) `complete_task` con `codex`/`gemini`/`claude` verificando destinatario correcto y aislamiento de bandejas.

### V7. Producción audiovisual y trazabilidad (`A-008`, `A-009`, `A-016`, `A-017`, `A-018`)
- Con múltiples proyectos, reels y videos largos bajo `videos/<proyecto>/`:
  - **Exclusión editorial (`A-009`):** es imprescindible cualificar `timeline.json` y `design/tokens.json` por ruta relativa a la pieza/proyecto, no globalmente por nombre base.
  - **Artefactos y tareas sin entrega (`A-008`):** `complete_task` **no** debe exigir artefactos obligatoriamente (auditorías y validaciones pueden no generar archivo), pero cuando existan artefactos vinculados debe poder verificarse su huella en `get_artifact(verify=True)` y registrarse `inputs` en `metadata`.
  - **Rutas y archivos pesados (`A-016`, `A-017`, `A-018`):** unificar rechazo de `:` en `paths.py`, excluir prefijos de infraestructura (`.local`, `.venv`, `.git`) y mover `fingerprint()` a un hilo auxiliar cuando se manejen videos pesados.

### V8. Automatización futura (`A-007`, `A-011`, `A-012`, `A-015`, `A-022`)
- Antes de un futuro orquestador local (Fase 4, fuera de alcance actual), son realmente necesarios: códigos de error estables (`A-022`, **P1**), campo `assignee`/cancelación (`A-007`), límites de tamaño en mensajes/memorias (`A-012`) y lectura sin inferencia sobre `get_project_digest`/`list_tasks`. No se diseña ni implementa el orquestador en esta verificación.

---

## 7. Pruebas realizadas

Ejecutadas con `.\.venv\Scripts\python.exe -B -c "..."` sobre directorios temporales aislados (sin tocar `.local/collaboration.sqlite3` ni correr la suite completa):

1. **Sonda `A-001` (reconstrucción de `messages`):**
   - BD v3 temporal con 1 tarea completada (`completion_message_id` no nulo).
   - Con `foreign_keys=ON` dentro de `write_transaction`: `DROP TABLE messages` falló con `sqlite3.IntegrityError: FOREIGN KEY constraint failed`.
   - Con `PRAGMA foreign_keys=OFF` antes de `BEGIN`: reconstrucción exitosa, `PRAGMA foreign_key_check` = `[]`, pero `PRAGMA index_list(messages)` devolvió únicamente `['sqlite_autoindex_messages_1']` (índices `inbox_sequence` e `inbox_unread` perdidos si no se recrean).
2. **Sonda `A-016` (letra de unidad en componente):**
   - `project_path(root, f'videos/{root.drive}abc')` en la misma unidad devolvió `videos/abc` sin error; con otra unidad (`Z:abc`) lanzó `Path escapes the authorized directory`.
3. **Sonda `A-009` (exclusión editorial):**
   - `editorial_resources('videos/p1/reels/r1/timeline.json')` devolvió `{'timeline.json'}` (colisión global).
   - `editorial_resources('packages/contracts')` devolvió `set()` (no detecta `fixtures/design/tokens.json` anidado al crear la tarea).

---

## 8. Discrepancias con Claude

1. **Prioridad de `A-008` (exigir artefactos al completar):** Claude sugiere comprobar/exigir huellas en `complete_task`; matizamos que muchas tareas de revisión o coordinación no producen archivo nuevo, por lo que la verificación debe aplicarse solo si la tarea declara o registra artefactos.
2. **Alcance de `A-013` en respaldo WAL (`test_phase1_audit.py:334-358`):** el test sí mantiene una conexión `keeper` abierta en `BEGIN`, pero no afirma directamente que `-wal` contenga datos sin checkpoint; es una debilidad de aserción de la prueba, no un fallo demostrado de `backup_to`.
3. **Alcance de `A-020` (documentación desfasada):** `DECISIONS.md:3`, `PHASE_3_CHECKLIST.md:3` y `PHASE_3_1_IMPLEMENTATION_REPORT.md:3` reflejaban el estado legítimo previo a la auditoría F3.1 de Gemini, no un olvido de mantenimiento.

---

## 9. Evaluación de las prioridades propuestas por ChatGPT

- **`A-010` (elevar P1 → P0):** **Acuerdo total.** Sin `project_uid` en `get_project_digest` y prohibición de crear BD vacía con `--actor`, un error de configuración al registrar a Claude pasaría silencioso.
- **`A-006` (elevar P1 → P0):** **Acuerdo condicionado.** Técnicamente Claude puede auditar vía artefactos (`get_artifact`) y mensajes dirigidos sin `read_thread`, por lo que no es un bloqueo duro de protocolo; sin embargo, si el flujo operativo de auditoría de ChatGPT exige que Claude lea hilos completos desde el primer turno, elevarlo a **P0** es de coste bajo y recomendable.
- **`A-022` (elevar P3 → P1 antes de automatizar):** **Acuerdo total.** Los códigos de error estables son innecesarios en turnos manuales pero imprescindibles antes de automatizar (Fase 4).

---

## 10. Hallazgos adicionales

1. **Verificación de `schema_version` en procesos ya abiertos:** como señaló Claude en §5.A2, `database.py:80` solo comprueba `user_version` al iniciar `initialize()`. Si un proceso viejo permanece abierto mientras otro ejecuta una migración incompatible, conviene comprobar `user_version <= MIGRATION_COUNT` en `connect()` o antes de mutaciones críticas.

---

## 11. Correcciones imprescindibles antes de integrar Claude

1. **Git local (`A-004`):** inicializar repositorio local con `.gitignore` ampliado y `.gitattributes` (`* -text`).
2. **Respaldo seguro (`A-002`):** que `--backup` no llame a `initialize()` y respaldar antes de aplicar cualquier migración.
3. **Ejecutor de migraciones + Migración 004 (`A-001`, `A-003`):** `PRAGMA foreign_keys=OFF` fuera de transacción con `try/finally`, `foreign_key_check`, reconstrucción de `messages` conservando índices, fuente única de actores (`codex`, `gemini`, `claude`) y regla explícita de destinatario en `complete_task`.
4. **Identidad de proyecto y raíz (`A-010`):** exigir `--init` para crear BD y exponer `project_uid` + `schema_version` en `get_project_digest`.
5. **Pruebas P0 de 3 actores (`A-013`):** migración 3→4 poblada, rollback ante fallo, `--backup` sin migrar, y contención/mensajería con 3 actores.

---

## 12. Recomendaciones antes de automatizar

- Implementar `A-006` (si no se elevó a P0), `A-007` (asignación/cancelación), `A-009` (exclusión editorial por pieza), `A-011` (revocación de memoria), `A-012` (límites de tamaño), `A-014` (preservar reserva ante `OSError`), `A-016` (rechazo uniforme de `:`) y `A-022` (códigos de error estables).

---

## 13. Limitaciones

- No se ejecutó la suite completa de 47 pruebas ni se abrió la base de producción `.local/collaboration.sqlite3`.
- No se inspeccionaron configuraciones privadas ni credenciales de usuario.
- Los tiempos/costes de implementación son estimaciones cualitativas.

---

## 14. Veredicto final

**`REQUIERE CORRECCIONES`**

La arquitectura actual (**`stdio` por actor + SQLite WAL + trabajador local separado**) **puede y debe conservarse**. No requiere cambios estructurales ni nueva infraestructura, pero **sí** exige aplicar las 5 correcciones imprescindibles de §11 antes de habilitar `actor=claude` en producción.
