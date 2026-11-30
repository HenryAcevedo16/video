---
name: conflict-resolution
description: Resuelve colisiones de reservas, dependencias y evidencia obsoleta o contradictoria y escala decisiones al productor.
---

## Cuándo usarla

Úsala cuando el trabajo autorizado se detenga por reservas, dependencias, rutas o evidencia incompatible. Si la pregunta pendiente es una elección técnica, encauza el intercambio mediante [debate](../debate/SKILL.md).

## Herramientas MCP

`get_task_status`, `list_tasks`, `read_inbox`, `send_message`, `get_artifact`, `list_artifacts` y `search_memory`. Para actuar bajo autorización usa las operaciones de [delegation](../delegation/SKILL.md) y [handoff](../handoff/SKILL.md).

## Flujo y responsabilidades

1. El actor afectado obtiene estado e historial exactos. Identifica tareas, titulares, ámbitos, revisión, vencimiento, dependencias y evidencia relevante. Acota la pausa a la parte afectada.
2. Aplica el procedimiento según el conflicto.

| Conflicto | Procedimiento |
| --- | --- |
| Reserva activa incompatible | Coordina secuencia o cesión con el titular. Solo él puede liberar con token vigente. Si persiste el solapamiento, deja la tarea pendiente y termina el turno. |
| Archivo editorial compartido | Confirma con el productor un propietario lógico por iteración para cada archivo protegido. Conserva un ámbito explícito y no muevas la edición a un alias o worktree para obviar la exclusión. |
| Dependencia pendiente o bloqueada | Inspecciona `blocked_by` y el estado de cada dependencia. Retoma tras completarla. Coordina una tarea sucesora autorizada si se requiere corregir el alcance o el plan, evitando una cadena duplicada. |
| Ruta inválida | Lee `path_issue`. Si está autorizado, restaura la misma ruta y reclama con la revisión comprobada y un ID de operación nuevo. Escala si restaurarla requiere ampliar el ámbito. |
| Tarea abandonada | Distingue una reserva vigente de una vencida mediante estado y eventos. Con autorización y reserva vencida recupera por handoff. Con reserva vigente solicita cesión o deja constancia del bloqueo. |
| Resultados contradictorios o datos viejos | Compara versión, SHA-256, entradas, entorno y método. Reproduce solo el criterio disputado cuando esté dentro del ámbito. Conserva ambas evidencias y registra cuál aplica bajo qué condiciones. |

3. El titular corrige lo autorizado. El coordinador escala si quedan alternativas incompatibles, permisos dudosos, riesgo para evidencia entregada o un bloqueo que no puede resolver. Envía al productor opciones, efectos, evidencia y la decisión concreta requerida.

## Finalización, errores y autonomía

Cierra al verificar la recuperación, documentar una cesión o entregar una escalación. Ante una revisión obsoleta, reconsulta en vez de insistir con el mismo estado. Ante pérdida de respuesta, aplica la idempotencia de delegation. Los agentes conservan las evidencias y esperan un turno manual para retomar un bloqueo sin acción autorizada.

**Ejemplo.** Si se reclama `design/tokens.json` desde un worktree mientras sigue reservado en otro, el segundo agente confirma el conflicto, conserva su propuesta en su ámbito y deja al titular la edición del archivo compartido.
