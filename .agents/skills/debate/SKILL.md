---
name: debate
description: Organiza un debate técnico entre los paneles con propuestas independientes, evidencia y un límite de rondas.
---

## Cuándo usarla

Úsala para elegir entre alternativas técnicas con consecuencias distintas. Usa [review](../review/SKILL.md) si la pregunta es si una entrega concreta cumple criterios ya acordados.

## Herramientas MCP

`get_project_digest`, `read_inbox`, `send_message`, `get_artifact` si la evidencia tiene ID, y `search_memory`/`save_memory` mediante [project-memory](../project-memory/SKILL.md) para conclusiones duraderas.

## Flujo y responsabilidades

1. El facilitador fija pregunta, restricciones, criterios comparables, evidencia base, conversación y máximo de dos rondas. Cada agente forma su propuesta con la misma evidencia en un turno manual antes de leer la postura ajena. Si ya la conoce, declara esa limitación. A continuación comparte propuesta, argumentos, referencias y supuestos.
2. Una ronda es un intercambio con hasta una respuesta de cada agente. En la primera comparan alternativas y refutan con evidencia. En la segunda, si hace falta, responden a las objeciones pendientes y evalúan los costos y riesgos con los mismos criterios. Registra en el hilo el número de ronda para reanudar sin repetirla.
3. El facilitador entrega una recomendación con motivos y grado de acuerdo. Si persiste un desacuerdo, presenta al productor las opciones, evidencias, supuestos y la decisión que queda abierta. Registra como decisión duradera únicamente lo acordado dentro de la autoridad delegada o lo decidido por el productor.

## Finalización, errores y autonomía

Termina al resolver la pregunta, agotar las rondas o identificar la evidencia que falta. Ante fuentes contradictorias, precisa qué versión permitiría verificar cada afirmación. Si falta la respuesta de un agente, deja el estado en el hilo y termina el turno. El productor puede autorizar rondas adicionales y fijar su límite. Cada postura se conserva aunque no haya consenso.

**Ejemplo.** Ante PNG RGBA frente a un códec intermedio, ambos proponen un criterio de calidad y costo con el mismo fixture. Si difieren en la tolerancia de alfa al final de la ronda 2, el facilitador entrega ambas tolerancias y sus efectos al productor.
