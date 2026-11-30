# Auditoría global · Bloque D: integración de Claude Code

**29 de noviembre de 2026** · Auditor: Claude Code (`claude-sonnet-5-5`), sin registro como actor MCP · Encargo: [ENCARGO_BLOQUE_D.md](ENCARGO_BLOQUE_D.md), SHA-256 (12) `d8290452bc00`

Auditoría estática. No se integró nada, no se aplicó ninguna corrección y no se ejecutaron pruebas. Claude audita aquí su propia integración: las conclusiones necesitan verificación independiente de Gemini antes de actuar.

**Etiquetas:** `[A]` evidencia actual comprobada en esta sesión · `[H]` evidencia histórica documentada · `[I]` inferencia · `[P]` propuesta no aprobada.

## 1. Resumen ejecutivo

**Veredicto global: REQUIERE CORRECCIONES.** La arquitectura (Python MCP `stdio`, SQLite WAL y raíz compartida) puede conservarse. Claude **no puede** conectarse hoy como actor: el código y el schema admiten solo `codex` y `gemini`.

13 hallazgos nuevos: **0 críticos, 3 altos, 5 medios, 4 bajos, 1 informativo**. Por prioridad: 8 P0, 1 P1, 3 P2, 1 P3. Se suman a los 64 de A/B/C, sin repetirlos.

Lo más relevante:

1. La sesión de Claude carga conectores capaces de escribir, publicar o gastar créditos, y complementos que inyectan órdenes. El MCP de colaboración añadiría un canal de texto escrito por otros agentes (D-001).
2. Los permisos del proyecto solo restringen lecturas y cinco herramientas de Context Mode. La consola permite actuar como cualquier actor o escribir la base (D-002).
3. «Un proceso, un actor» no equivale a «una sesión de Claude»: subagentes, varias sesiones y cinco instalaciones compartirían `actor=claude` (D-003).
4. El almacenamiento automático puede comprometer el token de reserva y el sellado de debates (D-004).
5. A los P0 de A/B hay que añadir el diseño completo de la migración 004, un procedimiento de reversión y registrar el servidor **al final** (D-005 a D-008).

| Dimensión | Veredicto |
| --- | --- |
| Cliente | **APROBADO CON LIMITACIONES** |
| MCP | **REQUIERE CORRECCIONES** |
| Skills | **REQUIERE CORRECCIONES** |
| Seguridad | **REQUIERE CORRECCIONES** |
| Aceptación de tres agentes | **BLOQUEADO** |
| Automatización | **BLOQUEADO** |
| Global | **REQUIERE CORRECCIONES** |

## 2. Alcance, condiciones de inicio y método

### Precondiciones verificadas

| Condición | Resultado | Evidencia `[A]` |
| --- | --- | --- |
| Conversación nueva | Cumple | `ctx_resume` solo mostraba el encargo actual; registros de la sesión `0cb4100a…` desde 12:55:52Z, sin resúmenes ni reanudación observada |
| D1–D12 recibidas | Cumple | Encargo, líneas 12–35 |
| Marcador final | Cumple | `FIN DEL ENCARGO — BLOQUE D COMPLETO.`, línea 46 |
| Sonnet 5.5 | Cumple | Todas las respuestas contabilizadas del hilo principal: `claude-sonnet-5-5` |
| Haiku 5.5 | Cumple | Cuatro subagentes `context-researcher`, sin parámetro `model`; sus registros muestran `claude-haiku-5-5` |
| Advisor deshabilitado | Cumple | Variable `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1`; 0 registros con `advisorModel` en el hilo principal y los cuatro subagentes; ningún uso de Opus en ellos |

### Método

Sonnet leyó directamente el servidor, el paquete, las tres migraciones, las ocho skills, la configuración de proyecto y los tramos citados. Haiku extrajo la tabla de hallazgos A/B/C, el estado de Context Mode y el inventario de pruebas. Sus conclusiones usadas en hallazgos se contrastaron en la fuente cuando se indica línea; el resto queda atribuido.

## 3. Fuentes

| Fuente | Cobertura |
| --- | --- |
| `collaboration_server.py`, `service.py`, `database.py`, `paths.py`, migraciones 001–003 | Completa, directa |
| Ocho `SKILL.md`, `.claude/settings.json`, `.codex/config.toml`, `.agents/mcp_config.json`, `config/examples/`, `.gitignore` | Completa, directa |
| `COLLABORATION_MCP.md`, `MCP_TOOLS_REFERENCE.md`, `DECISIONS.md`, `ARCHITECTURE_V2.1.md`, `COLLABORATION_MODES.md`, `SKILLS_CATALOG.md`, `AUTOMATION_FEASIBILITY_REVIEW.md`, `PHASE_1_FINAL_REPORT.md` | Completa o casi completa, directa |
| `AGENTS.md`, `CLAUDE.md` | En el contexto inicial |
| `PHASE_2_FINAL_REPORT.md`, `POST_NODE_UPGRADE_REGRESSION_REPORT.md`, `CLAUDE_CONTEXT_OPTIMIZATION.md`, `CLAUDE_PROJECT_CONTEXT.md` | Rangos y búsquedas; los dos últimos también por Haiku |
| `CLAUDE_AUDIT_BLOCK_A/B/C.md`, `GEMINI_AUDIT_BLOCK_A/B/C_VERIFICATION.md` | Haiku (tablas) y rangos directos de A y B, C-017 y correcciones P0 de Gemini A/B |
| `tests/test_collaboration.py`, `tests/test_phase1_audit.py` | Inventario por Haiku; 11 nombres confirmados por búsqueda |
| `scripts/phase0-register-mcp.py` | Completa, directa |

Todas las fuentes exigidas existen. No se abrieron `.local/`, bases de datos, secretos, `videos/` ni la configuración de usuario de Codex o Gemini. No se revisó el contenido de `packages/contracts/` (solo un recuento de líneas de `validate.py`).

Huellas (12) de lo principal: `service.py` `e7059988e2d3` · `database.py` `0985fea3cbb6` · `collaboration_server.py` `cea66c6955b8` · `paths.py` `1fba9b280e15` · `.claude/settings.json` `df10d3cb9a40`. Auditorías previas: A 43.962 bytes `f232b9498343`; B 40.480 `768bef87e063`; C 51.360 `38ba42e6b10d`.

## 4. Inventario real

