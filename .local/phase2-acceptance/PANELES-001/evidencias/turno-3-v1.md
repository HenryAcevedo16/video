# Evidencias de aceptación · PANELES-001 · T3

Actor `codex` confirmado con `get_project_digest`. Hilo `ACEPTACION-FASE2-PANELES-001`. Se recuperaron y acusaron siete mensajes de T2. Se cotejaron ocho artefactos de T1/T2 mediante metadatos MCP, tamaño y SHA-256 físico. Se aplicaron las siete skills compartidas según los escenarios.

## Estado por escenario

| Escenario | Evidencia y estado |
| --- | --- |
| F2-01 · Colaboración | Gemini completó la nota `2bcbe3594c8a47119f9dee2509b99a71` con [12,16) = 12,13,14,15. Se despejó `blocked_by` en la síntesis y la verificación invertida. Codex completó ambas tareas en revisión 3. La consolidación de Gemini queda pendiente en T4. |
| F2-02 · Debate | Propuesta de Claude recibida en `d173c38333ad4b168d0b3becafdd6012`. La propuesta privada de T1 se recuperó sin reescribir mediante el estado de sesión de Codex, y se comprobó que el texto publicado en `6b6a05f1592b48f18dc2575d6d17dc22` es idéntico carácter por carácter a la copia conservada. T1 no publicó un compromiso criptográfico previo, por lo que la comparación acredita igualdad con la copia conservada y su origen depende del estado privado. Ambas propuestas priorizan el chequeo acotado para cambios puramente editoriales. La ronda 1 distingue cambios de presentación de cambios con efecto en ámbito, dependencias o expiración y compara cobertura y costos. Pendiente la respuesta de Gemini en T4. |
| F2-03 · Revisión | El hallazgo F2-03-H1 de `65c66a870bff4c1885246754f672893b` se reprodujo con la condición 315 ≤ f < 435. V2 declara que 434 es visible y 435 queda excluido. El servidor registró v2 en revisión 2 de la reserva original y la tarea de entrega cerró en revisión 3. La v1 conserva sus 175 bytes y SHA-256 `47468c2978c5763dda1c1cd663c1c2358040652217c252136b5105d389dfb1a2`. V2 queda pendiente de revisión independiente. |
| F2-04 · Delegación | Gemini informó descubrimiento mediante `read_inbox` y `list_tasks` en `0dea676a1e424afcb13180d6c089907b`. La tarea `69478ff7968d427f9e58a17fe631b73d` muestra `claimed` r2, `renewed` r3, registro `80926624f9a2478298e3f81526d39718` en r3 y un único `completed` r4. Disco y MCP coinciden. Descubrimiento reportado por el actor y transiciones verificadas en el historial. |
| F2-05 · Handoff | Vencimiento `50a773f5c1664c6eb8fa5883b22c82d7`. Gemini dejó constancia de `lease_expired=true` antes del reclamo en `84b936daf78b4b298184d4b79005e3a9`. El historial MCP aporta `expired` r3 por system, `claimed` r4 por gemini y `completed` r5. El primer reclamo de T2 consta en ese historial a la misma hora que el evento de expiración. Cesión voluntaria `20a7c227585f494888dc5139385748bc`, `released` r3 por codex, `claimed` r4 por gemini y `completed` r5. La transferencia `9ce330b9648d41779d54c8c9b7ab9783` coincide en disco. El borrador original conserva 301 bytes y SHA-256 `9326cb01780d2b2fb67c09373786b9579ac4dc30a693fa881985b36460f314a1`. |
| F2-06 · Memoria | `search_memory` por términos, con y sin categoría, devolvió una sola conclusión `0018ef40d91b4e4f99571676a49f629b`, de gemini, en `resultados-investigacion`. Su fuente `80926624f9a2478298e3f81526d39718` resuelve a la entrega F2-04 y confirma [20,24) = 20,21,22,23. Se conservó el ID y se evitó duplicar. El ámbito autorizado siguió viniendo del productor y de la tarea. |
| F2-07 · Conflictos | Gemini reportó `task=null` en `38e22bce018f4a679e5716a0f4a7fe40`. Los ámbitos coinciden en `observacion-v1.md` y la tarea competidora solo registra `created` en r1. Codex comprobó su reserva vigente en r2 y la liberó. MCP confirma `released` r3 por codex, sin titular. La tarea `d9c2166146cd4728ba3009724f995294` permanece pendiente r1 para el reclamo de Gemini en T4. |
| F2-08 · Finalización | Pendiente de los turnos de cierre. |

## Compatibilidad multimodelo

Las ejecuciones de Gemini Hydrogen y Claude Sonnet 4.6 (Thinking) en Antigravity usan la misma infraestructura nativa `collaboration` y la misma identidad operativa `actor=gemini`. El productor identificó Hydrogen en la ejecución previa y Claude Sonnet 4.6 (Thinking) en T2. Los artefactos de T2 se identifican como Claude Sonnet 4.6 y el servidor atribuye los eventos a `gemini`. El modelo es contexto de la sesión, mientras que el actor viene del proceso MCP. No se requirieron cambios de configuración, según la confirmación del productor.

## Artefactos de T3

| Entrega | ID | Versión | SHA-256 |
| --- | --- | --- | --- |
| Verificación invertida | `0355d947bdc44236a0e5b12a11af08a2` | 1 | `408b26dfea17e4905951a5611587912a83d6bee6bb1db0a99c39d26bfa77c90a` |
| Nota corregida | `e59f85468be84e289de6f3f25ceeff64` | 2 | `4099441288a957726c43733a8efc28e4fc740ad4435a41f8aa8cdfd10db6120a` |
| Síntesis | `f210af543edb4e5fb32c8cf4c98b5f3f` | 1 | `a37dc3dea3fec87647e65cee929e16814ea3c174ed01bb3627aeb6ae304e12db` |

## Discrepancias y alcance

El Markdown de recuperación de T2 salta de r2 a r4 en su tabla. El evento `expired` r3 sí está en el historial MCP y su evidencia se conserva aquí. El servidor no conserva una traza de lectura ni un evento de reclamo rechazado en el historial de tareas, por lo que para esas observaciones también se citan los mensajes de Gemini. No se reejecutaron los pasos de T2 ni se inició T4.
