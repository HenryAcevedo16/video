# Informe final · Fase 1

**Aprobada por el productor.** Codex y Gemini emitieron independientemente **PERSISTENCIA APROBADA** después de reiniciar Antigravity y abrir conversaciones nuevas. Los dos paneles confirmaron las 15 herramientas nativas, su actor mediante `get_project_digest` y la conservación de mensajes, acuses, tareas, revisiones, memoria y artefactos. [Evidencia y protocolo](PHASE_1_ACCEPTANCE_TEST.md) · [Integración](PHASE_1_INTEGRATION_REPORT.md)

## Persistencia de FASE1-COLLAB-001

| Evidencia | Resultado |
| --- | --- |
| Hilo | `ACEPTACION-FASE1-COLLAB-001`. Se recuperó el historial con `read_inbox(unread_only=false)` por destinatario. |
| Panel Codex | `actor=codex`. Cierre `687e30a169574e3f9bdccff095e5414b` y confirmación `7e17e2d89f7945d0b70321e3aec51551` de Gemini. Ambos conservaron `is_read=true` y `read_at=2026-11-29T00:25:59.594337Z`. Unicode `áñ€🎬` íntegro en la confirmación y cero pendientes en el hilo. |
| Panel Gemini | `actor=gemini`. El productor confirmó el veredicto independiente de persistencia de Gemini. Los registros de su bandeja identificados en el protocolo son el inicio `c23326342a7944178a0afdc4e29ab828` y la confirmación de revisión `a15ab74876c0447588c34579e9d61170`. La comprobación por destinatario abarcó el acuse previo y el Unicode del inicio. La fecha exacta del acuse de Gemini no figura en la evidencia accesible desde Codex. |
| Tarea del análisis | `a447d25bc203410c9d23dc73a4c9f57f`, `completed`, revisión 3. Eventos `created` por Codex en revisión 1, `claimed` por Gemini en revisión 2 y `completed` por Gemini en revisión 3. El mensaje automático coincide con el ID de cierre. |
| Artefacto | `0d7311e48dd441039dc59e598828fb88`, autor `gemini`, versión 1, revisión de registro 2, `text/markdown`, 4326 bytes. Ruta `.local/phase1-acceptance/FASE1-COLLAB-001/remotion-vs-hyperframes.md`. |
| Huella | SHA-256 del archivo físico, registro MCP y evidencia previa coinciden en `66f980e3b14923af62d1e47adca74f33b4adb8344beed3ac9cb81315c264dc37`. |
| Memoria | `f47a35fc8be34d6a832e4dcd27a1915a`, de Gemini en `aceptacion-FASE1-COLLAB-001`. Su fuente es el artefacto, cuyo `task_id` apunta a la tarea. |

## Regresión y hallazgos

La auditoría independiente ejecutó **27/27 pruebas** de las suites existentes, 10 de coordinación y 17 de auditoría, con Python 3.13.14 y SQLite 3.53.1 en Windows fuera del sandbox. También verificó la migración poblada y concurrente de esquema 2 a 3 y la recuperación desde respaldo. La migración y el registro autorizados de la base principal se documentaron por separado. [Resultados de pruebas](PHASE_1_FINAL_TEST_RESULTS.md) · [Auditoría independiente](GEMINI_PHASE_1_FINAL_AUDIT.md)

| Hallazgo resuelto | Evidencia |
| --- | --- |
| AUD-01 | Una ruta o worktree inválidos aíslan solo la tarea afectada, con recuperación al reparar la ruta. |
| AUD-02 | Consulta y listado de artefactos, listado de tareas y renovación completan las 15 herramientas. |
| AUD-03 | Contrato y documentación coinciden con la implementación y sus límites. |
| AUD-04 | Exclusión editorial efectiva entre worktrees, alias y variantes de rutas Windows. |
| AUD-05 | Búsqueda literal y FTS5 con límites de entrada, símbolos y paginación. |
| AUD-06 | Validación estricta de argumentos MCP y rechazo de suplantación del actor. |
| AUD-07 | ADR-08 documenta la estructura real y el descubrimiento unificado de pruebas. |

## Límites observados

El sandbox de Windows puede denegar la creación de junctions y bloquear pipes stdio de subprocesos de prueba. En Codex también falló el arranque de PowerShell para leer el archivo y calcular la huella, operación recuperada con autorización fuera del sandbox. Las consultas nativas de persistencia de Codex finalizaron correctamente. Los permisos de la cuenta Windows son compartidos y la reserva coordina las operaciones MCP. Se conservan los registros y la entrega original de aceptación.