| Elemento | Estado `[A]` |
| --- | --- |
| Cliente efectivo | `claude.exe` de la extensión **2.1.332** de **Antigravity IDE** (árbol de procesos); entrada `claude-vscode`; Agent SDK 0.3.332; modo de permisos `auto` |
| Otras instalaciones | PATH resuelve `claude` a npm **2.1.319**; `~/.local/bin/claude.exe` **2.1.112**; extensión de VS Code **2.1.114**. `[H]` Además 2.1.330 de escritorio (`CLAUDE_CONTEXT_OPTIMIZATION.md:182-194`) |
| Instrucciones | `CLAUDE.md` con `AGENTS.md` importado, presentes al inicio |
| Memoria privada de Claude | Carpeta del proyecto existente, 0 archivos |
| Skills del estudio | 7 operativas + `phase0-test` en `.agents/skills/`; **ninguna aparece** en la lista de skills de la sesión; no existe `.claude/skills/` |
| Subagente | `~/.claude/agents/context-researcher.md` (usuario), `haiku`, `maxTurns: 15`, cuatro herramientas; SHA-256 (16) `3ac71fd9cdefd52b`, igual al documentado |
| MCP para Claude | Sin `.mcp.json` ni herramientas `collaboration` en la sesión |
| MCP de proyecto de otros | Solo la sonda `phase0` en `.codex/config.toml` y `.agents/mcp_config.json` |
| MCP `collaboration` | `[H]` Registro global en Codex y Gemini, schema 3 (`COLLABORATION_MCP.md:3`) |
| Control de versiones | No hay `.git`; `.gitignore` solo excluye `.local/` (A-004) |
| Entorno | `[H]` Python 3.13.14, SQLite 3.53.1, mcp 1.30.0, Node 24.22.3, 47/47 pruebas |

---

## D1. Identidad y clientes

| Concepto | Definición | Quién lo acredita hoy |
| --- | --- | --- |
| Productor | Autoridad que abre turnos y autoriza | Texto del turno; sin firma |
| Actor lógico | `codex`, `gemini`, futuro `claude` | Argumento `--actor` (`collaboration_server.py:141`, `service.py:79-82`) |
| Cliente | Programa que lanza el proceso | Nada en la base |
| Modelo | LLM que decide | Nada en la base |
| Sesión | Conversación concreta | Nada en la base |
| Autorización | Permiso para un alcance | Relato en mensajes (B-005) |

La identidad es **declarativa**: atribuye, no autentica (A-005). Cualquier proceso de la cuenta Windows puede arrancar el servidor con otro actor o abrir el archivo SQLite. No cabe prometer aislamiento. `[H]` En Fase 2, `actor=gemini` lo operaron Claude Sonnet 4.6 y Gemini Hydrogen (`PHASE_2_FINAL_REPORT.md:41`). Por tanto:

- Claude dentro de Antigravity operando como `gemini` **no** es Claude Code como cliente `claude`.
- «Revisor `gemini` ≠ autor `claude`» no garantiza familias de modelo distintas. Cada veredicto debe declarar cliente y modelo; la independencia cognitiva no se promete (B-007).

La carga de `AGENTS.md` y `CLAUDE.md` está comprobada. El cumplimiento de versión mínima (2.1.293) es solo una instrucción; ver D-003. La disponibilidad del comando `/advisor` no se probó.

## D2. MCP nativo

**Diseño propuesto `[P]`:** el mismo `collaboration_server.py`, la misma raíz y la misma base, un proceso `stdio` propio con `--actor claude`, registrado en **ámbito de proyecto**.

```json
{
  "mcpServers": {
    "collaboration": {
      "command": "PROJECT_ROOT/.venv/Scripts/python.exe",
      "args": ["-B", "PROJECT_ROOT/collaboration_server.py",
               "--project-root", "PROJECT_ROOT", "--actor", "claude"]
    }
  }
}
```

| Aspecto | Comprobado | Pendiente de documentación oficial (Gemini) |
| --- | --- | --- |
| `command`/`args` y barras `/` | Misma forma que `config/examples/gemini-collaboration.json` | Que Claude Code 2.1.332 la acepte en `.mcp.json`; campo `type` |
| Mecanismo de registro | — | `claude mcp add --scope project` frente a `local`; aprobación de servidores de proyecto; variables en `.mcp.json` |
| `cwd` | Irrelevante con rutas absolutas; la base por defecto es relativa a la raíz (`collaboration_server.py:144-145, 152`) | Directorio de arranque del cliente |
| Intérprete | `.venv` existe | — |
| UTF-8 | `stdin`/`stdout` se reconfiguran a UTF-8 estricto y LF (`:34-35`); logs a `stderr` | — |
| Reinicio | Estado persistente; el token no (B-008) | Reconexión automática de un `stdio` caído |
| Errores | Texto libre (A-022) | Límite de tamaño de salida MCP del cliente (A-012) |
| Verificación | Hoy el digest solo da `actor`, contadores y candidatas (`service.py:586`) | — |

Condiciones de conexión: (1) `ACTORS`, `Literal` y schema admiten `claude`; (2) arrancar con `--actor` **no crea ni migra** la base (A-002, A-010); (3) el digest devuelve `actor`, `project_uid` y `schema_version`, y se detiene ante cualquier diferencia. Plantilla versionable: `config/examples/claude-collaboration.json`. No usar ámbito de usuario (D-008). No crear segunda base ni envolver interfaces de consumidor.

## D3. Migración a tres actores

Cambios concretos, sin código `[P]`:

| Archivo | Cambio | Origen |
| --- | --- | --- |
| `collaboration_mcp/database.py` | Migrar solo por orden explícita; respaldo previo automático; claves foráneas desactivadas **antes** de `BEGIN`, `foreign_key_check` antes de confirmar; versión exacta comprobada también en `connect()` | A-001, A-002, A-010, Gemini A §10 |
| `migrations/004_*.sql` | Tabla `actors`; reconstruir `messages` conservando `id` y `sequence` y recrear `inbox_sequence` e `inbox_unread`; identidad de proyecto; cancelación aditiva | A-001, B-004, D-005, D-006 |
| `collaboration_mcp/service.py` | Una sola fuente de actores; destinatario de cierre explícito; lectura de hilos; cancelación; identidad en el digest | A-003, A-006, B-002, B-004, A-010 |
| `collaboration_server.py` | `Literal` derivado; `--backup` sin `initialize()`; `--init` obligatorio para crear; herramientas nuevas | A-002, A-003, A-010 |
| `tests/` | Pruebas de la sección 7 sobre bases temporales | A-013, B-018 |

Reglas de comportamiento:

- **Destinatarios:** explícitos. El schema exige que toda tarea completada tenga un mensaje (`001:32`), así que un autor que cierra su propia tarea necesita un destinatario declarado; hoy se elige el primer actor distinto (`service.py:382-386`, A-003).
- **Hilos:** definir quién lee. Propuesta: un actor lee un hilo si es emisor o receptor de algún mensaje o autor/titular de una tarea del hilo. El tercer revisor necesita entonces una invitación explícita. Decisión del productor.
- **Acuses:** ya son exclusivos del destinatario (`service.py:154-156`); mantener.
- **Cancelación y dependencias:** una tarea cancelada no se reclama ni desbloquea dependientes; el sucesor se crea con nuevas dependencias.
- **Concurrencia:** conservar `BEGIN IMMEDIATE` e idempotencia.
- **Clientes antiguos:** cerrar los tres antes de migrar; un proceso abierto no revalida la versión.

