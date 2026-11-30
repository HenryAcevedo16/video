# Informe de implementación · Fase 1

**28 de noviembre de 2026.** La coordinación persistente está implementada. La primera auditoría de Gemini aprobó con correcciones. La Fase 1.1 incorpora los cambios solicitados y su evidencia local. La segunda auditoría de Gemini precede a la integración en los paneles. [Auditoría original](GEMINI_PHASE_1_AUDIT.md) · [Correcciones](PHASE_1_CORRECTIONS_REPORT.md) · [Lista de verificación](PHASE_1_CHECKLIST.md)

## Entrega

| Componente | Implementación |
| --- | --- |
| Transporte | `collaboration_server.py` registra 15 herramientas FastMCP 1.30.0. Los procesos `--actor codex` y `--actor gemini` usan JSON-RPC stdio UTF-8 estricto con delimitador LF y diagnósticos en stderr. El SDK valida el esquema de entrada antes de despachar. |
| Persistencia | `collaboration_mcp/database.py` usa SQLite local en WAL, `foreign_keys=ON`, `busy_timeout=5000`, `synchronous=FULL` y `BEGIN IMMEDIATE` para mutaciones. Admite respaldo en línea y restauración con comprobación de integridad. |
| Coordinación | `collaboration_mcp/service.py` implementa bandeja y acuses por destinatario, tareas con dependencias, prioridad y reservas con revisión y vencimiento, memoria compartida FTS5 y digest de 4 KiB. La finalización y su mensaje se confirman juntos. Las mutaciones con `request_id` admiten reintentos idempotentes. |
| Exclusión | `collaboration_mcp/paths.py` resuelve rutas reales dentro de la raíz autorizada. Los ámbitos físicos que se solapan y los recursos editoriales lógicos declarados se excluyen bajo la misma transacción del reclamo. Una referencia inválida se conserva con motivo y se vuelve a evaluar al reclamar. |
| Artefactos | El titular de la reserva registra metadatos versionados para un archivo dentro del ámbito. El servidor verifica la ruta y la huella SHA-256 y vincula el registro a la revisión de la tarea. Ambos actores pueden leer los metadatos. Los archivos quedan en disco. |

## Migraciones

| Versión | Esquema |
| --- | --- |
| 001 | Mensajes, tareas, dependencias, ámbitos, eventos, memoria, artefactos y recibos de operaciones. |
| 002 | Índices de bandeja y tareas e índice FTS5 de memoria. |
| 003 | Motivo de bloqueo, recursos editoriales lógicos, eventos de renovación y reparación, e índices de consultas. Conserva los vínculos de los artefactos con las revisiones ya registradas. |

La estación ejecutó con CPython 3.13.14, SQLite 3.53.1 y FastMCP 1.30.0. Las pruebas combinaron 10 casos de Codex, 11 casos originales de Gemini y seis regresiones nuevas. La copia temporal de la base existente pasó la migración 2 → 3, el respaldo y la restauración. Una segunda copia poblada verificó la conservación de artefactos, historial, reserva vigente, búsqueda y referencias. La base principal conserva el esquema 2.

## Referencias operativas

- [Guía de servidor y comandos](COLLABORATION_MCP.md)
- [Contrato de las 15 herramientas](MCP_TOOLS_REFERENCE.md)
- [Resultados originales de Gemini](PHASE_1_TEST_RESULTS.md)
- [Decisión de estructura ADR-08](DECISIONS.md)
