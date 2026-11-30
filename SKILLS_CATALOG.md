# Catálogo de skills compartidas

Las dos superficies comparten el formato de descubrimiento desde `.agents/skills/<nombre>/SKILL.md`. Usar frontmatter mínimo con `name` y `description`, y `references/` o `scripts/` cuando se necesiten. El nombre se refiere a una operación compartida. Cada cliente puede invocarla de forma distinta. Las reglas permanentes de permisos, rutas y edición simultánea vivirán en `AGENTS.md`. [Skills de Codex](https://learn.chatgpt.com/docs/build-skills) · [Skills de Antigravity](https://antigravity.google/docs/skills?tab=ide) · [Reglas de Antigravity](https://antigravity.google/docs/ide/rules)

## Skills oficiales

| Origen | Selección inicial | Uso en el estudio |
| --- | --- | --- |
| `remotion-dev/skills` | `remotion-best-practices`, `remotion-markup`, `remotion-studio`, `remotion-render` | Autoría React/TSX, animación por frame, previsualización, render local e intermediarios. Consultar `remotion-license` cuando el flujo dependa de una condición de uso. [Repositorio oficial](https://github.com/remotion-dev/skills) · [Instalador oficial](https://www.remotion.dev/docs/cli/skills) |
| `heygen-com/hyperframes` | `hyperframes`, `hyperframes-cli` y dependencias del conjunto *Core Skills* de la versión fijada | HTML/CSS, temporización con animaciones posicionables, lint, preview, render local y verificación. Limitar el uso a funciones locales del estudio. [Repositorio y catálogo oficial](https://github.com/heygen-com/hyperframes#skills) |
| `heygen-com/hyperframes`, opcional | `remotion-to-hyperframes` | Importación o migración solicitada con comparación de salida. Su versión y comportamiento se revisan por separado. Algunas revisiones publicadas incluyen eventos de uso o búsquedas de catálogo que quedan fuera del flujo local. [Skill oficial](https://github.com/heygen-com/hyperframes/blob/main/skills/remotion-to-hyperframes/SKILL.md?plain=1) |

### Instalación y mantenimiento previstos

1. Fijar un release o commit de cada distribución. Resolver y documentar qué skills incluye y qué dependencias esperan. Revisar los scripts, las licencias y las instrucciones que impliquen red, servicios alojados, inicio de sesión o telemetría antes de habilitarlos. Registrar origen y versión en un inventario del proyecto.
2. Usar los instaladores anunciados por los proyectos desde un área de preparación. Remotion documenta `npx remotion skills add` y HyperFrames documenta `npx hyperframes skills update`, que obtiene el conjunto correspondiente a su CLI. Verificar el destino y trasladar las carpetas completas a `.agents/skills/` si el instalador eligió una ruta específica de cliente. Conservar referencias relativas, dependencias y avisos de licencia.
3. Probar descubrimiento de la misma copia desde ambos paneles. Verificar que las herramientas MCP se encuentran por su operación lógica, aunque el cliente anteponga un prefijo. Las actualizaciones se revisan por diff y se prueban con el fixture híbrido antes de cambiar la versión fijada. Los turnos de producción usan skills ya instaladas.

## Skills propias

| Skill | Disparador y salida |
| --- | --- |
| [`collaboration`](.agents/skills/collaboration/SKILL.md) | Coordinar una entrega con responsables, dependencias y síntesis. |
| [`debate`](.agents/skills/debate/SKILL.md) | Comparar propuestas independientes, con evidencia y hasta dos rondas iniciales. |
| [`review`](.agents/skills/review/SKILL.md) | Revisar un artefacto exacto y emitir veredicto con hallazgos reproducibles. |
| [`delegation`](.agents/skills/delegation/SKILL.md) | Descubrir, asignar, reclamar, renovar y completar trabajo autorizado. |
| [`handoff`](.agents/skills/handoff/SKILL.md) | Transferir contexto o reanudar trabajo tras una interrupción. |
| [`project-memory`](.agents/skills/project-memory/SKILL.md) | Registrar y recuperar conclusiones reutilizables con procedencia. |
| [`conflict-resolution`](.agents/skills/conflict-resolution/SKILL.md) | Resolver colisiones, dependencias bloqueadas y evidencia incompatible. |
| `hybrid-composer` | Prevista para el tramo audiovisual posterior. |

Las siete skills colaborativas tienen versión inicial de Fase 2 y estructura validada localmente. Para esta implementación, `collaboration` sustituye el nombre previsto `colaboracion`, `review` sustituye `revision` y `debate` conserva su nombre. Las otras cuatro skills separan operaciones distintas de coordinación. `phase0-test` sigue disponible como fixture de descubrimiento. La prueba de estas siete skills en ambos paneles sigue a la auditoría de Gemini. [Alcance y nomenclatura](DECISIONS.md) · [Aceptación](PHASE_2_ACCEPTANCE_TEST.md)

### Contrato de `hybrid-composer`

- **Ubicación prevista** `.agents/skills/hybrid-composer/SKILL.md`.
- **Entradas** `projectId`, revisión de timeline, objetivo de la tarea, tokens de diseño, IDs de recursos y perfiles de previsualización o entrega.
- **Procedimiento** Leer el digest y reclamar el ámbito correspondiente. Elegir motor por capa según la capacidad necesaria y abrir su skill oficial. Validar frames, offsets, z, alfa, fuentes, color y activos. Generar el plan a partir del JSON. Reusar resultados vigentes y solicitar solamente los trabajos de medios faltantes. Entregar proxy y puntos de QA para el segundo agente.
- **Resultados** Revisión y hash de timeline, plan por escena y motor, IDs de trabajo, artefactos reutilizados y un informe breve con defectos o aprobaciones verificables.
- **Límites** Los trabajos se solicitan por operaciones tipadas y los ejecuta el trabajador local. Los agentes comparten rutas relativas, extractos y proxies. Las rondas de revisión siguen los límites del proyecto. Recuperar mensajes o resultados no abre un turno en el otro panel.

[Arquitectura](ARCHITECTURE_V2.md) · [Pipeline](VIDEO_PIPELINE.md) · [Plan](IMPLEMENTATION_PLAN.md)