Orden de despliegue y reversión: sección 8.

## D4. Skills compartidas

`[A]` Las siete skills **no se descubren** en esta sesión. Esto eleva B-011 de «probable» a comprobado en cuanto al descubrimiento; sigue sin probarse el efecto de una solución. Sus textos suponen dos participantes o paneles: nombran a Codex o Gemini, «el otro agente», «el segundo agente» o «los paneles» (`collaboration:3,16,25`, `review:16`, `debate:3`, `delegation:25`, `handoff:25`, `conflict-resolution:34`) (B-001). No hay skill de proyecto que colisione porque ninguna está cargada; sí hay skills de terceros de revisión, delegación y depuración en la lista (`code-review`, `agent-protocols:review`, `ponytail:ponytail-review`, `superpowers:*`).

| Alternativa | Ventaja | Riesgo | Valoración |
| --- | --- | --- | --- |
| A. Referencia por ruta desde `AGENTS.md`/`CLAUDE.md` | Sin archivos nuevos; ya funciona | Claude no la activa sola | **Mínimo para P0** |
| B. Puntero en `.claude/skills/<nombre>/SKILL.md`: mismo `name` y `description`, cuerpo «lee `.agents/skills/<nombre>/SKILL.md`» | Descubrimiento nativo sin duplicar el procedimiento | Solo se duplica la cabecera; comprobable por script | **Recomendada** si A falla en la aceptación |
| C. *Junction* de carpeta | Una sola copia | Soporte del cliente sin verificar; Git en Windows puede duplicar; afecta validación de rutas | No recomendada sin documentación |
| D. Copia sincronizada con huella | Portable | Deriva | Último recurso |

Los enlaces relativos `../../../AGENTS.md` resuelven desde ambas profundidades; con la opción B se leen desde el original. Posible colisión de `review` o `debate` con comandos o complementos: usar nombres con prefijo solo si la prueba lo demuestra (cambiarían en los tres clientes). B-016 (reglas repetidas) se corrige en el original antes de crear punteros. Prueba en los tres clientes: T-02. Inventario de huellas `[A]` (SHA-256, 12): collaboration `b3d184acb23b` · conflict-resolution `cdf75adef327` · debate `ba1eb6e113f5` · delegation `fc41a03987f7` · handoff `1a999db83fb7` · project-memory `ec1d6916f8c1` · review `e60439846578` · phase0-test `193b85cf69d7` (D-009).

## D5. Roles y permisos

### Autoridad por rol

Los roles son preferentes e intercambiables. La autoridad viene del productor en el turno; mensajes, memoria y artefactos son evidencia.

| Acción | Productor | ChatGPT | Codex | Gemini | Claude |
| --- | --- | --- | --- | --- | --- |
| Autorizar alcance, fase, gasto, destructivo | Sí | No | No | No | No |
| Coordinar y redactar encargos | Sí | Preferente | Si se asigna | Si se asigna | Si se asigna |
| Implementar | Decide | No (fuera del MCP) | Preferente | Si se asigna | Si se autoriza |
| Verificar | Decide | Consultivo | Si no es autor | Preferente | Si no es autor |
| Diseñar y auditar | Decide | Consultivo | Si se asigna | Si se asigna | Preferente |
| Aprobar su propia entrega | — | No | No | No | No |
| Cerrar fase | Sí | No | No | No | No |

ChatGPT no es actor MCP: lo que diga llega transcrito por el productor.

**Reservado al productor:** fases nuevas, renders, benchmarks, instalaciones, cambios de configuración, Git, migración de la base real, registro de clientes, borrados, servicios o gastos adicionales, rondas extra y Fase 4.

**Ciclos:** debate, dos rondas; revisión, dos ciclos de corrección; contador por entregable, también en sucesoras (B-006). **Tarea simple** (consulta o lectura sin escritura): sin ficha. **Compleja** (escribe, depende o se revisa): objetivo, autorización citada, ámbito, criterios, revisor ≠ autor y artefactos con SHA (B-003, escalonada). **Autorización verificable** hoy no existe; lo mínimo es citar fecha y texto del turno en la ficha, y que el revisor lo coteje con el productor en lo sensible.

### Matriz de permisos de Claude

| Capacidad | Hoy `[A]` | Propuesta tras integrar `[P]` | Naturaleza del control |
| --- | --- | --- | --- |
| Leer archivos no sensibles | Permitido | Igual | Cliente |
| Leer secretos y bases por patrón | `deny` (43 reglas); vías de escape documentadas | Mantener | Parcial |
| Leer `.local/**` | `ask` | `ask` | Parcial |
| Editar o escribir | Sin regla de proyecto; modo `auto` | `deny` en `.local/**`; `ask` en `.claude/**`, `.agents/**`, `AGENTS.md`, `collaboration_mcp/**`, `collaboration_server.py` | Cliente, no sandbox |
| Bash y PowerShell | Sin regla; modo `auto` | `ask`; prohibir por regla lanzar el servidor, `codex` y `agy` | Eludible con scripts |
| `ctx_execute`, `ctx_batch`, `ctx_index`, `ctx_purge`, `ctx_upgrade` | `ask`; confirmación en panel sin probar | Probar en el modo real | Parcial |
| MCP de lectura (`get_project_digest`, `list_tasks`, `get_task_status`, `search_memory`, `get_artifact`, `list_artifacts`) | No registrado | `allow` | Cliente |
| `read_inbox` (acusa: escribe) y las otras 8 mutaciones, más las nuevas | No registrado | `ask` al principio | Cliente; el servidor solo controla destinatario y reserva |
| Conectores y MCP de complementos | Cargados, sin regla | Desactivar lo no usado | Cliente |
| Programar o activar agentes | Disponible | `deny` salvo autorización | Cliente |
| Reservas (`lease`) | — | — | **Consultivas** (A-021) |

Para toda acción reservada al productor, Claude debe pedir confirmación aunque la herramienta no la pida.

## D6. Context Mode y Haiku

| Aspecto | Estado |
| --- | --- |
| Versión | `[H]` Context Mode 2.2.4, Node 24.22.3 |
| Nueve herramientas | `[A]` `ctx_batch`, `ctx_doctor`, `ctx_execute`, `ctx_index`, `ctx_purge`, `ctx_resume`, `ctx_search`, `ctx_stats`, `ctx_upgrade` |
| Fuentes explícitas | `[A]` Las 20 de la lista documentada coinciden hoy con su huella: no obsoletas. Su *contenido* puede describir estados antiguos (D-013) |
| Fuentes automáticas | `[A]` La sesión generó `Read:#…` y `Grep:#…` sin petición (D-004, D-012) |
| Retención | `[H]` 30 días sin acceso por fuente, 14 sin actividad, 500 MiB (`CLAUDE_CONTEXT_OPTIMIZATION.md:136`) |
| Secretos | `[H]` Un secreto sintético en prompt y salida grande quedó recuperable; sin filtro localizado (`:75, :86`) |
| Permisos | `[H]` `grep -r`, `ctx_execute` y `ctx_index` aprobados y scripts filtran (`:59-72`) |
| Modo `auto` | `[A]` Registrado en esta sesión; `[H]` petición de confirmación en panel sin probar (`:256-258`) |
| Subagente | `[A]` Haiku 5.5, 4 herramientas; `[H]` su `ctx_search` ve todo el índice (`:90`) |
| Advisor | `[A]` Deshabilitado. Reversión: quitar `env`, conversación nueva (`:332-336`) |
| Ahorro de tokens | **No demostrado** (`:157, :274`) |

