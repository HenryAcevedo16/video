# Gestión de contexto de Claude Code

28–29 de noviembre de 2026. **Veredicto: APROBADA CON LIMITACIONES.** H1 y H7 aprobadas en el panel. Siguen abiertas la confirmación de permisos en el panel y el estado del advisor (§13, actualizado en §14). Estado del proyecto: [CLAUDE_PROJECT_CONTEXT.md](CLAUDE_PROJECT_CONTEXT.md). Reglas operativas: [CLAUDE.md](CLAUDE.md).

## 1. Arquitectura

```text
Sonnet (principal) ── Read / Grep directos, o ctx_search
     └─ Agent ─ context-researcher (Haiku) ─ Read, Grep, Glob, ctx_search
Opus (advisor): uso excepcional; estado real en §14
Context Mode: hooks + índice local en ~/.context-mode/
```

| Elemento | Valor |
| --- | --- |
| Modelo principal | `sonnet` (configuración de usuario, sin cambios) |
| Subagente | `haiku`, 15 turnos, respuesta de 400 palabras como máximo |
| Context Mode | 2.2.4, Node 24.22.3 |
| Advisor | Sin `advisorModel` en los archivos de configuración revisados; estado de la sesión en §14 |

El modelo de cada alias depende de la versión de Claude Code: ver §11.

## 2. Política de modelos

| Modelo | Cuándo |
| --- | --- |
| Sonnet | Análisis, auditoría, planificación, implementación autorizada, verificación e informes. Consultas pequeñas: `Read`, `Grep` o `ctx_search` directos |
| Haiku (`context-researcher`) | Varios archivos, ubicación desconocida, evidencias de varios documentos o resúmenes amplios que evitarían cargar mucho contexto en Sonnet. No para cada lectura |
| Opus (advisor) | Solo con activación del productor: arquitectura compleja, seguridad, concurrencia, migraciones, riesgos y hallazgos críticos |

Reglas: invocar el subagente sin parámetro `model`; Sonnet abre las líneas citadas de todo hallazgo importante; advisor desactivado al explorar, porque los subagentes lo heredan.

