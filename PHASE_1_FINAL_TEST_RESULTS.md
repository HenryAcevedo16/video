# Resultados finales de pruebas — Segunda auditoría de Fase 1

**Fecha:** 28 de noviembre de 2026  
**Entorno verificado (`.venv`):**
- Python: `3.13.14`
- SQLite: `3.53.1` (`2026-05-05 10:34:17 c88b22011a54b4f6fbd149e9f8e4de77658ce58143a1af0e3785e4e6475127e9`)
- Base principal (`.local/collaboration.sqlite3`): **intacta** (`user_version = 2`, `integrity_check = ok`).

---

## 1. Ejecución unificada de las 27 pruebas

Comando ejecutado:
```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

| Entorno de ejecución | Resultado | Detalle |
| :--- | :--- | :--- |
| **Fuera del sandbox (`BypassSandbox: true`)** | **27 / 27 OK** (`22.061s`) | 10 de [tests/test_collaboration.py](file:///e:/proyectos/redes/tests/test_collaboration.py) + 17 de [tests/test_phase1_audit.py](file:///e:/proyectos/redes/tests/test_phase1_audit.py). |
| **Dentro del sandbox Windows** | Parcial por restricción de sandbox | `test_path_escape_through_junction_or_symlink` falla en `cmd.exe /d /c mklink /J` (`Acceso denegado.`) y las pruebas `stdio` con subprocesos hijos se bloquean en pipes del sandbox. Las pruebas de dominio sin *junctions* ni pipes `stdio` pasan en sandbox. |

### Lista completa de las 27 pruebas verificadas (`27 / 27 OK`)

**Suite `test_collaboration` (10 / 10):**
1. `test_artifacts_are_scoped_fingerprinted_and_versioned` — `ok`
2. `test_backup_and_restore_retain_search_messages_and_digest` — `ok`
3. `test_completion_rolls_back_its_message_on_task_failure` — `ok`
4. `test_inbox_pagination_receipts_and_actor_isolation` — `ok`
5. `test_migrations_upgrade_an_existing_v1_database` — `ok`
6. `test_path_escape_through_junction_or_symlink` — `ok`
7. `test_scope_overlap_and_exclusive_editorial_files_across_worktrees` — `ok`
8. `test_task_priority_dependency_expiry_release_and_completion` — `ok`
9. `test_two_stdio_processes_exchange_unicode_and_recover_after_restart` — `ok`
10. `test_wire_uses_strict_utf8_and_lf_for_json_rpc` — `ok`

**Suite `test_phase1_audit` (17 / 17):**
11. `test_artifacts_zero_byte_worktree_and_invalid_paths` — `ok`
12. `test_backup_captures_uncheckpointed_wal_and_rejects_corrupt_restore` — `ok`
13. `test_deleted_worktree_does_not_poison_global_claim_queue` — `ok` *(antes reproducía `AUD-01`; ahora valida `path_blocked` + `path_recovered`)*
14. `test_deleted_worktree_revokes_only_its_active_reservation` — `ok` *(regresión `AUD-01`)*
15. `test_editorial_exclusion_when_worktree_ref_omitted` — `ok` *(antes reproducía `AUD-04`; ahora valida exclusión mutua)*
16. `test_invalid_inputs_and_auth_boundaries` — `ok`
17. `test_invalid_scope_junction_can_be_repaired` — `ok` *(regresión `AUD-01`)*
18. `test_lease_expiry_boundary_and_self_created_task_completion` — `ok`
19. `test_memory_fts5_injection_and_unicode_edge_cases` — `ok` *(actualizada para validar `AUD-05`)*
20. `test_memory_search_bounds_order_and_exact_symbols` — `ok` *(regresión `AUD-05`)*
21. `test_renewal_ownership_expiry_and_revision` — `ok` *(regresión `AUD-02`)*
22. `test_sqlite_contention_multi_process_stress` — `ok`
23. `test_upgrade_populated_v2_snapshot_preserves_artifact_links_and_leases` — `ok` *(migración `2 -> 3` poblada)*
24. `test_concurrent_stdio_contention_and_integrity` — `ok`
25. `test_four_added_tools_over_stdio_and_editorial_alias_race` — `ok` *(regresión `AUD-02` + `AUD-04` por `stdio`)*
26. `test_spoofing_parameters_and_invalid_mcp_calls` — `ok` *(antes observaba `AUD-06`; ahora valida rechazo por esquema)*
27. `test_unexpected_kill_crash_recovery` — `ok`

---

## 2. Sonda independiente adicional: migración concurrente `2 -> 3` e idempotencia

Sobre una base temporal poblada con esquema `2` (`messages`, `tasks`, `task_events`, `memory`), se lanzaron **dos procesos simultáneos** de `collaboration_server.py --init`, seguidos de una **tercera ejecución** `--init`:

- Ambos procesos concurrentes finalizaron con código `0`.
- La tercera ejecución `--init` finalizó con código `0` sin errores ni duplicados.
- Resultado final verificado: `user_version = 3`, `integrity_check = ok`, `foreign_key_check = []`, conteos conservados (`messages: 1`, `tasks: 1`, `task_events: 1`, `memory: 1`).
