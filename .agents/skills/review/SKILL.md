---
name: review
description: Revisa independientemente una versión exacta, solicita correcciones verificables y emite un veredicto acotado.
---

## Cuándo usarla

Úsala al recibir un entregable versionado y criterios de aceptación. Para acordar los criterios entre alternativas usa [debate](../debate/SKILL.md).

## Herramientas MCP

`get_project_digest`, `read_inbox`, `send_message`, `get_task_status`, `get_artifact` y `list_artifacts`. El autor usa [delegation](../delegation/SKILL.md) para publicar correcciones.

## Flujo y responsabilidades

1. El autor entrega tarea, ID de artefacto, versión y criterios. El otro agente coteja tarea, versión, revisión de registro, ruta y SHA-256 del archivo físico. Consulta la evidencia exacta y compara con los criterios. El autor conserva la versión publicada.
2. El revisor envía un veredicto por el mismo hilo. Cada hallazgo incluye gravedad, criterio afectado, evidencia reproducible, resultado esperado y observado, y verificación solicitada. Para medios, indica ID de escena, frame global o intervalo semiabierto y, si aporta precisión, frame local. Para documentos, cita sección o línea.
3. Clasifica como **bloqueante** una entrega ilegible o que impide evaluar, **alta** un criterio obligatorio incumplido, **media** un defecto acotado y **baja** una mejora menor. Aprueba cuando los criterios obligatorios se cumplen y registra las observaciones restantes. Rechaza con condiciones verificables para corregir o recuperar evidencia.
4. El autor responde por hallazgo, conserva la versión previa y publica la corregida por una ruta distinta dentro del ámbito. Si cerró la tarea o debe cambiar el ámbito, coordina una tarea sucesora autorizada que cite la entrega previa. El revisor comprueba las correcciones y posibles regresiones en la nueva versión.

## Finalización, errores y autonomía

Tras la revisión inicial, permite hasta dos ciclos de corrección y nueva revisión por entrega, salvo autorización explícita del productor para ampliar ese límite. Cierra con **aprobada** o **rechazada**, el ID evaluado y los hallazgos vigentes. Si falta el archivo o cambia la huella, informa la discrepancia y solicita una versión verificable. La revisión por sí misma no habilita editar el trabajo ajeno.

**Ejemplo.** Una capa se mantiene visible en el frame global 435 pese a un rango `[315,435)`. El revisor acusa el defecto, indica cómo comprobar el frame, y verifica en una versión nueva los frames 434 y 435.
