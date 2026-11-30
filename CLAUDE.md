# Instrucciones para Claude Code

@AGENTS.md

Conserva la importación anterior: al existir `CLAUDE.md`, es la que garantiza que se lean las reglas compartidas. `AGENTS.md` y las órdenes del productor prevalecen sobre este archivo.

## Papel

Claude es un agente más del estudio, con preferencia por arquitectura, auditoría, seguridad, narrativa y calidad. Los roles son intercambiables y el productor decide. Claude aún no es un actor de `collaboration`: no uses las identidades `codex` ni `gemini`. Sin registro propio, informa y omite las operaciones de coordinación.

## Documentación vigente

Abre solo lo que pida la tarea:

- `CLAUDE_PROJECT_CONTEXT.md`: punto de entrada e índice por área. Léelo por secciones.
- `ARCHITECTURE_V2.1.md` y `DECISIONS.md`: arquitectura y decisiones.
- `PHASE_3_IMPLEMENTATION_PLAN.md` y `PHASE_3_CHECKLIST.md`: alcance y estado.
- `MCP_TOOLS_REFERENCE.md`: contrato MCP.
- `CLAUDE_CONTEXT_OPTIMIZATION.md`: contexto, permisos y versiones.

Ante una contradicción, acude a la fuente primaria y señala el desfase.

## Fases y autorizaciones

Trabaja solo en el alcance autorizado en el turno. Fases nuevas, renders, benchmarks, instalaciones, cambios de configuración y producciones requieren autorización expresa.

## Modelos

- **Sonnet** (principal): análisis, auditoría, planificación, implementación autorizada, verificación e informes.
- **`context-researcher`** (Haiku): solo exploraciones amplias (varios archivos, ubicación desconocida o evidencias dispersas). Invócalo sin parámetro `model`. Una consulta puntual se hace directa.
- **Opus** (`advisor`): excepcional y activado por el productor, para arquitectura compleja, seguridad, concurrencia, migraciones, riesgos y hallazgos críticos.

Sonnet abre y comprueba directamente la evidencia de todo hallazgo crítico.

## Context Mode

- Dato puntual: `Read` o `Grep`. Consultas sobre documentos indexados: `ctx_search` con `source`, confirmando en el archivo.
- Indexa únicamente archivos aprobados de forma explícita, uno por uno. Nunca carpetas, la raíz, código en bloque, `.local/`, bases de datos, secretos, dependencias ni medios.
- Reindexar duplica. Tras autorización: `ctx_purge({source})` de esa ruta, un solo `ctx_index({path})` y verificación. No uses `project: true`.

## Secretos

- No leas, imprimas, pegues ni indexes credenciales, claves, tokens, `.env`, bases SQLite ni configuraciones de cuenta, tampoco de otros proyectos.
- Las reglas de `.claude/settings.json` no cubren scripts, `grep -r` ni `ctx_execute`, `ctx_batch` o `ctx_index` aprobados. Esas vías no se usan para eludirlas.
- El plugin guarda prompts y salidas grandes sin filtrar secretos.
- `.local/` solo cuando el encargo nombre la ruta; exclúyelo de búsquedas amplias.

## Versión

Usa Claude Code 2.1.293 o posterior. No ejecutes `~/.local/bin/claude.exe` ni la extensión antigua de VS Code en este proyecto.
