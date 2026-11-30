---
name: delegation
description: Descubre, reclama y ejecuta tareas autorizadas desde el registro MCP y publica entregas bajo una reserva vigente.
---

## Cuándo usarla

Úsala para ejecutar trabajo en cola o asignar una unidad autorizada. Para continuar desde una interrupción abre [handoff](../handoff/SKILL.md). Para concertar el plan de varios entregables abre [collaboration](../collaboration/SKILL.md).

## Herramientas MCP

`get_project_digest`, `read_inbox`, `list_tasks`, `get_task_status`, `claim_task`, `renew_task`, `release_task`, `register_artifact`, `list_artifacts`, `complete_task`. Para asignar, `create_task` y `send_message`.

## Flujo y responsabilidades

1. El asignador consulta tareas existentes del hilo y comprueba objetivo, criterios y ámbito antes de crear. Crea dependencias primero, indica destinatario propuesto por mensaje o descripción y enlaza la tarea. La asignación es una convención y el servidor atribuye la reserva al actor que la reclama.
2. El ejecutor confirma actor y revisa la bandeja y `list_tasks` por conversación. Procesa páginas con sus cursores hasta encontrar trabajo pertinente o agotar resultados. Incluye tareas `claimed` con `lease_expired=true` cuando proceda. Selecciona una tarea autorizada sin requerir que el productor copie su ID. Consulta su estado y reclama por ID y revisión. El reclamo sin ID se limita a una cola donde todas las candidatas estén autorizadas.
3. Antes de editar, comprueba titular, ámbito, revisión y vencimiento. Guarda en privado token, revisión y los argumentos de reintento necesarios. Si hace falta tiempo, renueva antes del vencimiento y sustituye la revisión local por la devuelta. Si debe cambiar el ámbito, deja evidencia del avance, libera la reserva vigente y coordina con el productor una tarea con el nuevo ámbito.
4. Conserva los bytes de cada entrega en disco. Antes de registrar un archivo terminado, compara la ruta y versión con `list_artifacts` si retomas trabajo. Usa `register_artifact` bajo la reserva con ruta relativa a la raíz del proyecto, versión, tipo y revisión vigente. Comprueba SHA-256 y conserva una ruta distinta para bytes nuevos. Completa con IDs, versión y resultado. `complete_task` publica el resumen en la misma transacción.

## Finalización, errores y autonomía

Termina con tarea completada, cesión documentada o bloqueo concreto. Si el reclamo devuelve vacío, cambia la revisión o falla por colisión, consulta el estado para discernir el motivo y aplica [conflict-resolution](../conflict-resolution/SKILL.md). Si se pierde la respuesta a una mutación, conserva el mismo `request_id` y argumentos para repetir la operación. Corrige argumentos solo con un ID nuevo tras confirmar el estado. Un resultado histórico exige comprobar vigencia. Con cola pertinente vacía, informa y termina sin crear trabajo adicional.

**Ejemplo.** Gemini encuentra una tarea del hilo sin ID proporcionado por el productor, la reclama en revisión 1, renueva desde la revisión 2 y usa la revisión 3 devuelta al registrar y completar.