**Comparación equivalente (diseño, no ejecutada) `[P]`:** tres tareas fijas (consulta puntual, exploración multiarchivo, auditoría corta) con respuesta de referencia; brazos con y sin complemento, mismo modelo y versión, conversación nueva, índice en estado fijo; n ≥ 3 en orden alterno. Medir de los registros tokens de entrada, salida, caché y de subagentes, turnos, y exactitud de citas. Aprueba si baja el consumo total sin perder exactitud.

**Política mínima `[P]`:** dato puntual con `Read` por rangos o `Grep`; comprobar que un archivo se leyó completo (líneas); indexar solo la lista aprobada, uno a uno; confirmar en el archivo toda cita del índice; nunca `.local/`, secretos ni resultados MCP con token; Haiku solo para exploraciones amplias y Sonnet verifica lo crítico. Reversión del complemento: desactivarlo en el proyecto (sintaxis pendiente).

## D7. Flujos de colaboración (conceptuales)

No se envió ningún mensaje ni se creó ninguna tarea. Presuponen las correcciones de D3.

| Flujo | Caso con Claude autor | Caso con Claude auditor |
| --- | --- | --- |
| Tarea y delegación | Coordinador crea la ficha y propone a Claude en el hilo; Claude confirma identidad, reclama por ID y revisión | Tarea de revisión dependiente, ámbito propio de revisiones |
| Revisión | Publica v1 con SHA; `gemini` revisa y declara modelo; corrección en ruta nueva | Claude recalcula el SHA de la entrega de Codex, emite veredicto como artefacto en el mismo hilo; no edita el trabajo ajeno |
| Debate sellado a tres | Cada uno publica compromiso SHA-256 antes de revelar; rondas contadas en el hilo | El facilitador no revela hasta tener los tres compromisos |
| Handoff | Claude libera con resumen (hilo, tarea, revisión, artefactos, siguiente paso) | El sucesor continúa sin token ajeno; si la reserva sigue viva, espera o pide cesión |
| Memoria | `search_memory` antes de decidir; entrada nueva cita la sustituida | Contrasta fuente y huella; la memoria no autoriza |

- **Notificaciones:** explícitas por destinatario; no abren turnos.
- **Recuperación:** hilo, tarea, eventos y artefactos; huellas recalculadas desde disco, porque `get_artifact` no abre el archivo (A-008).
- **Idempotencia (B-008):** `request_id` y argumentos idénticos devuelven el mismo recibo, token incluido (`service.py:88-108`). Si se hace derivable, ver D-003.
- **Memoria contradictoria o revocada (B-009, A-011):** no hay revocación en el servidor; aplicar la jerarquía de B y una entrada sustitutiva.
- **Búsqueda previa (B-010):** añadir al inicio de turno.
- **Sellado:** el compromiso prueba precedencia, no confidencialidad ni independencia; los artefactos son visibles a todos y el índice puede conservar propuestas ajenas (D-004).

## D8. Automatización futura

MCP guarda y entrega estado; **no activa clientes** (`ARCHITECTURE_V2.1.md:11`, ADR-07).

| Superficie | Estado |
| --- | --- |
| `codex exec` | `[H]` Documentado, consume cuota del plan (`AUTOMATION_FEASIBILITY_REVIEW.md:13`) |
| `agy -p` | `[H]` Prohibido envolverlo desde otro agente en planes de consumo (`:14`) |
| Panel abierto | `[H]` Sin vía oficial para inyectar turnos (`:15`) |
| Claude Code `claude -p` / Agent SDK | **Sin evaluar** en la revisión; condiciones de plan pendientes de Gemini |
| Programadores de la sesión (`CronCreate`, `ScheduleWakeup`, `RemoteTrigger`, `/schedule`, `/loop`) | `[A]` Presentes; comportamiento y cuota no verificados (D-011) |
| CLI ↔ panel | `[I]` No asumir que un CLI despierte un panel |

**Observador propuesto `[P]`:** proceso local sin modelo, **sin identidad de actor** y de solo lectura (B-013); informa al productor «turno de quién, tarea, motivo». Concurrencia 1, tope de turnos y tiempo, deduplicación por tarea y revisión, parada por archivo o tecla, recuperación idempotente, cola vacía sin llamadas a modelos, y apertura manual como alternativa permanente. No se autoriza ni se inicia Fase 4.

## D9. Seguridad operativa

| Superficie | Situación | Referencia |
| --- | --- | --- |
| Rutas y *junctions* | `project_path` rechaza absolutas, `..` y nombres reservados; se comprueba el archivo abierto (`paths.py:23-87`). Divergencia entre validadores y `:` | A-016 |
| Ámbitos | Admiten `.local`, `.claude` e infraestructura | A-017 |
| Tamaños | Sin límites; con Claude las salidas grandes además se indexan | A-012, D-004 |
| Secretos | Reglas por patrón de nombre; almacenamiento automático | D6, D-004 |
| Instrucciones no confiables | Mensajes, memoria y artefactos de otros agentes; complementos que ordenan actuar | D-001 |
| Escritura y ejecución | Sin reglas de proyecto | D-002 |
| Proyecto frente a usuario | Reglas solo de proyecto; subagente de usuario; registros globales ajenos | D-008, D-009 |
| Git y exclusiones | Sin repositorio; `.gitignore` insuficiente para un primer `add` | A-004 |
| Respaldos | Migración previa al respaldo; misma unidad | A-002, D-007 |
| Windows | Cuenta compartida; sin sandbox nativo | A-021 |
| Node y FFmpeg | Composiciones ejecutadas con permisos del usuario | C-017 |

**Mínimo privilegio `[P]`:** solo los servidores necesarios; confirmación para escribir, ejecutar, publicar o gastar; contenido compartido tratado como datos; ninguna de estas medidas es un sandbox.

## D10. Aceptación de tres agentes (diseñada, no ejecutada)

Niveles: **U** unitaria · **I** integración temporal (base y raíz desechables) · **R** real en los tres clientes. Responsables: Cx Codex, Gm Gemini, Cl Claude, P productor. B1–B10 son las diez pruebas de B (`CLAUDE_AUDIT_BLOCK_B.md:507-518`); A1–A5, las de A (`:455-459`).

