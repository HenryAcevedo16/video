# Correcciones del plan · Fase 3

**28 de noviembre de 2026, hora de Santo Domingo.** El productor autorizó las correcciones y F3.1. La revisión independiente de Gemini Hydrogen, `actor=gemini`, emitió **APROBADO CON CORRECCIONES MENORES**. Mensaje MCP `f6ff9245c82e4b3a9f1fb6c6e4e718b8`. Los artefactos de revisión `ba7143897a6746998f2f9e29d8e04a84` y riesgos `0f11bb2a829c49928d6db5b324456847` conservan el contexto. [Revisión](GEMINI_PHASE_3_REVIEW.md) · [Riesgos](PHASE_3_RISKS_AND_IMPROVEMENTS.md)

| Hallazgo | Corrección y verificación |
| --- | --- |
| F3-R1 · Vigencia | `VIDEO_POC_PLAN.md` identifica como históricos los 9,5 s para el segundo `xfade`, `projects/poc-15s/`, `overlay=format=auto` y `scale` aislado. Rigen 10,0 s sobre el acumulado, `videos/poc-hibrida/`, RGB con alfa recto y transferencia explícita a BT.709. `VIDEO_PIPELINE.md` identifica también el contrato anterior y el proxy apaisado como históricos. La aritmética del contrato vigente se comprobó en F3.1. |
| F3-R2 · Secuencia | F3.1 → F3.2a → F3.3 → F3.2b → F3.4 → F3.5 → F3.6 → F3.7. El banco FFmpeg sintético antecede a los adaptadores. El cruzado depende de ambos. Las skills se prueban inicialmente con los contratos y muestras locales antes de integrarlas con el trabajador. |
| F3-R3 · Puertas | El plan congela el protocolo v1 antes de medir. Establece ΔLSB por zona, canal y tipo de perfil, aceptación exacta en RGB sin pérdida, umbrales de compuesto y alfa, y puertas exactas de onset, pico y desfase. Una futura revisión requiere nueva versión y nueva línea base. |
| F3-R4 · Windows | F3.1 comprueba validación de rutas con espacios, Unicode y escape por junction. F3.3 programó el lanzamiento headless autorizado con perfil aislado y entorno mínimo. F3.6 programó la repetición dentro del trabajador y la promoción tras cerrar handles. La captura queda pendiente. |

## Mejoras opcionales evaluadas

- **F3-R5.** Corregidos en V2.1 los nombres instalados `collaboration` y `review`, y actualizada la descripción de fases para evitar la numeración obsoleta.
- **F3-R6.** Se agrega como puerta previa al aprovisionamiento documentar versión, elegibilidad, ruta de licencia y telemetría efectiva. Evita activar flujos no auditados. El inventario y la comprobación efectiva se harán en los bloques autorizados.
- **F3-R7.** Se agrega a F3.6 el cierre del árbol de procesos antes de promover, con hasta tres reintentos acotados para handles transitorios. Se conserva el intento si Windows mantiene el bloqueo.

Se preservan los informes históricos y las versiones v1 de plan, checklist y decisiones en sus rutas registradas. El texto del borrador PoC se conserva con una nota de vigencia. F3.2a y los bloques posteriores quedan pendientes de autorización. [Plan vigente](PHASE_3_IMPLEMENTATION_PLAN.md) · [Lista de verificación](PHASE_3_CHECKLIST.md)
