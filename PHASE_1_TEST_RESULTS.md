# Resultados de pruebas de Fase 1 — Auditoría independiente

**Fecha:** 28 de noviembre de 2026  
**Entorno verificado (`.venv`):**
- Python: `3.13.14 (main, Jun 23 2026, 15:19:27) [MSC v.1944 64 bit (AMD64)]`
- SQLite: `3.53.1` (`2026-05-05 10:34:17 c88b22011a54b4f6fbd149e9f8e4de77658ce58143a1af0e3785e4e6475127e9`)
- Base de datos principal (`.local/collaboration.sqlite3`): **sin modificar**; todas las pruebas utilizaron directorios y bases de datos temporales aisladas.

---

## Resumen de ejecución

| Suite | Archivo | Resultado (sin sandbox) | Resultado (en sandbox Windows) | Tiempo |
| :--- | :--- | :--- | :--- | :--- |
| Suite reportada por Codex | [tests/test_collaboration.py](file:///e:/proyectos/redes/tests/test_collaboration.py) | **10 / 10 OK** | 8 OK, 1 ERROR (`mklink /J` `Acceso denegado.`), 1 bloqueada en pipe `stdio` | `8.564s` |
| Pruebas de dominio de auditoría | [tests/test_phase1_audit.py](file:///e:/proyectos/redes/tests/test_phase1_audit.py) (`AuditDomainTests`) | **8 / 8 OK** | **8 / 8 OK** | `4.640s` *(sandbox)* |
| Suite completa de auditoría (dominio + `stdio`) | [tests/test_phase1_audit.py](file:///e:/proyectos/redes/tests/test_phase1_audit.py) | **11 / 11 OK** | `AuditStdioTests` bloqueada en pipe `stdio` | `10.498s` |

> **Nota sobre el entorno sandbox de terminal:** En Windows, el sandbox restringido bloquea la creación de *junctions* NTFS (`cmd.exe /d /c mklink /J` -> `Acceso denegado.`) y bloquea la comunicación de subprocesos hijos por pipes `stdio` (observado tanto con `tests/test_collaboration.py`, `tests/test_phase1_audit.py` y `scripts/phase0-mcp.py --self-test`). Fuera del sandbox (`BypassSandbox: true`), todas las pruebas de *junctions*, procesos concurrentes y transporte `stdio` completan correctamente.

---

## 1. Ejecución independiente de las 10 pruebas existentes

Comando ejecutado:
```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p "test_collaboration*.py" -v
```

Salida verificada (`10 / 10 OK` en `8.564s`):
- `test_artifacts_are_scoped_fingerprinted_and_versioned` — `ok`
- `test_backup_and_restore_retain_search_messages_and_digest` — `ok`
- `test_completion_rolls_back_its_message_on_task_failure` — `ok`
- `test_inbox_pagination_receipts_and_actor_isolation` — `ok`
- `test_migrations_upgrade_an_existing_v1_database` — `ok`
- `test_path_escape_through_junction_or_symlink` — `ok`
- `test_scope_overlap_and_exclusive_editorial_files_across_worktrees` — `ok`
- `test_task_priority_dependency_expiry_release_and_completion` — `ok`
- `test_two_stdio_processes_exchange_unicode_and_recover_after_restart` — `ok`
- `test_wire_uses_strict_utf8_and_lf_for_json_rpc` — `ok`

---

## 2. Pruebas independientes adicionales de auditoría

Archivo creado: [tests/test_phase1_audit.py](file:///e:/proyectos/redes/tests/test_phase1_audit.py)

Comando ejecutado:
```powershell
.\.venv\Scripts\python.exe -B -m unittest tests.test_phase1_audit -v
```

Salida verificada (`11 / 11 OK` en `10.498s`):

| Prueba | Escenario auditado | Resultado | Hallazgo / Evidencia observada |
| :--- | :--- | :--- | :--- |
| `AuditDomainTests.test_invalid_inputs_and_auth_boundaries` | Actor inválido, destinatario inválido, texto en blanco, límites de `limit`/`after`/`acknowledge_ids`, dependencias inexistentes, límites de `lease_seconds`, `expected_revision` sin `task_id`. | `ok` | Todas las entradas inválidas lanzan `ValueError` sin mutar estado. |
| `AuditDomainTests.test_lease_expiry_boundary_and_self_created_task_completion` | Frontera exacta `expires_at == now`, intento de completar/liberar por socio con token real, completar tras expirar, tarea auto-creada completada (notifica al socio), re-reclamo de tarea completada. | `ok` | Exclusividad, expiración exacta y ruteo de notificación al socio funcionan según contrato. |
| `AuditDomainTests.test_memory_fts5_injection_and_unicode_edge_cases` | Payloads SQL/FTS5 hostiles (`'; DROP TABLE memory; --`, `" OR 1=1 --`, `NEAR(...)`, `content:guion`, `*`, `()`, `""`, `---`), tildes, emojis (`🎬`) y símbolos (`€`). | `ok` | Sin errores SQLite ni inyección. Confirma `AUD-05`: `"🎬"` y `"€"` solos devuelven `[]` y palabras no adyacentes no coinciden. |
| `AuditDomainTests.test_artifacts_zero_byte_worktree_and_invalid_paths` | Artefacto de 0 bytes, SHA-256 en mayúsculas, ruta dentro de `worktree_ref`, rutas inválidas (`.`, `..`, absolutas, UNC, unidad relativa `C:`, `CON`, espacios/puntos finales, ADS `:stream`). | `ok` | Registra `size_bytes=0` correctamente y rechaza las 11 variantes de ruta inválida. |
| `AuditDomainTests.test_deleted_worktree_poisons_global_claim_queue` | Eliminación en disco del `worktree_ref` de una tarea pendiente de prioridad 100 antes de llamar `claim_task()` global. | `ok` | **Confirma `AUD-01`:** `claim_task()` global aborta con `ValueError: Project path could not be resolved` aunque exista otra tarea válida. |
| `AuditDomainTests.test_editorial_exclusion_bypass_when_worktree_ref_omitted` | Tarea A con `worktree_ref="arbol-a", scope_paths=["timeline.json"]` y Tarea B con `worktree_ref=None, scope_paths=["arbol-b/timeline.json"]`. | `ok` | **Confirma `AUD-04`:** ambas tareas son reclamadas simultáneamente. |
| `AuditDomainTests.test_backup_captures_uncheckpointed_wal_and_rejects_corrupt_restore` | Respaldo en caliente con transacción lectora abierta manteniendo datos sin checkpoint en `-wal`; restauración desde archivo corrupto. | `ok` | El respaldo captura datos aún en WAL y el archivo corrupto falla sin dejar destino parcial. |
| `AuditDomainTests.test_sqlite_contention_multi_process_stress` | Dos procesos Python independientes compitiendo simultáneamente en 40 tareas (`claim_task`) + 50 `send_message` bajo `BEGIN IMMEDIATE` y `busy_timeout=5000`. | `ok` | 40/40 tareas reclamadas con intersección vacía, `integrity_check=ok`, `foreign_key_check=None`. |
| `AuditStdioTests.test_concurrent_stdio_contention_and_integrity` | Dos procesos MCP `stdio` reales (`--actor codex` y `--actor gemini`) creando 12 tareas concurrentemente, compitiendo por reclamarlas, enviando 20 mensajes Unicode y guardando 5 memorias. | `ok` | 12/12 tareas reclamadas una sola vez, 0 errores MCP, integridad SQLite verificada. |
| `AuditStdioTests.test_spoofing_parameters_and_invalid_mcp_calls` | Envío directo por JSON-RPC de `sender="gemini"`, `actor="gemini"`, `author="gemini"` desde el proceso `codex`, más llamada inválida (`complete_task` inexistente) y operación válida posterior. | `ok` | `sender`/`author` permanecen `"codex"` (suplantación imposible); el servidor sigue sano tras `isError=True`. Confirma observación menor `AUD-06` (FastMCP ignora claves extra). |
| `AuditStdioTests.test_unexpected_kill_crash_recovery` | Escrituras por MCP `stdio` seguidas de terminación abrupta `process.kill()` sin cierre limpio; reinicio posterior, verificación de buzón y recuperación tras expiración de reserva de 1 s. | `ok` | Mensajes persistidos tras `kill`, tarea abandonada recuperada por `gemini` tras vencimiento e `integrity_check=ok`. |

---

## Sondas puntuales adicionales ejecutadas

- **Inspección solo lectura de `.local/collaboration.sqlite3`:** `user_version = 2`, `journal_mode = wal`, tablas y triggers de `001`/`002` presentes.
- **Sonda `ntpath.isreserved` en Python 3.13:** `{'file.': True, 'file ': True, 'NUL.txt': True, 'a:b': False, 'CON': True}`. Las rutas tipo `a:ads` y `renders/a:ads` quedan igualmente bloqueadas por `ntpath.splitdrive` / `Path.is_relative_to(root)`.
