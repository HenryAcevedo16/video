# Informe de correcciones · Fase 1.1

**28 de noviembre de 2026 · Correcciones implementadas y verificadas localmente.** La auditoría inicial y sus reproducciones se conservan como evidencia. Los casos se mantuvieron en la suite y ahora comprueban el comportamiento corregido. [Auditoría de Gemini](GEMINI_PHASE_1_AUDIT.md) · [Resultados iniciales](PHASE_1_TEST_RESULTS.md)

| Hallazgo | Estado | Causa | Solución, archivos y pruebas |
| --- | --- | --- | --- |
| AUD-01 | Corregido | Una excepción al resolver un worktree o ámbito interrumpía el reclamo de todas las tareas. | El reclamo reconcilia cada tarea por separado, registra `path_issue` y un evento `path_blocked`, revoca la reserva afectada y sigue evaluando candidatas. Al reparar la ruta, registra `path_recovered` y permite un nuevo reclamo. Pruebas de tarea pendiente, reserva activa, ruta redirigida y recuperación. `collaboration_mcp/service.py`, `003_audit_corrections.sql`, `tests/test_phase1_audit.py`. |
| AUD-02 | Corregido | El registro MCP carecía de cuatro operaciones necesarias para las revisiones y las reservas largas. | Se añadieron `get_artifact`, `list_artifacts`, `list_tasks` y `renew_task`. Las listas tienen filtros y paginación. Ambos actores consultan metadatos. Solo el titular vigente renueva, con token y revisión. La renovación incrementa la revisión y deja obsoleta la anterior. Pruebas de las cuatro herramientas por stdio, acceso cruzado, filtros, paginación, vencimiento y rechazo de revisión vieja. `collaboration_server.py`, `collaboration_mcp/service.py`, `003_audit_corrections.sql`, ambas suites. |
| AUD-03 | Completo | Faltaban los documentos de entrega y el contrato de las herramientas. | Se crearon `PHASE_1_IMPLEMENTATION_REPORT.md`, `PHASE_1_CHECKLIST.md` y `MCP_TOOLS_REFERENCE.md`. La guía operativa se actualizó con el flujo de reparación, renovación, consultas y validación de copias. El contrato documenta argumentos, respuestas, errores, permisos y ejemplos. |
| AUD-04 | Corregido | La identidad editorial se comparaba solo contra la ruta relativa al worktree declarado. Omitir el worktree y prefijar la ruta evitaba la detección. | Se comparan caminos físicos resueltos y recursos lógicos editoriales a partir de la ruta declarada y la canónica bajo cualquier prefijo. Windows se verificó con mayúsculas, separadores y junctions. La reconciliación, la comparación de ámbitos y el reclamo se ejecutan en la misma transacción. `collaboration_mcp/paths.py`, `collaboration_mcp/service.py`, `003_audit_corrections.sql`, `tests/test_phase1_audit.py`. |
| AUD-05 | Corregido | Una única frase FTS exigía términos contiguos y el tokenizador omitía símbolos. | FTS5 combina términos literales con AND. Los grupos de símbolos se buscan como subcadenas exactas y parametrizadas dentro de hasta 1 000 candidatos recientes. Las pruebas cubren tildes, términos en campos distintos, `€`, `🎬`, `%`, entradas inválidas, paginación y el límite de candidatos. `collaboration_mcp/service.py`, `003_audit_corrections.sql`, `tests/test_phase1_audit.py`. |
| AUD-06 | Corregido | FastMCP 1.30.0 desactiva de forma predeterminada la validación de entrada de su servidor de bajo nivel. | Se habilitó `Server.call_tool(validate_input=True)` para el transporte stdio y se publica `additionalProperties: false` en el esquema raíz. Los intentos de enviar `sender`, `actor` o `author` como sustitutos se rechazan antes de escribir. Se conservan las claves libres dentro de `metadata`. `collaboration_server.py` y ambas suites. [SDK de bajo nivel](https://github.com/modelcontextprotocol/python-sdk/blob/v1.30.0/src/mcp/server/lowlevel/server.py) · [FastMCP](https://github.com/modelcontextprotocol/python-sdk/blob/v1.30.0/src/mcp/server/fastmcp/server.py) |
| AUD-07 | Completo | El plan original proponía otra carpeta y la suite inicial no cubría los casos de la auditoría. | ADR-08 registra la decisión de conservar `collaboration_mcp/`. El descubrimiento unificado ejecuta las dos suites, incluidos los casos que originalmente demostraban los defectos y las seis regresiones añadidas. `DECISIONS.md`, `COLLABORATION_MCP.md`, `tests/test_collaboration.py`, `tests/test_phase1_audit.py`. |

## Validación ejecutada

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

| Cobertura | Resultado |
| --- | --- |
| Suite original de Codex | 10 de 10. |
| Casos originales de Gemini | 11 de 11, con las reproducciones actualizadas. |
| Regresiones de Fase 1.1 | 6 de 6, incluida una carrera editorial con los dos procesos MCP y una base poblada de esquema 2. |
| Total | **27 de 27** en Windows con la `.venv`. |
| Copia temporal de la base existente | Esquema 2 → 3. Conteos conservados, `integrity_check=ok`, `foreign_key_check` sin infracciones. El respaldo se restauró y se verificó de nuevo. La base original y sus archivos auxiliares conservaron sus huellas y el esquema 2. |
| Copia poblada de esquema 2 | Conservó un artefacto vinculado a la revisión histórica, la memoria FTS y una reserva vigente. Se renovó la reserva y se completó la tarea después de migrar, con entrega en el hilo anterior. |

La base existente estaba vacía en las tablas de coordinación examinadas. Por eso la verificación de conservación de datos usa también el fixture poblado. La suite cubre recuperación tras reinicio limpio y tras terminación abrupta, y mantiene las pruebas originales de contención, restauración, artefactos y transporte a nivel de bytes.

## Límites y aceptación

- La ventana de símbolos puede omitir coincidencias anteriores a 1 000 candidatos. Los reclamos detectan y registran incidencias de ruta cuando evalúan la tarea. Consultar el estado muestra la última detección registrada.
- La exclusión coordina las reservas y las publicaciones por MCP. Los agentes comparten los permisos de disco y deben declarar sus ámbitos antes de escribir. Las reglas editoriales requieren declarar `timeline.json` y `design/tokens.json` cuando se editen, también en worktrees.
- La habilitación del validador aprovecha el servidor de bajo nivel que el transporte ya usa en la versión fijada del SDK. Las pruebas de contrato deben repetirse al cambiar esa versión.
- La segunda auditoría de Gemini, la autorización de integración y la verificación en los paneles siguen pendientes. La base principal permanece en el esquema 2 hasta la autorización. [Lista de verificación](PHASE_1_CHECKLIST.md)