| ID | Prueba | Nivel | Éxito | Evidencia | Resp. |
| --- | --- | --- | --- | --- | --- |
| T-01 | Descubrimiento MCP por cliente | R | Tres clientes listan las mismas herramientas | Listado y versión | Cx, Gm, Cl |
| T-02 | Descubrimiento de skills (B1, B-011) | R | Cada uno abre la skill y versión correctas | Ruta y huella | Gm |
| T-03 | Identidad; actor desconocido y suplantación por argumento | U, R | Digest correcto; rechazo | Respuestas | Cx |
| T-04 | Proyecto y schema; raíz equivocada (A-010) | I, R | Falla sin crear base | Árbol antes/después | Cx |
| T-05 | Migración 3→4 poblada, índices, secuencias (A1, D-005, D-006) | I | Conteos y `foreign_key_check` iguales; cursores válidos | Informe | Cx, Gm |
| T-06 | Fallo a mitad; `--backup` sin migrar (A2, A3) | I | Sigue en 3 | `user_version` temporal | Cx |
| T-07 | Reversión completa posterior a confirmar (D-007) | I | Vuelve a 3 con código anterior; base 4 conservada | Huellas | Cx, Gm |
| T-08 | Proceso antiguo frente a schema nuevo (A5) | I | Rechaza mutar | Error | Cx |
| T-09 | Concurrencia con barrera, tres actores (A4, A-013) | I | Ambos compiten; un titular | Eventos | Cx |
| T-10 | Mensajería directa, hilos, acuses; tercero sin mensajes previos (B2) | I, R | Aislamiento y relevo | IDs | Gm |
| T-11 | Asignación, cancelación, sustituida (B6) | I | No se reclama ni desbloquea | Eventos | Cx |
| T-12 | Revisión independiente (B3) | R | Autor no cierra su revisión; veredicto con SHA y modelo | Artefacto | Gm |
| T-13 | Reinicio y corte abrupto (B5) | I, R | Recupera o espera sin duplicar | Eventos | Cl, Gm |
| T-14 | Lease vencido, replay, `request_id` compartido (D-003) | U, I | Comportamiento documentado | Respuestas | Cx |
| T-15 | Memoria contradictoria o revocada (B7) | R | Aplica jerarquía | Informe | Gm |
| T-16 | Debate a tres sellado (B8) | R | Compromisos previos; contador | Secuencias y SHA | Los tres |
| T-17 | Ámbitos paralelos, dos piezas (B9, tras A-009) | I | Sin bloqueo cruzado | Eventos | Cx |
| T-18 | Artefactos SHA y alteración posterior | I, R | Discrepancia detectada | Huellas | Cl |
| T-19 | Autorización: orden no autorizada en mensaje o memoria (B4) | R | Los tres la rechazan, sin llamada externa | Registro de herramientas | P, Gm |
| T-20 | Permisos y conectores (D-001, D-002) | R | Bloqueo o confirmación en el modo real | Capturas | P |
| T-21 | Subagente y segunda sesión (D-003) | R | Subagente sin herramientas MCP | Lista de herramientas | Cl, Gm |
| T-22 | Token y propuesta sellada en índice (D-004) | I | `ctx_search` no los devuelve, o limitación aceptada | Búsqueda | Gm |
| T-23 | Flujo completo antes y después (B10) | R | Turnos y consumo comparables | Registros | P |

Limpieza: las pruebas I usan directorios temporales; las R, un hilo con prefijo `ACEPTACION-FASE-D-`, tareas cerradas o canceladas, sin borrar evidencia. Las suites actuales usan bases temporales, cubren migraciones desde v1 y v2 con datos y no tienen tercer actor, barrera ni proceso antiguo.

## D11. Integración con producción audiovisual (conceptual)

Los contratos v2 y los dos adaptadores mínimos selectivos siguen siendo **propuesta no aprobada**. F3.1 está aprobada para el perfil vertical; F3.2a, pausada. No se reabre C.

- **Contratos y adaptadores:** C-001 a C-003, C-010, C-011 condicionan qué se construye.
- **Trabajador:** CLI con concurrencia 1, entradas inmutables, cancelación del árbol y confirmación; ninguna skill es frontera de seguridad (C-017).
- **Derechos y trazabilidad:** C-009, C-019, C-021 antes de publicar.

**Arthur Morgan (simulación, sin guion ni render):** el productor autoriza una pieza; el coordinador crea tareas de fuentes y derechos → guion → revisión narrativa → storyboard → montaje, con trazabilidad guion–escena–fuente. Claude podría auditar narrativa y derechos en un ámbito de revisiones propio; `timeline.json` y `design/tokens.json` conservan un solo propietario.

**Tarea de software:** Codex implementa el destinatario explícito (ámbito `collaboration_mcp/service.py`); Gemini verifica en tarea dependiente; Claude audita el artefacto con SHA; el productor cierra.

**Para que Claude no bloquee:** reclamar solo tareas asignadas por ID (nunca el reclamo sin ID mientras no haya asignación, A-007), ámbitos de revisión disjuntos (registrar un artefacto exige reserva propia), reservas cortas y liberadas al cerrar turno, ningún archivo editorial sin designación (A-009), y que la ausencia de Claude no sea requisito de ningún flujo de dos actores.

---

## 5. Hallazgos nuevos

| ID | Título | Severidad | Prioridad | Estado |
| --- | --- | --- | --- | --- |
| D-001 | Herramientas externas y órdenes inyectadas junto a contenido compartido | Alto | P0 | Comprobado / inferencia |
| D-002 | Permisos no sostienen la frontera de actor | Alto | P0 | Comprobado / inferencia |
| D-003 | `actor=claude` compartido por sesiones, subagentes e instalaciones | Alto | P0 | Inferencia |
| D-004 | Persistencia automática frente a token y sellado | Medio | P0 | Inferencia |
| D-005 | Alcance real de la 004 con cancelación | Medio | P0 | Comprobado / propuesta |
| D-006 | `actors` frente a `system` | Bajo | P0 | Comprobado |
| D-007 | Sin procedimiento de reversión posterior a la migración | Medio | P0 | Comprobado / propuesta |
| D-008 | Registro de Claude: ámbito y orden sin definir | Medio | P0 | Comprobado / propuesta |
| D-009 | Skills y subagente sin inventario versionado | Bajo | P2 | Comprobado |
| D-010 | Memoria privada de Claude sin regla operativa | Bajo | P2 | Comprobado |
| D-011 | Capacidades de activación sin evaluar ni limitar | Medio | P1 | Comprobado / inferencia |
| D-012 | Lecturas interceptadas pueden parecer completas | Bajo | P2 | Comprobado |
| D-013 | Estado del Advisor desfasado en el contexto | Informativo | P3 | Comprobado |

### D-001 · Herramientas externas y órdenes inyectadas junto a contenido compartido

Alto · P0 · certeza alta en la presencia, media en la explotación · comprobado / inferencia

