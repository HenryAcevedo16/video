# Lista de verificación · Fase 1

**Estado · Fase 1 aprobada por el productor.** Ambos paneles confirmaron la persistencia tras reiniciar Antigravity. [Informe final](PHASE_1_FINAL_REPORT.md) · [Informe de integración](PHASE_1_INTEGRATION_REPORT.md) · [Protocolo de aceptación](PHASE_1_ACCEPTANCE_TEST.md)

| Criterio | Estado | Evidencia |
| --- | --- | --- |
| CLI local con identidades independientes y MCP stdio UTF-8/LF | Verificado | Dos procesos Windows, esquemas MCP anunciados y comprobación de bytes JSON-RPC. |
| Mensajería y persistencia entre reinicios | Verificado | Envío bidireccional, Unicode, acuses por destinatario, reintentos y recuperación tras cierre y terminación abrupta. |
| Prioridad, dependencias y transiciones de tareas | Verificado | Un ganador por tarea bajo contención, finalización y aviso atómicos, vencimiento, liberación y renovación con revisión vigente. |
| Recuperación de referencias inválidas | Verificado | Worktree eliminado en tarea pendiente y reclamada, ámbito redirigido por junction, motivo persistido y reclamo tras restaurar la ruta. |
| Exclusión física y editorial | Verificado | Directorio y descendiente, worktrees distintos, ruta prefijada, variantes de mayúsculas y separadores, y carrera por alias en Windows. |
| Memoria compartida | Verificado | FTS5 con términos no contiguos, tildes, búsqueda por campo, símbolos literales, paginación y límites del respaldo. |
| Artefactos | Verificado | SHA-256, versiones, archivo vacío, consulta por el otro actor, filtros y páginas, rechazo de rutas externas. |
| Validación de entrada MCP | Verificado | El esquema rechaza argumentos extra e intentos de suplantación antes de registrar datos. |
| Actualización desde esquema 2 | Verificado en base principal | Migración 003 al esquema 3, conteos y filas originales iguales al respaldo, integridad correcta y cero infracciones de claves foráneas. La prueba poblada conservó las referencias a las revisiones. |
| Respaldo y recuperación | Verificado | Snapshot con datos sin checkpoint, restauración válida, rechazo de copia corrupta y recuperación de reservas tras caída. |
| Documentación y regresión | Verificado | Referencia de las 15 herramientas, ADR-08 y descubrimiento conjunto de 27 pruebas. [Referencia MCP](MCP_TOOLS_REFERENCE.md) |
| Segunda auditoría de Gemini | Aprobado para integración | AUD-01 a AUD-07 resueltos y 27 pruebas verificadas por Gemini. [Auditoría final](GEMINI_PHASE_1_FINAL_AUDIT.md) |
| Respaldo y registro global autorizados | Verificado | Respaldo v2 restaurado en una copia temporal. Configuraciones originales respaldadas y bases compartidas. Las CLI reconocen `collaboration` y `phase0`, y Gemini conserva `github`. |
| Prueba de arranque y acceso previos al reinicio | Verificado | 15 herramientas en cada proceso, actores independientes y mensajes de diagnóstico Unicode leídos, acusados y consultables al reiniciar los procesos MCP. |
| Primera sesión nativa de `FASE1-COLLAB-001` | Verificada por Codex | 15 herramientas disponibles. Dos cierres de Gemini acusados. Tarea `a447d25bc203410c9d23dc73a4c9f57f` completada en revisión 3, con historial `created`, `claimed`, `completed`. |
| Entrega y memoria de Gemini | Verificadas | Artefacto `0d7311e48dd441039dc59e598828fb88`, versión 1, 4326 bytes y SHA-256 coincidente con el archivo físico. Memoria `f47a35fc8be34d6a832e4dcd27a1915a` vinculada por ID de artefacto. Confirmación de Codex `a15ab74876c0447588c34579e9d61170`. |
| Persistencia desde ambos paneles tras reiniciar Antigravity | Aprobada | Codex y Gemini verificaron independientemente las 15 herramientas, actores, mensajes y acuses por destinatario, tarea en revisión 3, artefacto, huella y memoria. [Detalle](PHASE_1_FINAL_REPORT.md#persistencia-de-fase1-collab-001) |

El productor confirmó el cierre tras recibir los dos veredictos independientes. [Arquitectura V2.1](ARCHITECTURE_V2.1.md)
