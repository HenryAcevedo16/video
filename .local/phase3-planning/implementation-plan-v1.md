# Plan de implementación

El objetivo de aceptación es un MP4 híbrido renderizado localmente en Windows con una entrega verificable entre Gemini y Codex dentro de Antigravity IDE. El diseño y la implementación se revisan por fases. Las funciones pendientes se mantienen sin instalar ni activar durante la revisión documental.

| Fase | Trabajo y entregables | Criterio para avanzar |
| --- | --- | --- |
| **0 · Viabilidad en la estación Windows** | Registrar versiones de IDE y extensión y comprobar sus sesiones oficiales. Identificar Python real y `.venv`. Verificar runtime SQLite, WAL corregido y FTS5. Fijar Node, navegador, motores y FFmpeg por versión. Revisar la elegibilidad de Remotion, verificar el modo local de HyperFrames y registrar configuraciones desde plantillas. | Una herramienta MCP mínima aparece y responde en ambos paneles, con `á`, `ñ`, `€` y emoji en ida y vuelta, y acceso de disco acotado. Documentar qué archivo carga Gemini. Abrir y renderizar una composición mínima con cada motor sin credenciales de API ni compra adicional. |
| **1 · Coordinación persistente** | Implementar dominio Python, esquema y migraciones, mensajes, memoria, tareas, digest y registro de artefactos. Añadir reglas de `AGENTS.md` y normalización de rutas. Backup y restauración. | Ambos paneles hacen ida y vuelta tras reinicios. Dos procesos compiten por una reserva con un único ganador. Pasan reintentos, expulsión de referencias fuera de raíz mediante *junctions*, vencimiento y liberación voluntaria, rechazo de edición solapada y restauración. |
| **2 · Comportamiento colaborativo** | Siete skills compartidas, auditoría, aceptación T1–T6 y complementos C1–C4. **Cerrada y aprobada.** | Ocho escenarios aprobados, ambas colas sin pendientes ni reservas. [Informe final](PHASE_2_FINAL_REPORT.md) |
| **3 · Contratos, integración y PoC audiovisual** | Plan preparado para revisión. Contratos, adaptadores independientes, fixture de 240 frames, trabajador local, composición FFmpeg, benchmark, skills audiovisuales y PoC aislada. | Dos variantes transparentes de 8 s y entrega vertical de 15 s a 1080×1920, 30/1 y 450 frames, con transiciones, subtítulos, audio 48 kHz y QA. Decisión de intermedio tras mediciones. [Plan de Fase 3](PHASE_3_IMPLEMENTATION_PLAN.md) |
| **4 · Viabilidad de automatización y ampliaciones** | Investigación anticipada en el plan de Fase 3. Evaluar interfaces, planes, autenticación, cuotas, condiciones de parada y traspaso manual. | Prueba autorizada y acotada con cero turnos de modelo si no hay trabajo elegible. Activación bilateral condicionada a soporte oficial y al plan efectivo. [Viabilidad futura](PHASE_3_IMPLEMENTATION_PLAN.md#7-viabilidad-futura-de-fase-4) |

La numeración actual recoge el alcance acordado por el productor. Los contratos y adaptadores de la Fase 2 audiovisual histórica se incorporan a la Fase 3. El ejemplo histórico de 240 frames queda como fixture técnico de 8 s. La PoC de aceptación conserva 450 frames según [V2.1](ARCHITECTURE_V2.1.md).

## Orden de trabajo dentro de Antigravity

1. El operador abre un turno en cada panel y asigna tareas con ámbitos disjuntos. Una división inicial posible es Codex para contrato, Remotion y ensamblado, y Gemini para HyperFrames, sistema visual y revisión cruzada. El esquema se acuerda antes de editar los dos adaptadores.
2. Los agentes comparten una versión del timeline y entregan revisiones de escena mediante mensajes con IDs de artefacto. Otro agente valida evidencia y hace observaciones sobre la revisión exacta. El operador resuelve discrepancias de diseño y licencia.
3. El operador inicia el trabajador de medios. Los agentes pueden consultar resultados compactos en turnos posteriores. Limitar la concurrencia inicial a un trabajo de medios y medir CPU, RAM, disco y tiempo antes de subirla.
4. Registrar errores reproducibles con versiones, comando del adaptador, identificadores de artefacto y extracto de log. Un resultado incompleto permanece en staging. Reanudar desde las capas válidas y verificar que el resultado final conserva el mismo contrato.

Si falla la extensión dentro de Antigravity, probar la misma configuración desde Codex CLI para aislar el problema. Si falla la licencia de Remotion dentro del presupuesto, se puede probar el tramo HyperFrames y FFmpeg, dejando como pendiente la aceptación híbrida. Si falla un intermedio con alfa, conservar PNG RGBA y posponer ese códec.

[Arquitectura](ARCHITECTURE_V2.md) · [Decisiones](DECISIONS.md) · [Compatibilidad](COMPATIBILITY.md) · [Pipeline](VIDEO_PIPELINE.md) · [Skills](SKILLS_CATALOG.md)