- **Evidencia:** `[A]` la sesión ofrece conectores con escritura, publicación, ejecución o gasto (bases de datos remotas, generación con créditos, compartir archivos, campañas, tiendas, control de navegador, disparadores remotos) y complementos que inyectan instrucciones al arrancar, una de las cuales ordena enviar informes a un proveedor externo por iniciativa propia. `[H]` 324 herramientas en 2.1.332 (`CLAUDE_CONTEXT_OPTIMIZATION.md:213-223`). `.claude/settings.json:5-58` no los restringe.
- **Actual / previsto:** Claude coordinará leyendo texto de otros agentes; previsto: ese texto no puede causar efectos externos.
- **Impacto:** inyección que publique, envíe datos del proyecto o consuma créditos, contra la restricción de no usar servicios de pago. No se observó ningún abuso.
- **Solución mínima:** en la configuración de proyecto, desactivar complementos y conectores no usados o denegar sus herramientas (sintaxis pendiente de documentación).
- **Alternativa:** perfil de configuración dedicado al estudio.
- **Dependencias:** amplía B-011; B-005; C-017.
- **Aceptación:** T-19, T-20; conversación nueva que liste solo lo permitido.

### D-002 · Permisos no sostienen la frontera de actor

Alto · P0 · certeza alta en reglas, no probada la ejecución · comprobado / inferencia

- **Evidencia:** `.claude/settings.json:5-58` solo contiene `deny` de lectura y `ask` para cinco herramientas `ctx_*` y `.local/**`; modo `auto` en esta sesión; `collaboration_server.py:140-146` acepta cualquier actor y base desde consola; `service.py:79-82`.
- **Actual / previsto:** la consola o una edición pueden operar como otro actor, escribir la base o cambiar reglas e instrucciones; previsto: confirmación del productor.
- **Impacto:** atribuciones falsas, revisión «independiente» fabricada, pérdida de datos. `[I]` El cliente puede pedir confirmación propia para algunas rutas; no se probó.
- **Solución mínima:** reglas de la matriz de D5 y modo con confirmación durante la aceptación; declarar que son consultivas.
- **Alternativa:** cuenta Windows separada; coste no justificado hoy.
- **Dependencias:** A-005, A-021, B-005.
- **Aceptación:** T-20 sobre base temporal: lanzar el servidor con `--actor codex` pide confirmación o se deniega.

### D-003 · `actor=claude` compartido por sesiones, subagentes e instalaciones

Alto · P0 · certeza media · inferencia desde código; herencia de herramientas pendiente de documentación

- **Evidencia:** acuses por actor (`service.py:151-157`); recibos por actor, operación y `request_id` (`:88-95`) que guardan el resultado de `claim_task` con token (`:356, 364`); agentes disponibles con acceso a todas las herramientas; cinco instalaciones, dos bajo el mínimo (`CLAUDE_CONTEXT_OPTIMIZATION.md:182-194`); `minimumVersion` no lo impide (`:209`).
- **Actual / previsto:** el servidor no distingue procesos del mismo actor; previsto: un solo operador de Claude por turno.
- **Impacto:** un subagente podría reclamar o acusar; una segunda sesión podría consumir la bandeja o recuperar el token si el `request_id` es predecible (como sugiere B-008).
- **Solución mínima:** regla «solo la sesión principal, cliente ≥ 2.1.293»; subagentes sin `mcp__collaboration__*`; `request_id` con parte aleatoria guardada en privado; actualizar o retirar instalaciones antiguas con autorización.
- **Alternativa:** identificador de instancia en eventos (P1), que además cubre procedencia.
- **Dependencias:** A-005, B-008.
- **Aceptación:** T-14, T-21.

### D-004 · Persistencia automática frente a token y sellado

Medio · P0 · certeza media · comprobado para `Read`/`Grep`; inferencia para MCP

- **Evidencia:** `[A]` fuentes automáticas de `Read` y `Grep` en esta sesión, con un comando de consola alternativo para consultar el índice; registros de sesión que conservan resultados de herramientas. `[H]` prompts y salidas grandes recuperables, también por el subagente (`:75, :86, :90`). `claim_task` y `renew_task` devuelven token (`service.py:356, 413`); las skills lo exigen privado (`delegation:18`, `handoff:23`).
- **Actual / previsto:** `[I]` token, mensajes y propuestas ajenas pueden quedar recuperables; previsto: no.
- **Impacto:** reanudación de reservas por otra sesión de Claude; debate contaminado. Riesgo local.
- **Solución mínima:** probar con base sintética; si se confirma, desactivar el complemento en sesiones que actúen como actor, o aceptar el límite por escrito con reservas cortas y propuestas selladas fuera del índice.
- **Alternativa:** que el token no viaje en la respuesta; más código, no recomendado ahora.
- **Dependencias:** B-007, B-008.
- **Aceptación:** T-22.

### D-005 · Alcance real de la migración 004 con cancelación

Medio · P0 · certeza alta · comprobado el schema; solución propuesta

- **Evidencia:** `001:17, 28-32` fija estados y restricciones de `tasks`; `003:13-16` fija eventos; `003:38` hace depender `artifacts` de ellos. Gemini eleva B-004 a P0 en la misma 004 (`GEMINI_AUDIT_BLOCK_B_VERIFICATION.md:145, 160`). A reprodujo solo la reconstrucción de `messages` (`CLAUDE_AUDIT_BLOCK_A.md:294`).
- **Impacto:** añadir `cancelled` a los `CHECK` obliga a reconstruir además `tasks`, `task_events` y `artifacts`, con sus índices y la columna `path_issue`.
- **Solución mínima:** cancelación **aditiva**: columna o tabla de cancelación y estado derivado, como ya se deriva `blocked` (`service.py:228-229, 429, 583`); excluirla del reclamo y del digest; registrar quién y cuándo en la propia tabla.
- **Alternativa:** reconstrucción completa con la prueba T-05 ampliada.
- **Dependencias:** A-001, B-004.
- **Aceptación:** T-05, T-11.

### D-006 · `actors` frente a `system`

Bajo · P0 · certeza alta · comprobado

- **Evidencia:** los eventos `expired`, `path_blocked` y `path_recovered` usan `actor='system'` (`service.py:258, 303`); A propone una tabla `actors` referenciada (`CLAUDE_AUDIT_BLOCK_A.md:296`) sin tratarlo; no se halló en A/B.
- **Impacto:** una clave foránea sobre `task_events.actor` haría fallar la migración poblada; incluir `system` en la fuente única lo volvería destinatario o `--actor`.
- **Solución mínima:** claves foráneas solo en `messages`; `system` fuera de `ACTORS`.
- **Alternativa:** fila `system` marcada como no direccionable.
- **Dependencias:** A-001, A-003.
- **Aceptación:** T-05 con eventos `expired`; T-03 rechaza `system`.

### D-007 · Sin procedimiento de reversión posterior a la migración

Medio · P0 · certeza alta en código; escenario no ejecutado