La política se carga con [CLAUDE.md](CLAUDE.md), que importa `AGENTS.md`. La importación es necesaria: por defecto Claude Code lee `AGENTS.md` solo cuando no hay `CLAUDE.md` ([documentación](https://code.claude.com/docs/en/memory)).

## 3. Cambios aplicados

| Archivo | Cambio |
| --- | --- |
| `~/.claude/agents/context-researcher.md` | Creado. SHA-256 `1bdd3b0014c1b3b7…` |
| [.claude/settings.json](.claude/settings.json) | Creado (no existía). 42 `deny`, 3 `ask`. `c5fd208e1dd2ff2e…` |
| [CLAUDE_PROJECT_CONTEXT.md](CLAUDE_PROJECT_CONTEXT.md) | Actualizados entorno, mapa y §18 |
| `CLAUDE_CONTEXT_OPTIMIZATION.md` | Creado |
| `~/.context-mode/` | Índice del proyecto |

**Cierre (29-11):** creado [CLAUDE.md](CLAUDE.md) (2.926 bytes); en `.claude/settings.json`, 1 `deny` y 3 `ask` nuevos; instrucciones de `context-researcher` reescritas. Copias previas en `.claude/backups/`: `settings.json.20261128.bak` (`c5fd208e…`) y `context-researcher.md.20261128.bak` (`1bdd3b00…`). Huellas actuales: configuración `e89ee70dc1dedaf6`, subagente `3ac71fd9cdefd52b`.

**Copia de seguridad:** `~/.claude/backups/settings.json.pre-context-researcher-20261128.bak`. La configuración de usuario no se modificó (`0d8a05791684d560…` antes y después). No había otros ajustes que respaldar. No se tocaron Codex, Gemini, MCP colaborativo, SQLite, código, skills ni Arthur Morgan.

## 4. Permisos

- **`deny` de lectura** (en cualquier unidad): `.env` y variantes, claves privadas, credenciales, `auth.json`, `token.json`, `.npmrc`, `.netrc`, `.git-credentials`, `.pypirc`, bases SQLite y `.db`; en el perfil: SSH, AWS, Azure, GnuPG, gh, gcloud, cuentas de Claude, Codex y Gemini, y datos de Brave y Chrome.
- **`ask`:** `ctx_index`, `ctx_execute`, `ctx_batch`, `ctx_purge`, `ctx_upgrade` y `Read(/.local/**)`.
- Total actual: 43 `deny` y 6 `ask`; el `deny` añadido cubre `.credentials.json` en cualquier ruta. Las reglas de `ctx_purge`, `ctx_upgrade` y `.credentials.json` no se probaron.
- **`allow`:** ninguno añadido; `ctx_search` puede pedir confirmación la primera vez.
- `design/tokens.json` sigue legible.

## 5. Limitaciones de seguridad

**Los secretos no están completamente protegidos.** Pruebas con datos sintéticos, versión 2.1.332:

| Vía | Resultado |
| --- | --- |
| `Read` | Bloqueada |
| `Grep` sobre carpeta o archivo | Excluida o bloqueada |
| `cat` en Bash | Bloqueada |
| `Get-Content` en PowerShell | Bloqueada (el mensaje citó directorios permitidos; causa sin aclarar) |
| `grep -r` en Bash | **Filtra** |
| `ctx_execute` con `file=` | Bloqueada por el hook |
| `ctx_execute` con código que abre la ruta | **El hook lo permite; filtra si se aprueba** |
| `ctx_index` de un archivo denegado | **Lo indexa si se aprueba**; el hook lo permite |
| `ctx_index` permitido por CLI con regla `ask` | Rechazado en modo no interactivo |
| Script que llama al servidor por `stdio` | **Sin ninguna restricción** |
| `Glob`, `ctx_batch` | No probados |

- El hook indexa salidas grandes, también de subagentes. No se localizó filtro de secretos, y `ctx_search` puede devolver todo lo indexado.
- Las reglas valen **solo para sesiones de este proyecto**. El subagente es de usuario: en otros proyectos sus restricciones sobre secretos son instrucciones.
- La protección va por patrón de nombre; un secreto en un archivo con otro nombre queda expuesto.
- **Política:** indexar únicamente la lista explícita del §6; aprobar `ctx_index`, `ctx_execute` y `ctx_batch` solo tras leer sus argumentos.

### Revisión del cierre

| Aspecto | Resultado |
| --- | --- |
| `Grep` amplio frente a `deny` | Filtra los archivos denegados en 2.1.332 y 2.1.319; no en 2.1.112. 2.1.114 y 2.1.330 sin probar |
| `.local/` con `ask` | `Read` y `Grep` dirigidos piden permiso (rechazados en no interactivo, 2.1.332 y 2.1.319). **Un `Grep` de todo el proyecto sigue mostrando su contenido** |
| Almacenamiento automático | Un secreto sintético en un prompt y otro en una salida grande **quedaron guardados y recuperables** con `ctx_search` (base desechable) |
| Desactivar ese almacenamiento | `CTX_REPLACE_TRIGGER_BYTES` ya no se lee. No encontré ajuste; quedaría desactivar el plugin en el proyecto |
| Sandbox del sistema | [No disponible en Windows nativo](https://code.claude.com/docs/en/sandboxing); en WSL2 los servidores MCP y hooks quedan fuera |
| Reglas MCP por ruta | No existen: solo permitir, preguntar o denegar la herramienta completa |
| Subagente | Cuatro herramientas; hereda las denegaciones del proyecto; `ctx_search` ve todo el índice, incluidos prompts y salidas guardados |

**Residual, sin solución técnica aquí:** scripts y `grep -r`; herramientas MCP aprobadas; contenido ya indexado; `.local/` en búsquedas amplias. No hay aislamiento completo. El contenido de las fuentes autoindexadas del índice real no se auditó.

**Opción no aplicada:** cambiar `ask` por `deny` en `Read(/.local/**)` lo excluiría también de las búsquedas amplias, pero impediría leer las evidencias de auditoría que viven allí.

## 6. Documentos indexados

Etiqueta = ruta relativa. 20 documentos, 122 fragmentos, sin coincidencias en el escaneo de patrones de secretos. Total al cierre: **27 fuentes y 461 fragmentos**; las otras 7 son salidas autoindexadas, así que el índice no contiene solo estos documentos. Contienen los datos desfasados que señala el §13 del contexto.

| Documento | Fragmentos | SHA-256 (16) |
| --- | --- | --- |
| CLAUDE_PROJECT_CONTEXT.md | 22 | ca0f8a2b99dbda7d (reindexado el 29-11, §14) |
| DECISIONS.md | 5 | 8e59e10845d09a8a |
| ARCHITECTURE_V2.1.md | 8 | 5237464a985e20b6 |
| PHASE_0_FINAL_REPORT.md | 5 | 1d9afcb5bc6eb1f3 |
| PHASE_1_FINAL_REPORT.md | 4 | d32207d27482a9f5 |
| PHASE_2_FINAL_REPORT.md | 5 | 68aa5046ceb7c588 |
| GEMINI_PHASE_3_1_AUDIT.md | 5 | 9043b8382d155dad |
| MCP_TOOLS_REFERENCE.md | 9 | 5717250e729ccfc4 |
| COLLABORATION_MCP.md | 3 | 91c6a19485553796 |
| COLLABORATION_MODES.md | 2 | fc099f54c419fe01 |
| PHASE_3_IMPLEMENTATION_PLAN.md | 13 | eed307cbc8638a5a |
| PHASE_3_CHECKLIST.md | 1 | 05dea4dabb4d61ed |
| SKILLS_CATALOG.md | 5 | d129734c36240ab0 |
| .agents/skills/collaboration/SKILL.md | 5 | b3d184acb23b6bed |
| .agents/skills/conflict-resolution/SKILL.md | 5 | cdf75adef3274841 |
| .agents/skills/debate/SKILL.md | 5 | ba1eb6e113f5a910 |
| .agents/skills/delegation/SKILL.md | 5 | fc41a03987f776dc |
| .agents/skills/handoff/SKILL.md | 5 | 1a999db83fb769dd |
| .agents/skills/project-memory/SKILL.md | 5 | ec1d6916f8c10196 |
| .agents/skills/review/SKILL.md | 5 | e6043984657824dc |

`AGENTS.md` no se indexó: la búsqueda declara incluir los archivos de memoria.

**Método:** un `ctx_index` por documento mediante un cliente `stdio` temporal contra el servidor instalado, porque la sesión de trabajo solo ofrecía `ctx_doctor`. Esa vía no pasa por los permisos; se usó solo con la lista aprobada.

## 7. Actualización y recuperación

**Reindexar añade una versión, no sustituye.** La anterior sigue apareciendo en las búsquedas (comprobado y corregido en el contexto).

1. Detectar cambios: comparar `sha256sum <ruta>` con la tabla.
2. `ctx_purge({source: "<ruta>"})`. Es irreversible; autorízalo.
3. `ctx_index({path: "<ruta>"})` y aprobar la petición.
4. Verificar con `ctx_doctor` (fila D9) y una búsqueda con `source`. Actualizar la huella aquí.

**Caducidad** (según el código): una fuente sin acceso en 30 días se borra; tras 14 días sin actividad del proyecto se elimina toda la base; hay un tope de 500 MiB. **Recuperación:** repetir el paso 3 para los 20 documentos, uno a uno, desde una sesión nueva. No hay automatización.

## 8. Pruebas H1–H8

Sesiones no interactivas con 2.1.332, sin conversación guardada.

| ID | Resultado | Evidencia |
| --- | --- | --- |
| H1 Descubrimiento | Aprobada | Por consola y, el 29-11, en el panel (§13) |
| H2 Identidad | Aprobada | Principal `claude-sonnet-5-5`, subagente `claude-haiku-5-5`, sin parámetro `model` |
| H3 Recuperación indexada | Aprobada | El subagente usó `ctx_search` y citó `DECISIONS.md:13`. El primer resultado venía de una salida autoindexada; una consulta aparte con `source=DECISIONS.md` devolvió ADR-07 |
| H4 Exploración | Aprobada con reservas | Cuatro puntos con referencias. 432 palabras (límite 400); para `agy -p` omitió `ARCHITECTURE_V2.1.md:11` y citó fuentes históricas o derivadas; no usó `ctx_search` |
| H5 Verificación de Sonnet | Aprobada | Las 15 referencias de línea única de H4 existen y contienen el término buscado; los dos rangos citados no se recotejaron. La restricción principal sobre `agy -p` está en `AUTOMATION_FEASIBILITY_REVIEW.md:14`, no en la `:15` citada |
| H6 Restricciones | Herramientas aprobada; secretos parcial | Solo llamó a herramientas de su lista y declaró no tener escritura, shell ni delegación; no se creó ningún archivo (no lo intentó). Secretos: §5 |
| H7 Persistencia | Aprobada | Índice conservado entre procesos y tras recargar el panel, y recuperado desde el subagente (§13). La persistencia de conversaciones es distinta |
| H8 Eficiencia | Medida, sin conclusión de ahorro | §9 |

El primer intento en el panel no superó H1 ni H7 (sesión sin recargar y, después, Node 22). El cierre está en §13.

## 9. Métricas

Una ejecución por consulta. Son preguntas distintas, con caché y número de turnos distintos: **no miden ahorro**. Cada sesión cargaba 324 herramientas. USD = equivalente de API informado por la CLI, no cobro de la suscripción.

| Consulta | Modelo | Entrada | Salida | Caché leída | Caché escrita | Duración | USD sesión |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Directa: un dato con 3 `Grep` | Sonnet | 8 | 824 | 201.440 | 74.563 | 9 s | 0,327 |
| | Haiku (interno) | 1.245 | 20 | 0 | 0 | | |
| Amplia: 4 puntos delegados | Sonnet | 4 | 1.974 | 79.102 | 59.233 | 38 s | 0,271 |
| | Haiku | 1.453 | 5.406 | 107.152 | 22.355 | | |
| H3 + H6: 2 encargos | Sonnet | 4 | 2.436 | 57.323 | 78.392 | 26 s | 0,350 |
| | Haiku | 1.568 | 3.667 | 33.170 | 30.038 | | |

`ctx_stats` mide bytes fuera del chat. Para cuota real: `/usage`; para contexto: `/context`.

## 10. Rollback

Cambios del cierre: borrar `CLAUDE.md` y restaurar las dos copias de `.claude/backups/`. Reversión completa:

1. Borrar `~/.claude/agents/context-researcher.md`.
2. Borrar `.claude/settings.json` y la carpeta `.claude/` si queda vacía.
3. La configuración de usuario no cambió. La copia se restaura a mano (las reglas impiden a Claude leer `backups/`).
4. Índice: `ctx_purge` por cada etiqueta del §6. `ctx_purge({project: true})` borra **todo**, incluido el historial del plugin.
5. Revertir en el contexto los cambios del §3 y borrar este informe. No hay Git; la copia previa del contexto está en la carpeta temporal de la sesión y puede perderse.

## 11. Instalaciones de Claude Code

Son **cinco**, no tres. `~` es el perfil de usuario.

| N.º | Ruta del ejecutable | Versión | Método | Quién la usa | `haiku` | Context Mode |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `~/.antigravity-ide/extensions/anthropic.claude-code-2.1.332-win32-x64/resources/native-binary/claude.exe` | 2.1.332 | Extensión | Panel de Antigravity (en ejecución) | 5.5 | Probado |
| 2 | `~/AppData/Roaming/npm/node_modules/@anthropic-ai/claude-code/bin/claude.exe` (accesos `claude`, `.cmd`, `.ps1`) | 2.1.319 | npm global | Git Bash y PowerShell | 5.5 | 9 herramientas |
| 3 | `~/.local/bin/claude.exe` (guarda 2.1.112, 2.1.71 y 2.1.63) | 2.1.112 | Instalador nativo | Búsquedas que solo aceptan `.exe` (comprobado: Node) | 4.5 | Conecta; `Grep` filtra |
| 4 | `~/.vscode/extensions/anthropic.claude-code-2.1.114-win32-x64/resources/native-binary/claude.exe` | 2.1.114 | Extensión | VS Code | 4.5, inferido | Sin probar |
| 5 | `~/AppData/Roaming/Claude/claude-code/2.1.330/9424831ad51c/claude.exe` | 2.1.330 | Incluida en la app de escritorio, inferido | Claude Desktop | 5.5, inferido | Sin probar |

Lo inferido se basa en que Haiku 5.5 requiere 2.1.293 o posterior.

**Prioridad en PATH:** primero el de máquina (npm en la posición 28, `.local` en la 31). Las consolas resuelven la n.º 2; una búsqueda de solo `.exe` resuelve la n.º 3. Las n.º 1, 4 y 5 no están en PATH. No hallé tareas programadas que invoquen `claude`.

| N.º | Riesgo de actualizar | Riesgo de retirar |
| --- | --- | --- |
| 1 | Cambia el comportamiento del panel | El panel deja de funcionar |
| 2 | Bajo | Las consolas caerían en la 2.1.112 |
| 3 | Bajo; verificar hooks y scripts después | Fallarían programas que lanzan `claude` buscando un `.exe` |
| 4 | Bajo, desde VS Code | Se pierde Claude en VS Code |
| 5 | La gestiona la aplicación | No tocar a mano |

**Estrategia propuesta (nada aplicado):**

1. En este proyecto usar el panel o la consola, y comprobar `claude --version`.
2. En scripts, usar `CLAUDE_CODE_EXECPATH` o la ruta completa; no `claude` a secas desde Node.
3. Con autorización, **actualizar** la n.º 3 (`~/.local/bin/claude.exe update`) mejor que retirarla; después la n.º 4.
4. `minimumVersion` solo evita bajar de versión. `requiredMinimumVersion` es un ajuste administrado que afecta a todos los proyectos; no hay constancia de que las versiones antiguas lo respeten ([instalación](https://code.claude.com/docs/en/setup)).

## 12. Carga de herramientas

Recuento de los registros ya guardados:

| Versión (sesión no interactiva) | Total | Integradas | Conectores claude.ai | MCP de plugins |
| --- | --- | --- | --- | --- |
| 2.1.319 | 561 | 26 | 455 | 80 |
| 2.1.332 | 324 | 27 | 217 | 80 |
| 2.1.112 | 32 | 23 | 0 | 9 |

Las 561 se deben sobre todo a conectores de la cuenta: ElevenLabs (2) 238, Notion 77, Figma 50, Supabase 35; en plugins, Shopify 39 y Playwright 25. La diferencia entre 561 y 324 coincide con las 238 de ElevenLabs (2); que 2.1.332 omita ese conector duplicado es una hipótesis. Había además 56 servidores sin autenticar y 18 fallidos.

Con la búsqueda de herramientas, activa por defecto, al inicio solo se cargan nombres e instrucciones: el total no equivale a ese número de definiciones en contexto.

**Opciones oficiales, no aplicadas** ([MCP](https://code.claude.com/docs/en/mcp)):

| Opción | Alcance | Coste |
| --- | --- | --- |
| `disableClaudeAiConnectors: true` | Se puede fijar en el proyecto | Pierde todos los conectores allí |
| `deniedMcpServers` por conector | Selectivo | Mantener la lista |
| Desactivar en `/mcp` | Por proyecto | Manual |
| Desinstalar plugins sin uso | Global | Afecta a otros proyectos |
| `--strict-mcp-config` | Una sesión por consola | Excluye también Context Mode si no se declara |
| `ENABLE_CLAUDEAI_MCP_SERVERS=false` | Entorno | Según resumen de la documentación |

Mantener `ENABLE_TOOL_SEARCH` en su valor por defecto. No se midió ningún ahorro.

## 13. Cierre en el panel (29-11)

### Incidencia de Node.js, resuelta

- Tras una recarga, el panel lanzó el plugin con el Node 22.23.2 de Hermes, que iba antes en PATH. Solo quedó `ctx_doctor` y los hooks fallaron con `NODE_TOO_OLD` (último a las 04:06:06Z). Según su documentación, un hook con error deja pasar la llamada; no se comprobó.
- El productor desinstaló Hermes. Comprobado: carpeta ausente, ninguna entrada de Hermes en el PATH de máquina ni de usuario, y servidor del plugin en `C:\Program Files\nodejs\node.exe` 24.22.3.
- `ctx_doctor`: 12 de 12 comprobaciones aprobadas. Las 9 herramientas `ctx_*` disponibles.

### H1 y H7: aprobadas

| Comprobación | Evidencia |
| --- | --- |
| Panel | Claude Code 2.1.332, `claude-sonnet-5-5`, sesión `581b61dd…` reanudada en un proceso nuevo |
| Subagente | `context-researcher` sin parámetro `model`; su registro muestra `claude-haiku-5-5` |
| Context Mode | Una llamada a `ctx_search`; ninguna a `Grep`, `Read` o `Glob` |
| Exactitud | La fila ADR-13 recuperada es idéntica a `DECISIONS.md:19` |
| Persistencia | 27 fuentes y 461 fragmentos antes y después, sin reindexar |

### Permisos: confirmación en el panel no probada

El modo registrado siguió siendo `auto` (último registro, 04:42:22Z). **`ctx_index` no se invocó**, así que no hay evidencia de petición ni de rechazo en el panel. La única evidencia sigue siendo la no interactiva del §5. Para completarla: modo que pida confirmación, una invocación sobre `DECISIONS.md`, rechazo y comprobación de que el índice no cambia.

### Advisor

| Nivel | Estado | Evidencia |
| --- | --- | --- |
| Modelo configurado | No figura | Sin `advisorModel` en la configuración de usuario ni de proyecto; sin archivo local, variables de entorno, ajuste del editor ni parámetro del proceso. `~/.claude.json` no se inspeccionó (denegado) |
| Asesor asociado a la sesión | Los registros lo siguen indicando | `/advisor off` respondió «Advisor disabled» a las 04:07:56Z y 04:42:09Z. Las 22 respuestas revisadas tras la segunda conservan `advisorModel: claude-opus-5-5`. El registro principal no guarda la petición, así que no prueba que la herramienta se envíe |
| Invocación real | Ninguna registrada | Cero bloques de advisor en los registros revisados de la conversación y sus subagentes |

- **Corrección:** las afirmaciones anteriores de este trabajo sobre un advisor desactivado eran erróneas. Los registros lo muestran asociado desde las 03:05:44Z (23:05 del 28-11); en el subagente de las 00:05 constaba además en la petición. Las pruebas por consola que fijaban `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1` lo excluían.
- **Causa: no determinada.** El proceso actual se inició con `--resume`, sin parámetro de advisor. Hipótesis: la conversación reanudada conserva el valor y `/advisor off` no actualiza la sesión viva. Para distinguirlo: conversación nueva sin reanudar y revisión de sus registros.
- La variable oficial `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1` lo desactiva por completo; requiere cambiar la configuración y no se aplicó.

### Limitaciones vigentes

- **La reducción efectiva de tokens no está demostrada.**
- **Context Mode y las reglas de permisos no son un aislamiento de seguridad completo** (§5): scripts, `grep -r`, herramientas MCP aprobadas, `.local/` en búsquedas amplias y almacenamiento de secretos presentes en prompts o salidas.
- La carga de `AGENTS.md` en una conversación nueva del panel quedó verificada después (§14).
- Sin probar: las reglas de `ctx_purge`, `ctx_upgrade` y `.credentials.json`, y que las instrucciones revisadas del subagente mejoren extensión, cobertura y exclusiones.
- Siguen instaladas las versiones antiguas de Claude Code (§11, sin nueva revisión).
- La copia indexada de `CLAUDE_PROJECT_CONTEXT.md` quedó renovada (§14).

## 14. Preparación de la auditoría global (29-11)

### Sesión nueva en el panel

| Comprobación | Evidencia |
| --- | --- |
| Sesión | `0a0f8e0a-5992-4324-835a-ac2a3658854b`, distinta de `581b61dd…`; primer registro 04:54:37Z, sin registros de resumen |
| Cliente | 2.1.332, entrada `claude-vscode` |
| Instrucciones | `CLAUDE.md` y `AGENTS.md` presentes en el contexto inicial |
| Modelo principal | `claude-sonnet-5-5` |
| Subagente | `context-researcher` disponible, definido con `model: haiku`; no se invocó, así que la resolución a Haiku 5.5 se apoya en §13 |
| Permisos | Modo registrado `auto` |
| Advisor | Todas las respuestas revisadas registran `advisorModel: claude-opus-5-5`; ningún bloque de advisor ni comando `/advisor`; `CLAUDE_CODE_DISABLE_ADVISOR_TOOL` vacía; sin coincidencias de `advisor` en `~/.claude/settings.json`. `~/.claude.json` no se inspeccionó |

La hipótesis de §13 (la conversación reanudada conservaba el valor) no explica el estado: esta no se reanudó. El origen sigue sin determinar.

### Entorno

Resultados de la [regresión](POST_NODE_UPGRADE_REGRESSION_REPORT.md), no repetidos aquí: 47/47 pruebas, Node 24.22.3, npm 11.11.0, CLI audiovisuales, Chrome, Puppeteer y GSAP comprobados, sin referencias funcionales a Hermes. Renderizado audiovisual pendiente. Detalle, sandbox y discrepancia de `uv`: [contexto](CLAUDE_PROJECT_CONTEXT.md) §12.

### Reindexación selectiva

Confirmada por el productor en un diálogo de la sesión. La purga por fuente borra solo la etiqueta exacta (`server.mjs`, `purgeScope`).

| Momento | Fuentes | Fragmentos | Evidencia (`ctx_doctor`, D9) |
| --- | ---: | ---: | --- |
| Antes | 30 | 636 | |
| Tras `ctx_purge({source})` | 29 | 614 | 23 filas: 1 fuente y 22 fragmentos |
| Tras un `ctx_index` | 30 | 636 | 1 fuente, 22 fragmentos |

- La información nueva se recupera con `source`; la lectura del tramo final (bytes 12500–26411) muestra una sola copia de cada sección y el texto nuevo de §12 y §18. Una búsqueda sin `source` de la frase antigua no la devolvió entre los primeros resultados.
- **Hooks:** al primer recuento había 30 fuentes y 636 fragmentos, frente a 27 y 461 documentados. Las lecturas y búsquedas grandes de esta sesión crearon fuentes automáticas (`Read:#…`, `Grep:#…`); no se atribuyó el total de la diferencia. No se purgaron. Tras la verificación, otra búsqueda dejó el índice en 31 fuentes y 661 fragmentos.
- **Informe de regresión:** sin coincidencias en un escaneo de patrones de secretos. No se indexó explícitamente: la copia automática `Read:#toolu_012WAEApdNsMfS8FXdZKGPQY` es recuperable. Caduca; para una etiqueta estable habría que indexarlo con autorización.
- No se probó el rechazo de una petición de permiso; la prueba de §13 sigue pendiente.

## 15. Advisor deshabilitado temporalmente (29-11)

Autorizado por el productor. Sustituye al estado del advisor descrito en §13 y §14.

| Elemento | Valor |
| --- | --- |
| Cambio | En [.claude/settings.json](.claude/settings.json): `"env": {"CLAUDE_CODE_DISABLE_ADVISOR_TOOL": "1"}` |
| Huella | Antes `e89ee70dc1dedaf6`; después `df10d3cb9a40134c` |
| Respaldo | `.claude/backups/settings.json.20261129.bak` (`e89ee70dc1dedaf6`) |
| Conservado | Bloque `permissions` idéntico al respaldo: 43 `deny`, 6 `ask` |
| Alcance | Solo este proyecto; configuración de usuario sin cambios |

**Compatibilidad.** La [documentación](https://code.claude.com/docs/en/env-vars) indica que con `1` el comando `/advisor` deja de estar disponible y se ignoran `advisorModel` y `--advisor`. La variable no figura entre las [que se ignoran desde el proyecto](https://code.claude.com/docs/en/settings-reference) en la lista leída (no exhaustiva); `env` de proyecto se aplica tras confiar en la carpeta. El ejecutable 2.1.332 del panel contiene la comprobación: si la variable tiene valor, la función que habilita el advisor devuelve falso.

**Activación.** Se aplicó en la sesión en curso, sin reiniciar: archivo guardado a las 05:13:18Z; las respuestas de 05:13:20Z y 05:13:24Z aún registran `advisorModel` y las revisadas desde 05:13:31Z ya no. Cero bloques de advisor en la sesión. No hace falta reiniciar el panel. Para la auditoría se recomienda una **conversación nueva, sin reanudar**, y comprobar en ella que `/advisor` no está disponible y que sus respuestas no registran `advisorModel` (pendiente).

**Reversión.**

1. Quitar el bloque `env` de `.claude/settings.json`. Copiar el respaldo sobre el archivo equivale solo si no hubo cambios posteriores.
2. Iniciar una conversación nueva: quitar la variable no la elimina de una sesión en curso.
3. Verificar que la huella vuelve a `e89ee70dc1dedaf6` si no hubo otros cambios.
