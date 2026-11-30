---
name: handoff
description: Transfiere contexto y recupera trabajo entre sesiones o titulares con referencias y comprobación de la reserva.
---

## Cuándo usarla

Úsala al dejar trabajo interrumpido, cederlo a otro actor o reanudar en una conversación nueva. Para el reclamo normal y la publicación usa [delegation](../delegation/SKILL.md).

## Herramientas MCP

`get_project_digest`, `read_inbox`, `list_tasks`, `get_task_status`, `list_artifacts`, `get_artifact`, `send_message`, `claim_task`, `release_task` y `renew_task` según el estado.

## Flujo y responsabilidades

1. Quien entrega anota hilo, tarea, revisión observada, objetivo, ámbito, estado, avances verificables, pruebas, próximo paso y bloqueo. Referencia IDs de artefactos y distingue borradores de entregas publicadas. Mantén el contexto temporal en el hilo o en el archivo reservado. Comparte el resumen compacto con el actor sucesor cuando corresponda.
2. Para ceder, salva el estado dentro del ámbito, registra evidencia útil cuando corresponda y libera con token y revisión vigentes. Confirma la transición y avisa al sucesor del estado observado. Para retomar personalmente, conserva los datos de reserva solo en privado y considera el vencimiento antes de dejar el turno.
3. Quien retoma confirma identidad y autorización, lee historial pertinente con `unread_only=false` y consulta tarea y artefactos. Verifica el disco si había trabajo en curso. Con una reserva propia vigente y credenciales privadas, retoma desde la revisión actual. Si se perdió la respuesta al reclamo original, recuperar ese recibo exige el mismo actor, `request_id` y argumentos exactos, seguido de control de vigencia. Con reserva cedida o vencida, reclama bajo el estado actual antes de escribir.
4. Si el trabajo ya está completado, recupera el resultado. Si la reserva sigue activa y careces del token, registra el bloqueo y coordina con su titular o con el productor. Si una publicación pudo quedar a medias, coteja estado, ruta y huella antes de decidir qué falta.

## Finalización, errores y autonomía

Termina al recuperar una reserva autorizada, confirmar una cesión o identificar el bloqueo con un siguiente paso. El token y otros secretos quedan fuera de mensajes, archivos compartidos, artefactos y memoria. Una interrupción no autoriza tomar el ámbito de otro titular ni abrir su turno.

**Ejemplo.** Tras reiniciar el IDE, Gemini recupera de su bandeja un resultado previo y comprueba que la tarea pendiente quedó liberada. Reclama su revisión actual y continúa desde el borrador identificado en el resumen.