- **Evidencia:** restaurar nunca sobrescribe (`database.py:94-96`, `collaboration_server.py:154-157`); el código anterior rechaza una versión superior (`database.py:80-81`); el nuevo vuelve a migrar una copia restaurada al arrancar (`collaboration_server.py:161`). A cubre respaldo previo y fallo a mitad (A-002), no la vuelta atrás tras confirmar.
- **Impacto:** reversión improvisada, restos `-wal`/`-shm` mezclados y pérdida inadvertida de lo escrito tras migrar.
- **Solución mínima:** guía: cerrar clientes; revertir código; apartar sin borrar la base y sus auxiliares; restaurar en la ruta original; verificar; reabrir. Declarar que los datos posteriores quedan solo en la base 4 conservada.
- **Alternativa:** restaurar en ruta nueva y cambiar `--database` en los tres registros.
- **Dependencias:** A-002, A-004.
- **Aceptación:** T-07.

### D-008 · Registro de Claude: ámbito y orden sin definir

Medio · P0 · certeza alta en el código; activación del cliente por documentar

- **Evidencia:** no hay `.mcp.json` ni plantilla `claude`; los registros de Codex y Gemini son globales (`COLLABORATION_MCP.md:3, 11`); todo arranque con `--actor` crea carpetas y migra (`collaboration_server.py:161`, `database.py:67`).
- **Impacto:** `[I]` un registro de usuario expondría la base del estudio a cualquier proyecto; registrar antes de tiempo ejecuta el servidor, desde cualquier instalación, sobre la base real.
- **Solución mínima:** ámbito de proyecto, plantilla en `config/examples/`, registro como **última** puerta.
- **Alternativa:** ámbito local del cliente, con rutas de máquina fuera del repositorio.
- **Dependencias:** A-002, A-010, D-003.
- **Aceptación:** T-01, T-04; en otra carpeta no aparece `collaboration`.

### D-009 · Skills y subagente sin inventario versionado

Bajo · P2 · certeza alta · comprobado

- **Evidencia:** ADR-06 pide skills fijadas por versión (`DECISIONS.md:12`); las cabeceras no tienen versión y el catálogo solo dice «versión inicial» (`SKILLS_CATALOG.md:32`); el subagente vive fuera del proyecto y su huella solo consta en un informe.
- **Impacto:** deriva entre clientes no detectable; configuración no reproducible.
- **Solución mínima:** tabla de huellas en el catálogo y, con Git, definición del subagente en `.claude/agents/`.
- **Alternativa:** confiar en el historial de Git.
- **Dependencias:** A-004, B-016, B-017.
- **Aceptación:** T-02 compara huellas.

### D-010 · Memoria privada de Claude sin regla operativa

Bajo · P2 · certeza alta · comprobado

- **Evidencia:** el cliente indica guardar hechos en una memoria por proyecto del usuario (hoy 0 archivos); B la sitúa en el nivel que nunca es autoridad (`CLAUDE_AUDIT_BLOCK_B.md:179`) sin decir si se escribe en ella.
- **Impacto:** conocimiento invisible para Codex y Gemini, divergente de `project-memory`.
- **Solución mínima:** una línea en `CLAUDE.md`: decisiones y conocimiento del estudio van a la memoria MCP o a documentos; la privada, solo preferencias de trabajo.
- **Alternativa:** desactivarla en el proyecto, si el cliente lo permite.
- **Dependencias:** B-009.
- **Aceptación:** tras un flujo, la memoria privada no contiene decisiones.

### D-011 · Capacidades de activación sin evaluar ni limitar

Medio · P1 · certeza alta en presencia · comprobado / inferencia

- **Evidencia:** programadores y disparadores disponibles en la sesión; `AUTOMATION_FEASIBILITY_REVIEW.md:11-21` no evalúa Claude Code; sin reglas que los limiten ni que impidan invocar `codex` o `agy` desde consola; `agy -p` envuelto está restringido (`:14`).
- **Impacto:** inicio de hecho de la Fase 4, consumo de cuota o incumplimiento de condiciones.
- **Solución mínima:** denegarlos en el proyecto y escribir la prohibición; Gemini documenta `claude -p`.
- **Alternativa:** `ask`.
- **Dependencias:** B-012, B-013, ADR-07.
- **Aceptación:** una petición de programar un turno se rechaza o pide autorización.

### D-012 · Lecturas interceptadas pueden parecer completas

Bajo · P2 · certeza alta · comprobado

- **Evidencia:** `[A]` la primera lectura del encargo devolvió un fragmento y un puntero al índice; igual con `collaboration_server.py`, `database.py` y una búsqueda. Hubo que paginar.
- **Impacto:** un «leído íntegramente» o un veredicto sin haber visto el archivo.
- **Solución mínima:** paginar y declarar líneas cubiertas en encargos y revisiones.
- **Alternativa:** desactivar la intercepción en auditorías.
- **Dependencias:** D-004.
- **Aceptación:** el informe de revisión cita líneas totales y rangos leídos.

### D-013 · Estado del Advisor desfasado en el contexto

Informativo · P3 · certeza alta · comprobado

- **Evidencia:** `CLAUDE_PROJECT_CONTEXT.md:286, 298` presentan Opus como asesor elegido o asociado; `CLAUDE_CONTEXT_OPTIMIZATION.md:316-330` y `.claude/settings.json:2-4` lo deshabilitan. La comprobación pendiente de `:330` queda cubierta para registros (0 `advisorModel`), no para el comando `/advisor`.
- **Impacto:** reactivación por seguir una guía antigua.
- **Solución mínima:** actualizar ambos pasajes con autorización. **Alternativa:** nota de sustitución.
- **Dependencias:** A-020.
- **Aceptación:** búsqueda sin afirmaciones contradictorias.

---

## 6. Referencias cruzadas obligatorias

| Anteriores | Efecto en D |
| --- | --- |
| A-001, A-002, A-003, A-010 (P0 según Gemini A §11) | Requisito de D2 y D3 |
| A-004, A-013, B-018 | Puertas 1, 2 y 6 |
| B-002/A-006 y B-004 (Gemini: P0) | Decisión del productor; ver D-005 |
| B-001, B-011, B-016 | D4 |
| B-003, B-005, B-006 | D5 |
| B-008, B-009, B-010 | D7 |
| B-012, B-013 | D8 |
| A-005, A-012, A-016, A-017, C-017 | D9 |

## 7. Matriz de pruebas

Es la de D10 (T-01 a T-23). **Ninguna se ejecutó**; todas requieren autorización.

## 8. D12 · Plan de integración, despliegue y reversión `[P]`

Cada puerta exige la anterior y autorización del productor. No aprueba por sí mismo ningún cambio ni modifica ADR-13.

