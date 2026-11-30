# Lista de verificación · Fase 3

**Plan preparado. Revisión independiente y autorización de implementación pendientes.** Las comprobaciones marcadas como pendientes pertenecen a un turno posterior. [Plan de Fase 3](PHASE_3_IMPLEMENTATION_PLAN.md) · [Cierre de Fase 2](PHASE_2_FINAL_REPORT.md)

| Control | Estado | Evidencia de aceptación |
| --- | --- | --- |
| Cierre de Fase 2 | Verificado | Matriz final con 8/8 aprobados, dos hilos sin pendientes ni reservas. |
| Matemática de PoC | Verificada documentalmente | Inicios 0, 150 y 300. Solapamientos de 15 frames, offsets 5,0 s y 10,0 s, máster 450 frames, 720.000 muestras por canal. |
| Revisión independiente del plan | Pendiente | Veredicto de Gemini Hydrogen con hallazgos de arquitectura, viabilidad, riesgos, medición y aceptación. |
| Autorización de implementación | Pendiente | Alcance y responsables aprobados por el productor. |
| 3A · Estación y licencias | Pendiente | Versiones y hashes de Node, Chromium, motores y FFmpeg, codecs reales, revisión de términos y telemetría, rutas Windows con espacios y Unicode. |
| 3A · Contratos y recursos | Pendiente | Esquemas y casos positivos/negativos de frames, transiciones y rutas. Tokens y recursos con referencias verificables. Propietarios editoriales por iteración. |
| 3B · Adaptadores independientes | Pendiente | Manifiestos reales de los dos adaptadores. Dos variantes de transparencia del fixture de 240 frames y un proxy legible. |
| 3B · Alfa y color | Pendiente | Parches y bordes sobre fondos claros/oscuros, perfil de alfa y color efectivo, conversión de entrega verificada por valores y etiquetas. |
| 3C · Benchmark | Pendiente | PNG RGBA, FFV1 y ProRes 4444 con mediciones repetibles de fidelidad, tiempo, disco, recursos y Windows. Alternativas justificadas y rutas nativas/adaptadas documentadas. |
| 3C · Máster y montaje | Pendiente | MP4 1080×1920 CFR 30/1, exactamente 450 frames y 15 s. Transiciones y capa híbrida verificadas por límites y hojas de contacto. |
| 3C · Audio y subtítulos | Pendiente | PCM 48 kHz estéreo, 720.000 muestras por canal, −16 ±1 LUFS, ≤ −1 dBTP y error de presentación ≤ 1 frame. Subtítulos animados en zona segura y sincronizados. |
| 3C · Trabajador y recuperación | Pendiente | MCP responde durante render. Reutilización, invalidación selectiva, cancelación de subprocesos y reanudación sin sobrescribir publicaciones. |
| 3C · Skills audiovisuales | Pendiente | Upstream fijado y revisado. `hybrid-composer`, `vertical-design-system` y `audio-subtitles-qa` se descubren y ejercitan en ambos paneles sin duplicar adaptadores. |
| 3D · QA y selección de perfil | Pendiente | Revisión cruzada de proxy, máster, métricas, manifiestos y hallazgos por frame. Decisión registrada tras experimentos. |
| Proyecto aislado | Definido | PoC bajo `videos/poc-hibrida/` cuando se autorice. Arthur Morgan permanece al margen del banco. |
| Fase 4 · Investigación documental | Preparada | Interfaces, restricciones de planes y protocolo de viabilidad descritos en el plan. Comprobaciones y orquestación reservadas para autorización futura. |

La Fase 3 se acepta cuando la PoC, sus métricas y la evidencia reproducible cumplen las puertas anteriores y el productor confirma los resultados. Los turnos de agentes mantienen activación manual.
