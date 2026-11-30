---
name: collaboration
description: Coordina un objetivo común con Codex y Gemini, reparte entregables y consolida resultados por tarea y versión.
---

## Cuándo usarla

Úsala cuando el productor pida coordinar una entrega con trabajo repartible. Para una decisión técnica sin producción conjunta usa [debate](../debate/SKILL.md). Para evaluar una entrega usa [review](../review/SKILL.md).

## Herramientas MCP

`get_project_digest`, `read_inbox`, `list_tasks`, `get_task_status`, `create_task`, `send_message` y `list_artifacts`. El ejecutor usa las operaciones de reserva y publicación descritas en [delegation](../delegation/SKILL.md).

## Flujo y responsabilidades

1. El coordinador confirma actor, conversación, objetivo autorizado, entregables, criterios de aceptación y condición de cierre. En el hilo acuerda roles por tarea y quién integra. Cualquiera de los dos agentes puede coordinar, ejecutar o revisar. El productor abre cada turno y resuelve decisiones fuera del encargo.
2. El coordinador consulta el hilo y la cola para reutilizar trabajo. Divide por resultados verificables y ámbitos disjuntos, crea primero las tareas de base y referencia sus IDs en `dependencies` al crear las dependientes. Para archivos editoriales aplica la propiedad de [AGENTS.md](../../../AGENTS.md). Comparte en un mensaje el objetivo, responsables, tareas y criterio de entrega.
3. El ejecutor reclama la tarea autorizada, informa en hitos o al detectar un bloqueo y registra la entrega según delegation. Un revisor independiente aplica review si la tarea lo requiere.
4. El coordinador consulta estados y artefactos de las tareas acordadas, contrasta los criterios y consolida la versión aceptada de cada entrega. Si integra en un archivo, lo hace bajo la reserva de integración. Informa al productor del resultado, IDs, veredictos y pendientes con responsable.

## Finalización, errores y autonomía

Cierra la coordinación cuando cada resultado requerido tiene evidencia y veredicto, o entrega un estado parcial identificando el bloqueo, la decisión pendiente y los IDs. Deriva colisiones o dependencias atascadas a [conflict-resolution](../conflict-resolution/SKILL.md). Respeta el conjunto de trabajo acordado. La llegada de un mensaje deja información para un turno manual.

**Ejemplo.** Codex coordina dos notas sobre subtítulos. Gemini produce la nota con su propio ámbito y Codex prepara la síntesis en una tarea que depende de esa nota. Gemini puede coordinar la siguiente entrega y encargar a Codex la ejecución.
