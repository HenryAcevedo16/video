# Lista de verificación · Fase 3

**F3.1 implementado localmente.** Correcciones incorporadas al plan. Revisión específica de Gemini Hydrogen y autorización del bloque siguiente pendientes. [Plan vigente](PHASE_3_IMPLEMENTATION_PLAN.md) · [Cierre de Fase 2](PHASE_2_FINAL_REPORT.md)

| Bloque o control | Estado | Evidencia o condición para avanzar |
| --- | --- | --- |
| Revisión del plan F3-R1 a F3-R4 | Correcciones incorporadas | Vigencia V2.1, orden de bloques, tolerancias congeladas, controles Windows programados. [Correcciones](PHASE_3_CORRECTIONS_REPORT.md) |
| F3.1 · Contratos y validación | Verificado localmente | Esquemas v1, dos fixtures independientes, pruebas unitarias y 27 regresiones MCP. [Implementación](PHASE_3_1_IMPLEMENTATION_REPORT.md) · [Pruebas](PHASE_3_1_TEST_RESULTS.md) |
| F3.1 · Matemática | Verificado | 240 frames/8 s y 450 frames/15 s, inicios 0/150/300, offsets 5/10 s y 720.000 muestras por canal en la PoC. |
| F3.1 · Portabilidad documental | Verificado | Rutas con espacios y Unicode, rechazo de escapes y de junction fuera de raíz. La operación de Chrome es un control de F3.3. |
| F3.2a · Benchmark sintético FFmpeg | Pendiente | Aprobación de F3.1, congelar máscaras y patrones y medir con los umbrales v1. |
| F3.3 · Adaptadores independientes | Pendiente | Rutas Windows con espacios y Unicode, Chrome headless en el entorno autorizado, perfil temporal y variables necesarias. Dos manifiestos transparentes de 240 frames. |
| F3.2b · Benchmark cruzado | Pendiente | Ambos adaptadores operativos, mediciones comparables en ambas direcciones y tolerancias aplicadas sin cambios. |
| F3.4 · Compositor híbrido | Pendiente | Overlay RGB con alfa recto, conversión final explícita, ventanas y mezcla PCM medidas, proxy y máster. |
| F3.5 · Skills audiovisuales | Pendiente | Inventario y revisión de upstream, tres skills propias probadas con contratos validados. |
| F3.6 · Trabajador audiovisual | Pendiente | Un trabajo concurrente, staging, cierre de handles antes de promoción, reanudación y MCP disponible durante los trabajos. Repetir el lanzamiento headless integrado. |
| F3.7 · PoC y aceptación | Pendiente | MP4 1080×1920 CFR 30/1 con 450 frames, 15 s, audio 48 kHz, transiciones, subtítulos, QA y revisión cruzada en proyecto aislado. |
| Decisión de formato | Pendiente | Selección por perfil tras pruebas RGB, alfa, color, tiempo, recursos, Windows y reproducibilidad. PNG RGBA8 es referencia inicial. |
| Fase 4 | En pausa | Investigación documental anterior preservada. Cualquier continuación exige autorización específica. |

La aceptación de Fase 3 requiere revisión y autorización del productor. Arthur Morgan queda fuera del banco.
