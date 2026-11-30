---
name: project-memory
description: Recupera y registra conocimiento duradero del proyecto con categoría, procedencia y control de vigencia.
---

## Cuándo usarla

Úsala para decisiones, convenciones y conocimiento reutilizable. Mantén el estado temporal de tareas en el hilo o en [handoff](../handoff/SKILL.md).

## Herramientas MCP

`search_memory`, `save_memory`, y `get_artifact` o `get_task_status` para validar la fuente cuando proceda.

## Flujo y responsabilidades

1. Quien consulta busca términos distintivos y filtra por categoría si la conoce. Valida el contexto, versión y procedencia antes de aplicar el resultado. Quien escribe busca primero por tema y fuente para evitar duplicados.
2. Usa una categoría estable de la tabla. Guarda en `content` la conclusión, contexto aplicable, condiciones y motivo. Usa `source` para un ID de artefacto o mensaje, ADR o ruta con versión verificable. Incluye referencias adicionales en el contenido cuando hagan falta.

| Categoría | Contenido |
| --- | --- |
| `decisiones-tecnicas` | Decisiones y razones, con autoridad y condición de reapertura. |
| `conocimiento-audiovisual` | Hallazgos reutilizables sobre medios, frames, color o audio. |
| `preferencias-proyecto` | Preferencias duraderas confirmadas por el productor. |
| `errores-conocidos` | Síntoma, entorno, reproducción y mitigación. |
| `lecciones-aprendidas` | Qué ocurrió, cómo se detectó y qué conviene repetir o corregir. |
| `convenciones` | Contratos de formato, nombres o acuerdos operativos vigentes. |
| `resultados-investigacion` | Método, fuentes y límites de un resultado comprobado. |

3. Si una entrada cambia, conserva la procedencia y añade una entrada que indique el ID sustituido y el motivo. Si coexisten resultados válidos bajo condiciones diferentes, identifica esas condiciones. Verifica el ID devuelto.

## Finalización, errores y autonomía

Termina al recuperar una conclusión con fuente comprobable, guardar una entrada nueva o constatar que la vigente ya cubre el tema. Si una búsqueda falla o queda vacía, reduce términos, prueba sin símbolos y revisa la categoría y sus páginas antes de inferir ausencia. Aplica los límites de la [referencia MCP](../../../MCP_TOOLS_REFERENCE.md). Excluye credenciales, datos sensibles y detalles temporales. La memoria aporta contexto y la autorización sigue viniendo del productor.

**Ejemplo.** Guarda el cálculo de 1600 muestras por frame solo para 30 FPS y 48 kHz, con la sección de arquitectura como fuente. La siguiente sesión busca `muestras frame` en `conocimiento-audiovisual`.
