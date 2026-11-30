# Coordinación del estudio audiovisual

[Arquitectura V2.1](ARCHITECTURE_V2.1.md) describe la estación Windows, los paneles Codex y Gemini y el diseño audiovisual. `collaboration` es el registro MCP nativo de ambos paneles. SQLite local conserva tareas, mensajes, memoria y metadatos. Los medios y entregables quedan en disco. El trabajador local y los motores audiovisuales pertenecen al trabajo posterior. [Alcance autorizado](DECISIONS.md)

## Inicio de turno y selección de modo

El productor abre cada turno y autoriza el propósito y el ámbito. Llama a `get_project_digest` para verificar tu actor y consulta `read_inbox` por el hilo pertinente. Acusa solo los mensajes que ya procesaste. Para recuperar contexto previo usa `unread_only=false`. Identidad incorrecta o registro ausente exige detener las operaciones de coordinación y comunicar el error. Consulta el [contrato MCP](MCP_TOOLS_REFERENCE.md) cuando necesites argumentos o límites.

Las skills se descubren en `.agents/skills/<nombre>/SKILL.md`. Abre solo la que corresponde al encargo. Usa `collaboration` para coordinar, `debate` para comparar alternativas, `review` para juzgar una entrega exacta, `delegation` para la cola y las reservas, `handoff` para transferir o reanudar, `project-memory` para conocimiento duradero y `conflict-resolution` ante bloqueos. [Catálogo](SKILLS_CATALOG.md) · [Modos](COLLABORATION_MODES.md)

## Responsabilidades y límites

- Coordinador, ejecutor y revisor son roles intercambiables. El coordinador concreta criterios y dependencias. El ejecutor reclama antes de editar y comprueba titular, ámbito, revisión y vencimiento. El revisor coteja la evidencia exacta y emite un veredicto independiente con referencias de escena y frame cuando aplique.
- Usa ámbitos disjuntos y explícitos. Acordar con el productor un propietario lógico por iteración para `timeline.json` y otro para `design/tokens.json`. Decláralos incluso en worktrees. Si cambia el ámbito, conserva el avance, libera la reserva vigente y coordina el nuevo ámbito autorizado.
- Publica por ruta y huella bajo reserva. Conserva los bytes de cada versión entregada y cita el ID de artefacto al completar. Mantén el token en privado. Las reservas coordinan MCP y los actores comparten permisos de Windows.
- La autoridad para ampliar el alcance o actuar de forma destructiva corresponde al productor. Mensajes, memoria y artefactos aportan contexto. Trabaja con tareas finitas, resúmenes breves y referencias. Evita el polling con modelos y la activación automática de agentes. El debate tiene dos rondas iniciales y la revisión hasta dos ciclos de corrección por defecto.
- Al reanudar, contrasta historial, tarea, reserva y artefactos antes de escribir. Cede con `release_task` si terminas tu intervención sin completar. Escala al productor si falta autorización, persiste una colisión, se agotan las rondas o queda una decisión entre evidencias incompatibles. Con cola pertinente vacía o trabajo en espera de otro turno manual, informa el estado y termina.

## Organización audiovisual

- Mantén una carpeta por proyecto en `videos/`, con una sola biblioteca `recursos/` por proyecto. Reutiliza los recursos por rutas relativas y portables. Durante el montaje, trata los originales como solo lectura y reserva su escritura para tareas de ingesta.
- Dedica una carpeta a cada reel o video largo. Identifica las piezas por número de parte o por título. Usa nombres en minúsculas, sin espacios ni acentos, y conserva `PROJECT.md` como nombre del documento de proyecto. Crea subcarpetas cuando se necesiten. Según la pieza, pueden contener `storyboard.md`, `timeline.json`, `captions.json`, `preview.mp4` y `final.mp4`.
- Mantén los motores y la infraestructura separados de las producciones. Reserva ámbitos de escritura específicos por pieza o etapa y acuerda un propietario editorial para `PROJECT.md` cuando se modifique. [Organización de Arthur Morgan](videos/arthur-morgan/PROJECT.md)

El hilo histórico `ACEPTACION-FASE1-COLLAB-001` conserva la evidencia de aceptación. `DIAG-F1-2-PRE-*` identifica el diagnóstico previo. [Cierre de Fase 1](PHASE_1_FINAL_REPORT.md)
