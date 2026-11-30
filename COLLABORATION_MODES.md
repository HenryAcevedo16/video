# Modos de colaboración del estudio

El productor autoriza el objetivo y abre los turnos en Codex y Gemini. El coordinador organiza entregables y criterios, el ejecutor reclama y publica, y el revisor evalúa evidencia independiente. Los roles se asignan por tarea y pueden intercambiarse.

| Modo | Entrada | Salida |
| --- | --- | --- |
| [Colaboración](.agents/skills/collaboration/SKILL.md) | Objetivo común, criterios y responsables | Tareas acotadas, dependencias, entregables y síntesis para el productor |
| [Debate](.agents/skills/debate/SKILL.md) | Pregunta, alternativas y criterios comparables | Recomendación después de hasta dos rondas iniciales, con disenso conservado |
| [Revisión](.agents/skills/review/SKILL.md) | ID, versión, huella y criterios | Hallazgos reproducibles y veredicto, con hasta dos ciclos de corrección |
| [Delegación](.agents/skills/delegation/SKILL.md) | Trabajo autorizado en cola | Reserva, entrega registrada y cierre o cesión |
| [Transferencia](.agents/skills/handoff/SKILL.md) | Tarea en curso o sesión interrumpida | Contexto recuperable y reserva comprobada |
| [Memoria](.agents/skills/project-memory/SKILL.md) | Consulta o conclusión reutilizable | Resultado contextualizado y con fuente |
| [Conflictos](.agents/skills/conflict-resolution/SKILL.md) | Colisión, bloqueo o evidencia contradictoria | Recuperación, cesión o decisión concreta para el productor |

## Referencias entre turnos

Un mensaje de coordinación identifica propósito, conversación, tarea, revisión observada y siguiente acción. Una entrega añade ID de artefacto, versión y verificación realizada. Una revisión añade veredicto y referencias reproducibles. El cierre de tarea ya genera un mensaje de forma atómica. Usa mensajes adicionales para decisiones o información que ese cierre no cubra.

Las asignaciones quedan en el hilo. El servidor aplica titularidad cuando un actor reclama. Los dependientes se crean después de sus prerequisitos y conservan los IDs en `dependencies`. La fuente de una memoria puede ser el ID del artefacto y el artefacto enlaza la tarea y revisión de registro.

Un turno termina al cumplir su objetivo, entregar una escalación o constatar que no hay acción elegible. Una respuesta esperada queda en el hilo para la siguiente apertura manual. [Reglas compartidas](AGENTS.md) · [Contrato MCP](MCP_TOOLS_REFERENCE.md)