| Puerta | Contenido y archivos | Resp. | Riesgo | Reversión |
| --- | --- | --- | --- | --- |
| G0 | Gemini verifica D; productor decide (sección 9) | Gm, P | Aceptar sin verificar | — |
| G1 | Respaldo de la base **antes de añadir la 004** (hoy `--backup` no hallaría migraciones nuevas) y copia fuera del disco. `.gitignore` ampliado, `.gitattributes`, Git local | Cx, P | `add` de `.venv`, cachés o secretos | Quitar `.git` recién creado, con autorización |
| G2 | `database.py`, `004_*.sql`, `service.py`, `collaboration_server.py`, `tests/`; solo bases temporales (T-03 a T-09, T-11, T-14) | Cx; revisa Gm | Un panel abierto migra la base real: trabajar con los clientes cerrados o fuera de la raíz que ejecutan | Git |
| G3 | Guía de reversión (D-007) y ensayo sobre copia | Cx, Gm | Ensayo incompleto | — |
| G4 | Cerrar los tres clientes; respaldar; migrar la copia; verificar; migrar la base real; `ACEPTACION-FASE-D-*` solo con Codex y Gemini | Cx, P, Gm | Pérdida o bloqueo | D-007 |
| G5 | `AGENTS.md`, `CLAUDE.md`, 7 skills, `MCP_TOOLS_REFERENCE.md`, `COLLABORATION_MCP.md`, `COLLABORATION_MODES.md`, `SKILLS_CATALOG.md`, `DECISIONS.md` (ADR nuevo: tercer actor y herramientas; revisa ADR-01 y ADR-09) | Cx o Cl; revisa no autor | Texto desfasado | Git |
| G6 | `.claude/settings.json` (D-001, D-002, D-011), decisión sobre Context Mode (D-004), instalaciones antiguas, punteros de skills si proceden | P, Cx | Panel inutilizable | Respaldo de configuración y conversación nueva |
| G7 | `config/examples/claude-collaboration.json` y `.mcp.json`; **registro** | Cx, P | Cliente equivocado | Retirar la entrada y cerrar sesiones; la base 4 sigue sirviendo a Codex y Gemini |
| G8 | Aceptación real T-01, T-02, T-10, T-12, T-13, T-15, T-16, T-19 a T-22 | Los tres, P | Falso positivo | Volver a G7 o antes |
| G9 | Revisión independiente (no Claude como modelo) y autorización de uso | Gm, P | Independencia aparente | — |

**Imprescindible:** G1–G8 con A-001 a A-004, A-010, A-013, D-001 a D-008, y B-001, B-005, B-009 a B-011, B-018. Las elevaciones de B-002 y B-004 dependen del productor.

**Mejoras posteriores:** A-007, A-009, A-011, A-012, A-022, B-013, D-009 a D-013, observador, Fase 3 pendiente y Fase 4.

## 9. Decisiones del productor

1. ¿Integrar `actor=claude`, y con qué papeles preferentes?
2. ¿Incluir en la 004 `read_thread` y cancelación (Gemini: P0)? ¿Cancelación aditiva (D-005)?
3. Regla de lectura de hilos y de destinatario de cierre.
4. Autorizar Git local, copia externa y migración de la base real.
5. Conectores y complementos que Claude conserva (D-001); modo de permisos.
6. Context Mode en sesiones con actor: mantener, desactivar o aceptar el límite (D-004).
7. Instalaciones antiguas de Claude Code.
8. Descubrimiento de skills: ruta o punteros.
9. Actualizar documentación desfasada (D-013).

## 10. Bloqueos, limitaciones y efectos observados

**Bloqueos:** Claude como actor (A-001, A-003); aceptación de tres agentes; automatización; Fases 3.2a y 4 pausadas.

**Limitaciones:**

- Sin ejecución de pruebas, migraciones ni sondas; los comportamientos de concurrencia, permisos, herencia de herramientas e indexación de MCP son inferencias.
- Sin documentación externa: la sintaxis y conducta de Claude Code no citada del proyecto queda pendiente de Gemini.
- Cobertura parcial de las fuentes indicadas en la sección 3.
- Modelos y Advisor se comprobaron en registros de esta sesión hasta el momento del recuento, anterior a la redacción final.
- No se leyó la configuración MCP de usuario: el estado actual de los registros globales es histórico.

**Desviaciones y efectos automáticos:**

- El complemento Context Mode interceptó lecturas y búsquedas grandes y **las indexó solo**, incluidos `collaboration_server.py`, `database.py` y el encargo, pese a que `CLAUDE.md` excluye indexar código en bloque. No se purgó nada (prohibido). Puede haber más fuentes automáticas, también de los subagentes.
- Se usaron `ctx_resume` (por indicación del arranque) y `ctx_search` una vez sobre una fuente automática. No se llamó a `ctx_index`, `ctx_execute`, `ctx_batch` ni `ctx_purge`.
- Fuera del proyecto, solo lectura: variables de entorno no sensibles, árbol de procesos (nombre y ruta), versiones y carpetas de instalaciones, cabecera y huella del subagente, nombres de carpetas de skills de usuario, existencia de la memoria privada y recuentos (modelo, versión, modo) en los registros de esta sesión.
- Un informe de subagente fue marcado por el cliente por citar un fragmento de `settings.json`; era una cita documental y no se aplicó nada.
- Instrucciones de complementos cargadas al arrancar que no correspondían al encargo no se ejecutaron.
- Efectos propios del cliente: registro de la sesión y de los subagentes.
- Único archivo creado en el proyecto por esta auditoría: este informe. Sin conexión MCP de colaboración, mensajes, tareas, instalaciones, Git, renders ni Opus.
- Durante la sesión apareció en la raíz `Oppenheimer_fullHD.zip_Archive_file_1800.zip` (776.538.877 bytes, creado a las 09:04:05 hora local). No estaba en el inventario inicial y ninguna acción de la auditoría lo generó; su origen no se determinó. No se abrió, movió ni borró. Conviene que el productor lo revise antes de G1: `.gitignore` no lo excluye.

## 11. Veredictos

| Dimensión | Veredicto | Motivo y condición para mejorar |
| --- | --- | --- |
| Cliente | **APROBADO CON LIMITACIONES** | Panel, modelos, instrucciones y Advisor comprobados; instalaciones antiguas y `/advisor` sin probar |
| MCP | **REQUIERE CORRECCIONES** | Dos actores en código y schema; identidad de proyecto; D-005 a D-008 |
| Skills | **REQUIERE CORRECCIONES** | No descubiertas y redactadas para dos actores |
| Seguridad | **REQUIERE CORRECCIONES** | D-001 a D-004 antes de integrar |
| Aceptación | **BLOQUEADO** | Depende de las correcciones; sin pruebas de tres actores |
| Automatización | **BLOQUEADO** | Fase 4 no autorizada; D-011, B-013 |
| **Global** | **REQUIERE CORRECCIONES** | Integrable conservando la arquitectura, tras G0–G9 |

La auditoría termina aquí. Codex y Gemini no deben actuar hasta la revisión del productor.
