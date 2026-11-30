# Segunda auditoría técnica independiente — Validación final de Fase 1

**Auditor:** Gemini (auditor técnico independiente)  
**Fecha:** 28 de noviembre de 2026  
**Alcance:** Verificación independiente de las correcciones `AUD-01` a `AUD-07` implementadas por Codex en la Fase 1.1, migración de esquema SQLite `2 -> 3`, ejecución completa de las 27 pruebas y revisión de preparación para integración en paneles (sin modificar código fuente de Codex, sin migrar la base principal y sin registrar servidores MCP).

---

## Veredicto

**APROBADO PARA INTEGRACIÓN.**

Todas las observaciones `AUD-01` a `AUD-07` de la [primera auditoría](file:///e:/proyectos/redes/GEMINI_PHASE_1_AUDIT.md) están **resueltas** y verificadas mediante inspección de código, migración concurrente sobre bases temporales y ejecución de las **27 pruebas automatizadas (27/27 OK)** en Windows con la `.venv` validada. No se detectaron regresiones nuevas ni impedimentos para proceder con la migración controlada de la base principal y el registro autorizado de `studio_collaboration` en ambos paneles.

---

## 1. Verificación individual de hallazgos (`AUD-01` a `AUD-07`)

| ID | Severidad original | Estado final | Evidencia resumida |
| :--- | :--- | :--- | :--- |
| **AUD-01** | ALTO | **RESUELTO.** | `reconcile_scopes` y `effective_scopes` aíslan worktrees/ámbitos rotos (`path_issue`, evento `path_blocked`), revocan solo su reserva y permiten reclamar otras tareas y recuperar la tarea al reparar la ruta (`path_recovered`). |
| **AUD-02** | ALTO | **RESUELTO.** | Implementadas y probadas por MCP `stdio` nativo las 4 herramientas faltantes (`get_artifact`, `list_artifacts`, `list_tasks`, `renew_task`), completando el catálogo de **15 herramientas** documentado en [MCP_TOOLS_REFERENCE.md](file:///e:/proyectos/redes/MCP_TOOLS_REFERENCE.md). |
| **AUD-03** | MEDIO | **RESUELTO.** | Creados [PHASE_1_IMPLEMENTATION_REPORT.md](file:///e:/proyectos/redes/PHASE_1_IMPLEMENTATION_REPORT.md), [PHASE_1_CHECKLIST.md](file:///e:/proyectos/redes/PHASE_1_CHECKLIST.md), [MCP_TOOLS_REFERENCE.md](file:///e:/proyectos/redes/MCP_TOOLS_REFERENCE.md) y [PHASE_1_CORRECTIONS_REPORT.md](file:///e:/proyectos/redes/PHASE_1_CORRECTIONS_REPORT.md), consistentes con la implementación real. |
| **AUD-04** | MEDIO | **RESUELTO.** | `editorial_resources` y `effective_scopes` detectan `timeline.json`, `design/tokens.json` y `design` bajo cualquier prefijo, mayúsculas, separadores `\`/`/` y *junctions* en Windows, bajo transacción única `BEGIN IMMEDIATE`. |
| **AUD-05** | MEDIO | **RESUELTO.** | `memory_query_parts` y `search_memory` combinan términos FTS5 no contiguos con `AND` y grupos de símbolos/emojis (`€`, `🎬`, `%`) mediante `instr` parametrizado en hasta 1 000 candidatos recientes, con límites estrictos de entrada. |
| **AUD-06** | BAJO | **RESUELTO.** | `CollaborationMCP` añade `additionalProperties: False` en `list_tools` y activa `validate_input=True` en `run_stdio_async`; argumentos extra (`sender`, `actor`, `author`, etc.) son rechazados antes de ejecutar la herramienta. |
| **AUD-07** | BAJO | **RESUELTO.** | `ADR-08` en [DECISIONS.md](file:///e:/proyectos/redes/DECISIONS.md) documenta `collaboration_server.py` + `collaboration_mcp/`; `unittest discover -s tests -v` ejecuta las 27 pruebas de ambas suites conjuntamente. |

### Detalle de verificación por hallazgo

- **AUD-01:** En [collaboration_mcp/service.py](file:///e:/proyectos/redes/collaboration_mcp/service.py#L260-L362), `claim_task()` ejecuta `reconcile_scopes` sobre reservas activas y candidatas `pending` dentro de `BEGIN IMMEDIATE`. Si un `worktree_ref` desaparece o un `scope_path` es redirigido por *junction*, la tarea afectada pasa a `path_issue != NULL` (vista `status='blocked'`, evento `path_blocked` en `task_events`) y libera su reserva sin abortar `claim_task()`. Verificado en `test_deleted_worktree_does_not_poison_global_claim_queue`, `test_deleted_worktree_revokes_only_its_active_reservation` y `test_invalid_scope_junction_can_be_repaired`.
- **AUD-02:** Las 15 herramientas registradas en [collaboration_server.py](file:///e:/proyectos/redes/collaboration_server.py#L40-L134) son:
  1. `send_message`
  2. `read_inbox`
  3. `create_task`
  4. `claim_task`
  5. `complete_task`
  6. `release_task`
  7. `renew_task`
  8. `get_task_status`
  9. `list_tasks`
  10. `save_memory`
  11. `search_memory`
  12. `register_artifact`
  13. `get_artifact`
  14. `list_artifacts`
  15. `get_project_digest`

  Verificado por MCP `stdio` en `test_four_added_tools_over_stdio_and_editorial_alias_race` y `test_renewal_ownership_expiry_and_revision`: consulta cruzada de artefactos, filtros y paginación (`limit`/`offset`/`next_offset`), renovación exclusiva por titular vigente con incremento de revisión y rechazo de revisiones obsoletas o reservas expiradas.
- **AUD-03:** Contrastados [PHASE_1_IMPLEMENTATION_REPORT.md](file:///e:/proyectos/redes/PHASE_1_IMPLEMENTATION_REPORT.md), [PHASE_1_CHECKLIST.md](file:///e:/proyectos/redes/PHASE_1_CHECKLIST.md), [MCP_TOOLS_REFERENCE.md](file:///e:/proyectos/redes/MCP_TOOLS_REFERENCE.md) y [COLLABORATION_MCP.md](file:///e:/proyectos/redes/COLLABORATION_MCP.md) contra `collaboration_server.py` y `003_audit_corrections.sql`: firmas, valores por defecto, estados (`pending`, `claimed`, `completed`, `blocked`), límites y ejemplos coinciden exactamente.
- **AUD-04:** En [collaboration_mcp/paths.py](file:///e:/proyectos/redes/collaboration_mcp/paths.py#L10-L20), `editorial_resources` normaliza separadores y `casefold()`. Probado con `TREE-ALIAS\DESIGN\TOKENS.JSON` sobre *junction* Windows (`tree-alias -> tree-b`), omisión de `worktree_ref` y carrera concurrente `asyncio.gather` entre `codex` y `gemini` (`test_editorial_exclusion_when_worktree_ref_omitted`, `test_four_added_tools_over_stdio_and_editorial_alias_race`).
- **AUD-05:** En [collaboration_mcp/service.py](file:///e:/proyectos/redes/collaboration_mcp/service.py#L55-L75) y [L462-L501](file:///e:/proyectos/redes/collaboration_mcp/service.py#L462-L501), `memory_query_parts` valida longitud `<= 256`, rechaza controles no espaciales y sustitutos Unicode, limita a 16 términos/grupos, separa palabras (FTS5 `AND`) de símbolos/emojis (`instr` parametrizado sobre `SYMBOL_SCAN_LIMIT = 1000` candidatos recientes) y acota `offset <= 10000`. La limitación de ventana de 1 000 candidatos para símbolos está explícitamente documentada en [MCP_TOOLS_REFERENCE.md](file:///e:/proyectos/redes/MCP_TOOLS_REFERENCE.md#L62).
- **AUD-06:** En [collaboration_server.py](file:///e:/proyectos/redes/collaboration_server.py#L24-L38), `list_tools` declara `additionalProperties: False` y `run_stdio_async` registra `self._mcp_server.call_tool(validate_input=True)(self.call_tool)`. Probado por JSON-RPC directo en `test_spoofing_parameters_and_invalid_mcp_calls` con rechazo explícito (`isError=True`, `"Additional properties"`) y cero escrituras en SQLite.
- **AUD-07:** [DECISIONS.md](file:///e:/proyectos/redes/DECISIONS.md#L14) incorpora `ADR-08` y `unittest discover -s tests -v` ejecuta las 27 pruebas (`test_collaboration.py` + `test_phase1_audit.py`).

---

## 2. Verificación de migración SQLite (`2 -> 3`) y estado de la base principal

- **Base principal intacta:** Lectura en modo `ro` de `.local/collaboration.sqlite3` confirmó `user_version = 2` e `integrity_check = ok`.
- **Migración `003_audit_corrections.sql`:**
  - Añade `tasks.path_issue`, tabla `task_editorial_scopes`, reconstruye `task_events` (añadiendo `detail` y eventos `renewed`, `path_blocked`, `path_recovered`) y recrea `artifacts` manteniendo la clave foránea `(task_id, task_revision) REFERENCES task_events_v3(task_id, revision)` e índices de consulta.
  - Verificada en copia poblada (`test_upgrade_populated_v2_snapshot_preserves_artifact_links_and_leases`): preserva mensajes, tareas, historial, memoria FTS5, artefactos ligados a revisiones previas y reservas activas.
  - Verificada en **inicio simultáneo de dos procesos** sobre base temporal de esquema `2` seguida de una tercera ejecución idempotente de `--init`: ambos procesos terminaron con código `0`, `user_version = 3`, `integrity_check = ok`, `foreign_key_check = []` y conteos intactos.
  - Respaldo en caliente con datos WAL sin checkpoint y restauración verificados en `test_backup_captures_uncheckpointed_wal_and_rejects_corrupt_restore`.

---

## 3. Revisión de preparación para integración (sin aplicar cambios)

| Elemento revisado | Estado | Observación |
| :--- | :--- | :--- |
| Plantillas MCP | Listas | [codex-collaboration.toml](file:///e:/proyectos/redes/config/examples/codex-collaboration.toml) y [gemini-collaboration.json](file:///e:/proyectos/redes/config/examples/gemini-collaboration.json) usan el nombre `studio_collaboration`, `PROJECT_ROOT/.venv/Scripts/python.exe` y `PROJECT_ROOT/collaboration_server.py`. |
| Misma base SQLite | Verificado | `collaboration_server.py` fija `--project-root` al directorio del script y `--database` por defecto a `.local/collaboration.sqlite3`, independiente del `cwd` del panel. |
| Identidades independientes | Verificado | `--actor codex` y `--actor gemini` en cada plantilla; validación estricta de esquema impide suplantación por parámetros. |
| Intérprete Python | Verificado | `e:\proyectos\redes\.venv\Scripts\python.exe` (`CPython 3.13.14`, `SQLite 3.53.1`). |
| Conservación de `phase0` | Verificado | El nombre `studio_collaboration` no colisiona con `phase0`; [scripts/phase0-mcp.py](file:///e:/proyectos/redes/scripts/phase0-mcp.py) y configuraciones de `phase0` permanecen intactas. |
| Procedimiento de migración y respaldo | Listo | Antes de registrar en paneles: respaldar `.local/collaboration.sqlite3` con `--backup .local/collaboration-v2-backup.sqlite3` y ejecutar `--init` para subir a esquema `3`. |
| Procedimiento de reversión | Listo | Cerrar paneles/procesos `studio_collaboration`, restaurar el respaldo v2 (o retirar `.local/collaboration.sqlite3*` y restaurar a ruta nueva/copia), y eliminar únicamente la entrada `studio_collaboration` de `~/.codex/config.toml` y `~/.gemini/config/mcp_config.json`, conservando `phase0`. |

---

## Pasos siguientes recomendados (tras autorización del productor)

1. Respaldar `.local/collaboration.sqlite3` y ejecutar `.venv\Scripts\python.exe -B collaboration_server.py --init` para migrar la base principal al esquema `3`.
2. Registrar `studio_collaboration` en `~/.codex/config.toml` y `~/.gemini/config/mcp_config.json` sustituyendo `PROJECT_ROOT` por `e:/proyectos/redes`, conservando `phase0`.
3. Ejecutar la prueba de humo de paneles indicada en [COLLABORATION_MCP.md](file:///e:/proyectos/redes/COLLABORATION_MCP.md#L34) (`áñ€🎬`, respuesta, reinicio de paneles, acuses e historial) antes de autorizar el inicio de la Fase 2.
