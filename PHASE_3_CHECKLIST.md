# Lista de verificación · Fase 3

**F3.1 verificada por Gemini. ADR-15 vigente.** Correcciones incorporadas al plan. Autorización del bloque siguiente pendiente. [Plan vigente](PHASE_3_IMPLEMENTATION_PLAN.md) · [Cierre de Fase 2](PHASE_2_FINAL_REPORT.md)

| Bloque o control | Estado | Evidencia o condición para avanzar |
| --- | --- | --- |
| Revisión del plan F3-R1 a F3-R4 | Correcciones incorporadas | Vigencia V2.1, orden de bloques, tolerancias congeladas, controles Windows programados. [Correcciones](PHASE_3_CORRECTIONS_REPORT.md) |
| F3.1 · Contratos y validación | Verificado por Gemini (GEMINI_PHASE_3_1_AUDIT.md) | Esquemas v1, dos fixtures independientes, pruebas unitarias y 27 regresiones MCP. [Implementación](PHASE_3_1_IMPLEMENTATION_REPORT.md) · [Pruebas](PHASE_3_1_TEST_RESULTS.md) |
| F3.1 · Matemática | Verificado | 240 frames/8 s y 450 frames/15 s, inicios 0/150/300, offsets 5/10 s y 720.000 muestras por canal en la PoC. |
| F3.1 · Portabilidad documental | Verificado | Rutas con espacios y Unicode, rechazo de escapes y de junction fuera de raíz. La operación de Chrome es un control de F3.3. |
| F3.2a · Benchmark sintético FFmpeg | Pendiente | Aprobación de F3.1, congelar máscaras y patrones y medir con los umbrales v1. ADR-15/DEC-26: exige protocolo v2 congelado antes de medir, sin audio; ver PHASE_3_2A_PROTOCOL_V2.md (borrador). No autorizada. |
| F3.3 · Adaptadores independientes | Pendiente | Rutas Windows con espacios y Unicode, Chrome headless en el entorno autorizado, perfil temporal y variables necesarias. Dos manifiestos transparentes de 240 frames. **ADR-15:** orden cambiado; se divide en F3.3a (tras F3.1b y W12a) y F3.3b (tras F3.4a). |
| F3.1b · Contratos v2 | Pendiente | Tras F3.2a. Paquete AV2: P-28 y 20 pruebas v1 intactas. |
| F3.3a · Primer adaptador | Pendiente | Tras F3.1b y W12a. Exige DEC-22 y DEC-23 (reservadas; defectos: «ninguna descarga» y «sin uso comercial»), comprobación oficial de licencias y elección del productor sobre la vía de W12 (tras W07 o entrega aislada). |
| F3.4a · Compositor mínimo | Pendiente | Tras F3.3a y W12b. Reel sintético: P-33 reducido y P-34. |
| F3.3b · Segundo adaptador mínimo | Pendiente | Tras F3.4a y antes de F3.2b. Paquete AV5: P-31 y P-32. |
| F3.2b · Benchmark cruzado | Pendiente | Ambos adaptadores operativos, mediciones comparables en ambas direcciones y tolerancias aplicadas sin cambios. **ADR-15:** dependencia cambiada; tras F3.3b y F3.4a, con los dos adaptadores verificados. |
| F3.4 · Compositor híbrido | Pendiente | Overlay RGB con alfa recto, conversión final explícita, ventanas y mezcla PCM medidas, proxy y máster. **ADR-15:** dependencia cambiada; tras F3.4a, W12c y F3.3b/F3.2b. |
| F3.5 · Skills audiovisuales | Pendiente | Inventario y revisión de upstream, tres skills propias probadas con contratos validados. **ADR-15:** orden cambiado; tras F3.6. |
| F3.6 · Trabajador audiovisual | Pendiente | Un trabajo concurrente, staging, cierre de handles antes de promoción, reanudación y MCP disponible durante los trabajos. Repetir el lanzamiento headless integrado. **ADR-15:** dependencia cambiada; tras F3.4 y W12d, antes de F3.5. |
| F3.7 · PoC y aceptación | Pendiente | MP4 1080×1920 CFR 30/1 con 450 frames, 15 s, audio 48 kHz, transiciones, subtítulos, QA y revisión cruzada en proyecto aislado. |
| Decisión de formato | Pendiente | Selección por perfil tras pruebas RGB, alfa, color, tiempo, recursos, Windows y reproducibilidad. PNG RGBA8 es referencia inicial. |
| Fase 4 | En pausa | Investigación documental anterior preservada. Cualquier continuación exige autorización específica. |

La aceptación de Fase 3 requiere revisión y autorización del productor. Arthur Morgan queda fuera del banco.
