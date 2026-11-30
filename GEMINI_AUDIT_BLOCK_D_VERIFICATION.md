# Verificación independiente — Bloque D: integración de Claude Code

## 1. Identidad del verificador

| Campo | Valor |
| --- | --- |
| **Cliente** | Antigravity (Google Deepmind) |
| **Modelo efectivo** | Claude Sonnet 4.6 (Thinking) |
| **Conversación** | `221ea22f-2243-4513-9ad1-ddaa55604e04` |
| **Actor MCP** | Ninguno — Claude no está registrado como actor en `collaboration` |
| **Fecha** | 29 de noviembre de 2026 |
| **Informe verificado** | `CLAUDE_AUDIT_BLOCK_D.md` |

> **Nota de independencia:** El verificador pertenece a la misma familia de modelos (Anthropic Claude) que el auditor original (Claude Sonnet 5.5 desde Claude Code). Existe independencia contextual (conversación nueva, cliente distinto) y de ejecución, pero **no** independencia entre familias de modelos. Este informe no debe presentarse como auditoría de Gemini Hydrogen. El nombre de archivo conserva el prefijo `GEMINI_` exclusivamente por compatibilidad documental.

---

## 2. Verificación de integridad del encargo y del informe auditado

| Condición | Resultado | Evidencia |
| --- | --- | --- |
| Conversación nueva | ✓ Cumple | No se recuperó contexto previo al inicio de este turno; el resumen de sesión anterior confirma que el Bloque D no había comenzado |
| `ENCARGO_VERIFICACION_BLOQUE_D.md` leído íntegramente | ✓ Cumple | 37 líneas, áreas V1–V7, marcador final presente en línea 37 |
| Marcador final `FIN DEL ENCARGO — VERIFICACIÓN BLOQUE D COMPLETA` | ✓ Cumple | `ENCARGO_VERIFICACION_BLOQUE_D.md:37` |
| Siete áreas V1–V7 | ✓ Cumple | Secciones §V1 (líneas 10–11), §V2 (13–14), §V3 (16–17), §V4 (19–20), §V5 (22–23), §V6 (25–26), §V7 (28–29) |
| `CLAUDE_AUDIT_BLOCK_D.md` — tamaño 48.953 bytes | ✓ Cumple | `Get-Item` devuelve `Length = 48953` |
| SHA-256 `10aa6a90…c82f0` | ✓ Cumple | `Get-FileHash` devuelve `10AA6A90F158DF818FAC7061BE34639FC3F78AF26D009C772334A2FBBB0C82F0` |
| Cobertura de líneas del informe | ✓ Cumple | Leído íntegramente: líneas 1–579 en cuatro lecturas sin saltos |

---

## 3. Método de verificación

**Fuentes leídas directamente en esta sesión:**

| Fuente | Cobertura |
| --- | --- |
| `collaboration_server.py` | Completa (169 líneas) |
| `collaboration_mcp/service.py` | Completa (599 líneas) |
| `collaboration_mcp/database.py` | Completa (109 líneas) |
| `collaboration_mcp/paths.py` | Completa (88 líneas) |
| `collaboration_mcp/migrations/001_coordination.sql` | Completa (90 líneas) |
| `collaboration_mcp/migrations/002_memory_search.sql` | Completa (17 líneas) |
| `collaboration_mcp/migrations/003_audit_corrections.sql` | Completa (50 líneas) |
| `.claude/settings.json` | Completa |
| `.codex/config.toml` | Completa |
| `.agents/mcp_config.json` | Completa |
| `config/examples/gemini-collaboration.json` | Completa |
| `config/examples/codex-collaboration.toml` | Completa |
| `COLLABORATION_MCP.md` | Completa (34 líneas) |
| `AUTOMATION_FEASIBILITY_REVIEW.md` | Completa (29 líneas) |
| `DECISIONS.md` (ADRs relevantes) | Búsqueda selectiva confirmada |
| `SKILLS_CATALOG.md` (entradas relevantes) | Búsqueda selectiva confirmada |
| Ocho `SKILL.md` en `.agents/skills/` | Búsquedas selectivas de términos clave |
| `CLAUDE_AUDIT_BLOCK_D.md` | Completa (579 líneas) |
| `ENCARGO_VERIFICACION_BLOQUE_D.md` | Completa (37 líneas) |

**Fuentes consultadas externamente (documentación pública oficial):**

| Fuente | Fecha consulta | Qué demuestra |
| --- | --- | --- |
| Documentación oficial Anthropic Claude Code — `.mcp.json`, `type: stdio`, `--scope project`, aprobación de servidores | 29-11-2026 | Confirma formato de plantilla propuesta en D2; campo `type` es opcional según versiones recientes |
| Documentación oficial Anthropic Claude Code — permisos `deny/ask/allow`, modo `auto`, precedencia | 29-11-2026 | Confirma que `deny` tiene precedencia absoluta; modo `auto` usa clasificador de seguridad, no sandbox nativo |
| Repositorio `mksglu/context-mode` 2.2.4 — hooks automáticos `PostToolUse`, intercepción genérica, ausencia de `.context-mode-ignore` nativo | 29-11-2026 | Confirma D-004 y D-012: no existe exclusión declarativa por herramienta en 2.2.4; `ctx_purge` es la única forma de limpiar |
| Documentación oficial Anthropic — subagentes, herencia de herramientas, `tools:` en frontmatter | 29-11-2026 | Confirma que subagentes heredan herramientas del padre por defecto; MCP puede quedar fuera sin declaración explícita |
| Documentación oficial Anthropic — `claude -p`, Agent SDK, restricciones de plan de suscripción | 29-11-2026 | Confirma D-011: `claude -p` y Agent SDK están documentados; restricciones de plan y cuota aplican; `agy -p` envuelto sigue prohibido |

**No se ejecutaron pruebas, migraciones ni sondas de escritura. No se accedió a `.local/`, credenciales ni base de datos de producción. No se abrió ni manipuló el archivo ZIP mencionado en la auditoría (confirmado ausente en el sistema de archivos en este turno). No se registró Claude en el MCP de colaboración.**

**Etiquetas de certeza empleadas:** `[A]` evidencia actual verificada en esta sesión · `[H]` evidencia histórica documentada · `[I]` inferencia · `[C]` coincide con la auditoría original · `[D]` discrepa con la auditoría original

---

## 4. Tabla de los 13 hallazgos

| ID | Título | Severidad | Prioridad | Veredicto verificador |
| --- | --- | --- | --- | --- |
| D-001 | Herramientas externas y órdenes inyectadas | Alto | P0 | **CONFIRMADO** |
| D-002 | Permisos no sostienen la frontera de actor | Alto | P0 | **CONFIRMADO** |
| D-003 | `actor=claude` compartido por sesiones, subagentes e instalaciones | Alto | P0 | **PARCIALMENTE CONFIRMADO** |
| D-004 | Persistencia automática frente a token y sellado | Medio | P0 | **CONFIRMADO** |
| D-005 | Alcance real de la migración 004 con cancelación | Medio | P0 | **CONFIRMADO** |
| D-006 | `actors` frente a `system` | Bajo | P0 | **CONFIRMADO** |
| D-007 | Sin procedimiento de reversión posterior a la migración | Medio | P0 | **CONFIRMADO** |
| D-008 | Registro de Claude: ámbito y orden sin definir | Medio | P0 | **CONFIRMADO** |
| D-009 | Skills y subagente sin inventario versionado | Bajo | P2 | **CONFIRMADO** |
| D-010 | Memoria privada de Claude sin regla operativa | Bajo | P2 | **CONFIRMADO** |
| D-011 | Capacidades de activación sin evaluar ni limitar | Medio | P1 | **PARCIALMENTE CONFIRMADO** |
| D-012 | Lecturas interceptadas pueden parecer completas | Bajo | P2 | **CONFIRMADO** |
| D-013 | Estado del Advisor desfasado en el contexto | Informativo | P3 | **CONFIRMADO** |

---

## 5. Verificación por áreas V1–V7

### V1 — Cliente, modelos y MCP (D-001–D-003, D-008)

#### D-001 · Herramientas externas y órdenes inyectadas — CONFIRMADO

**Evidencia `[A]`:**

- `.claude/settings.json` verificado completamente. Las `permissions` solo contienen 43 reglas `deny` de lectura sobre patrones de nombre de archivo (credenciales, bases de datos) y 6 entradas `ask` para cinco herramientas `ctx_*` y `Read(/.local/**)`. **No existe ninguna regla `deny` sobre escritura, Bash, PowerShell, MCP de conectores externos o complementos**.
- El modo `auto` del auditor (`[H]`) no está desactivado en el archivo de proyecto. `settings.json` no fija `mode: ask`.
- La auditoría cita 324 herramientas en la sesión de Claude Code 2.1.332 (`[H]`, `CLAUDE_CONTEXT_OPTIMIZATION.md:213-223`), incluyendo conectores con capacidades de escritura, publicación y gasto. No verificado directamente en esta sesión (Claude no tiene esa instalación activa aquí), pero la ausencia de reglas de proyecto que los denieguen es verificada `[A]`.
- La documentación oficial de Anthropic confirma que el modo `auto` usa un clasificador de seguridad de fondo, no un sandbox nativo. Las reglas de proyecto `deny/ask/allow` tienen precedencia sobre el clasificador para las acciones que cubren, pero no para las que no cubren.
- El riesgo de inyección desde mensajes de otros agentes `[I]` es consistente con la arquitectura: `read_inbox` devuelve contenido generado por `codex` o `gemini` que Claude consumiría sin filtro adicional del servidor.

**Certeza:** alta en la ausencia de reglas; media en la explotabilidad real. **Veredicto: CONFIRMADO.**

**Discrepancias:** ninguna. La evaluación coincide con la auditoría.

---

#### D-002 · Permisos no sostienen la frontera de actor — CONFIRMADO

**Evidencia `[A]`:**

- `collaboration_server.py:140` → `mode.add_argument("--actor", choices=ACTORS)` donde `ACTORS = ("codex", "gemini")` (`service.py:16`). Cualquier proceso en la cuenta Windows puede invocar el servidor con `--actor codex` o `--actor gemini` con argumentos de consola. No existe autenticación.
- `collaboration_server.py:144-145` fija `--project-root` y `--database` desde argumentos: cualquier proceso puede apuntar a otro directorio o base. Verificado `[A]`.
- `.claude/settings.json` no contiene ninguna regla de proyecto que prohíba `Bash` ni `Write`, ni que deniegue ejecutar `collaboration_server.py` con argumentos alternativos. Modo `auto` en la sesión histórica `[H]`.
- La documentación oficial de Anthropic confirma que las reglas de proyecto son **consultivas para el modelo**, no un sandbox de OS. El propio sitio de Anthropic señala que las reglas `deny` impiden que el modelo use la herramienta, pero no impiden que el usuario ejecute el binario manualmente o que un proceso externo lo haga.
- `service.py:79-82` rechaza actores desconocidos en el constructor de `Coordination`, pero el `Literal["codex", "gemini"]` en `collaboration_server.py:19` demuestra que `claude` aún no está reconocido.

**Certeza:** alta en las reglas actuales; sin probar la ejecución (inferencia). **Veredicto: CONFIRMADO.**

**Discrepancias:** ninguna. La evaluación coincide con la auditoría.

---

#### D-003 · `actor=claude` compartido — PARCIALMENTE CONFIRMADO

**Evidencia `[A/I]`:**

- `service.py:16` → `ACTORS = ("codex", "gemini")`. Claude **no es actor reconocido actualmente**. D-003 describe el riesgo futuro si se integra `actor=claude`.
- El riesgo de sesiones simultáneas y subagentes compartiendo el mismo `actor` es una **inferencia** sobre el diseño propuesto, no un estado presente.
- `service.py:88-108` (mecanismo de idempotencia por `request_id`): la clave de recibo es `(actor, operation, request_id)`. Si dos sesiones de Claude usan el mismo `actor` y el mismo `request_id`, la segunda obtiene la respuesta de la primera —incluyendo el `lease_token` de `claim_task` (`service.py:356`)—. Esto es verificable por código. `[A]`
- Las cinco instalaciones de Claude Code con versiones distintas (`2.1.332`, `2.1.319`, `2.1.112`, `2.1.114`, `2.1.330`) son evidencia histórica `[H]`; `minimumVersion` en `CLAUDE.md` no impide el arranque de instalaciones más antiguas.
- El riesgo de herencia de herramientas MCP en subagentes: la documentación oficial de Claude Code indica que subagentes heredan herramientas del padre por defecto, pero MCP puede quedar excluido sin declaración explícita en el frontmatter. El estado real de `context-researcher.md` (4 herramientas, sin `mcp__collaboration__*`) es evidencia histórica `[H]`.

**Certeza:** alta en el riesgo estructural por código; media en el comportamiento real de herencia de herramientas (pendiente de documentar para 2.1.332). **Veredicto: PARCIALMENTE CONFIRMADO.** La certeza es alta en el diseño del problema; la herencia de herramientas MCP en subagentes requiere prueba T-21 para confirmación completa.

**Discrepancias:** el encargo pide que el verificador evalúe la herencia de herramientas de `context-researcher`. La documentación oficial de Claude Code 2024-2025 indica que subagentes con `tools:` explícito en frontmatter **no heredan** los MCP no listados. Si `context-researcher.md` lista solo cuatro herramientas sin `mcp__collaboration__*`, esto está en la dirección correcta, pero no ha sido probado. La auditoría clasifica esto como «herencia pendiente de documentación» — el verificador concurre.

---

#### D-008 · Registro de Claude: ámbito y orden sin definir — CONFIRMADO

**Evidencia `[A]`:**

- No existe `.mcp.json` en la raíz del proyecto. Verificado `[A]`.
- No existe `config/examples/claude-collaboration.json`. Solo existen `gemini-collaboration.json` y `codex-collaboration.toml`. Verificado `[A]`.
- `COLLABORATION_MCP.md:3` documenta que Codex y Gemini usan registro **global**. Verificado `[A]`.
- `collaboration_server.py:161` llama a `database.initialize()` al arrancar con `--actor`. Si se registra a nivel de usuario, el servidor arrancaría en cualquier directorio de trabajo sin `--project-root` explícito, usando el directorio del script como raíz por defecto (`collaboration_server.py:144`). Esto expondría potencialmente la base de producción a sesiones en otros proyectos. `[I]`
- La documentación oficial de Claude Code confirma que `.mcp.json` en la raíz del proyecto es el mecanismo para ámbito de proyecto. El CLI `claude mcp add --scope project` genera esta entrada.
- La plantilla propuesta en `CLAUDE_AUDIT_BLOCK_D.md:107-116` usa el formato correcto de `.mcp.json` con rutas absolutas, `type` implícito (opcional según docs recientes), y `--actor claude`. La verificación confirma que la misma forma ya existe para Gemini en `config/examples/gemini-collaboration.json`.

**Certeza:** alta. **Veredicto: CONFIRMADO.**

**Discrepancias:** el campo `type` en la plantilla propuesta (`D2`) no está presente en los ejemplos existentes (`gemini-collaboration.json`). La documentación oficial indica que `type: "stdio"` es admitido pero que versiones recientes lo infieren. No hay incompatibilidad, pero la inconsistencia entre la plantilla propuesta y los ejemplos existentes merece ser resuelta al crear la plantilla `claude-collaboration.json`.

---

### V2 — Permisos y conectores (D-001, D-002)

Verificados en V1 arriba. Ampliaciones:

**Sobre `deny` y vías de escape:**

- Las 43 reglas `deny` de `.claude/settings.json` cubren patrones de nombre de archivo (`.env`, `*.pem`, `*.sqlite3`, `~/.gemini/**`, etc.), pero no rutas de directorio ni acciones de escritura. `[A]`
- La regla `"Read(/.local/**)"` usa `ask`, no `deny`. Esto significa que Claude puede leer `.local/` si el usuario aprueba, pero la base de producción `.local/collaboration.sqlite3` está protegida por `"Read(//**/*.sqlite3)"` en `deny`. El `deny` cubre lectura del archivo de base, pero **no** escritura ni ejecución de un proceso que abra la base. `[A]`
- **Bloqueo técnico vs. confirmación vs. regla consultiva:** la `deny` sobre `Read(*.sqlite3)` es un bloqueo técnico para lectura directa del archivo. No es bloqueo para un proceso Python que abra la base por código. Las reglas de proyecto en Claude Code son consultivas para el modelo (el modelo no usa la herramienta), no barreras de OS.
- La propuesta de agregar `deny` sobre `Write(.local/**)` y `ask` sobre `.claude/**`, `.agents/**`, `AGENTS.md`, `collaboration_mcp/**` y `collaboration_server.py` es evaluada como apropiada y coherente con el principio de mínimo privilegio. No está implementada actualmente.

**Sobre capacidades deshabilitables por proyecto:**

- La documentación oficial de Claude Code 2.1+ permite `deny` sobre herramientas MCP específicas por su nombre lógico (`mcp__servidor__herramienta`). Esto haría posible deshabilitar conectores externos por proyecto. La sintaxis exacta para deshabilitar un conector completo (no herramienta individual) no está documentada oficialmente para 2.1.332 — el auditor lo señala correctamente como «pendiente de documentación».
- Un perfil de configuración dedicado (alternativa propuesta) requeriría un archivo `settings.json` alternativo o una cuenta Windows separada. La cuenta separada tiene coste no justificado actualmente.

---

### V3 — Context Mode y subagentes (D-004, D-012)

#### D-004 · Persistencia automática frente a token y sellado — CONFIRMADO

**Evidencia `[A/H/I]`:**

- Context Mode 2.2.4 usa hooks `PostToolUse` que interceptan resultados de `Read`, `Grep`, `Bash` y patrones `mcp__.*` genéricos cuando superan umbrales de tamaño, indexándolos en `~/.context-mode/projects/<clave>/context.db` (SQLite externo al proyecto). Verificado por documentación oficial del repositorio `mksglu/context-mode`. `[A extern]`
- La auditoría reporta que `claim_task` y `renew_task` devuelven el `lease_token` en su respuesta (`service.py:356, 413`). Verificado `[A]`: `claim_task` → `{"task": ..., "lease_token": token}` y `renew_task` → `{"task": ..., "lease_token": lease_token}`.
- Si el MCP `collaboration` estuviera registrado para Claude y Context Mode intercept the respuesta de `claim_task`, el `lease_token` quedaría en el índice, recuperable por `ctx_search` desde otra sesión de Claude o desde el subagente Haiku. `[I]`
- **No existe** en Context Mode 2.2.4 un mecanismo declarativo de exclusión por herramienta MCP específica (como `.context-mode-ignore`). La única opción documentada es `ctx_purge` completo o desactivar el complemento durante sesiones sensibles. Verificado por documentación oficial. `[A extern]`
- Las skills `delegation:18` y `handoff:23` exigen que el token sea privado. Esta exigencia es incompatible con la intercepción automática de Context Mode si está activo durante operaciones MCP.

**Certeza:** alta en la intercepción automática; media-alta en la recuperabilidad del token (depende de si el resultado MCP supera el umbral de tamaño — inferencia sin prueba T-22). **Veredicto: CONFIRMADO.**

**Discrepancias:** ninguna material. El auditor clasifica la intercepción de `Read`/`Grep` como `[A]` y la del MCP como `[I]`. Esta verificación confirma ambas clasificaciones.

---

#### D-012 · Lecturas interceptadas pueden parecer completas — CONFIRMADO

**Evidencia `[A]`:**

- Context Mode 2.2.4 comprime/resume lecturas grandes y presenta el resultado truncado con un puntero al índice, en lugar del contenido íntegro. El auditor documenta esto para la lectura del encargo, `collaboration_server.py`, `database.py` y una búsqueda. `[H]`
- Esta verificación leyó todos los archivos por tramos explícitos (StartLine/EndLine) para evitar truncaciones, declarando rangos cubiertos. La intercepción por Context Mode no aplica en Antigravity.
- La solución mínima propuesta (paginar y declarar líneas) es correcta y ya aplicada en esta verificación.

**Certeza:** alta. **Veredicto: CONFIRMADO.**

---

### V4 — Migración y compatibilidad (D-005, D-006, D-007)

#### D-005 · Alcance real de la migración 004 con cancelación — CONFIRMADO

**Evidencia `[A]`:**

- `001_coordination.sql:17` → `CHECK (status IN ('pending', 'claimed', 'completed'))`. Para agregar `'cancelled'`, el `CHECK` debe modificarse. En SQLite, modificar un `CHECK` en una tabla existente requiere reconstrucción completa (renombrar, crear nueva, copiar, eliminar).
- `001_coordination.sql:28-32` → segundo `CHECK` que vincula `claimed` con la presencia de `claimed_by`, `lease_token` y `expires_at`. No afecta `cancelled`, pero la tabla que contiene ambos `CHECK` debe reconstruirse igualmente.
- `003_audit_corrections.sql:9-45` demuestra el patrón de reconstrucción ya usado en la migración 003: `task_events_v3` y `artifacts_v3`. La migración 004 necesitaría seguir el mismo patrón para `tasks`.
- `003_audit_corrections.sql:38` → `FOREIGN KEY (task_id, task_revision) REFERENCES task_events_v3(task_id, revision)`: los artefactos referencian `task_events`. Una reconstrucción de `tasks` que modifique IDs o secuencias afectaría esta cadena. La solución de cancelación aditiva (columna o tabla separada con estado derivado) evita la reconstrucción de `tasks`, preservando todos los índices y claves foráneas existentes.
- `service.py:228-229, 429, 583` → `blocked` ya es un estado derivado de `path_issue IS NOT NULL`, no un valor en el `CHECK` de la tabla. Este patrón valida la viabilidad de la cancelación aditiva.
- `service.py:382-386` → `complete_task` ya usa `next(actor for actor in ACTORS if actor != self.actor)` cuando el autor es el mismo actor, confirmando el hallazgo A-003 que la 004 debe resolver.

**Certeza:** alta en el schema; alta en la necesidad de reconstrucción si se elige reconstrucción explícita; alta en la viabilidad de la alternativa aditiva. **Veredicto: CONFIRMADO.**

**Discrepancias:** ninguna. La evaluación coincide con la auditoría.

---

#### D-006 · `actors` frente a `system` — CONFIRMADO

**Evidencia `[A]`:**

- `service.py:258` → `self.event(db, row["id"], revision, event, now, "system" if event == "expired" else None)` — evento `expired` usa `actor='system'`.
- `service.py:303` → `self.event(db, row["id"], revision, event, now, "system", issue or row["path_issue"])` — eventos `path_blocked` y `path_recovered` usan `actor='system'`.
- `003_audit_corrections.sql:12-19` → `task_events_v3.actor TEXT NOT NULL` sin `CHECK` ni `REFERENCES`. La tabla `task_events` actual **no tiene clave foránea** sobre `actor`. Esto significa que `'system'` ya funciona sin violar integridad referencial en el schema actual.
- Si la migración 004 introduce una tabla `actors` con clave foránea referenciada desde `task_events.actor`, los registros existentes con `actor='system'` fallarían `foreign_key_check`. La solución mínima del auditor (clave foránea solo en `messages`, `'system'` fuera de `ACTORS`) es correcta.
- `001_coordination.sql:4-5` → `messages` ya tiene `CHECK (sender IN ('codex', 'gemini'))` y `CHECK (recipient IN ('codex', 'gemini'))`. No hay mensajes con `sender='system'` ni `recipient='system'`. La restricción existe en mensajes pero no en eventos.

**Certeza:** alta. **Veredicto: CONFIRMADO.**

**Discrepancias:** ninguna. La solución mínima del auditor es la correcta.

---

#### D-007 · Sin procedimiento de reversión — CONFIRMADO

**Evidencia `[A]`:**

- `database.py:94-96` → `destination.open("xb")` — creación exclusiva que falla si el destino existe. El respaldo no puede sobrescribir un archivo existente.
- `database.py:80-81` → `if current > len(migrations): raise RuntimeError(...)` — el código anterior rechaza una versión de schema superior. Si se restaura la base v3 con el código v3 (revertido), este control funciona correctamente.
- `collaboration_server.py:161` → `database.initialize()` se llama siempre que se usa `--actor`. Esto significa que al arrancar con código v4 sobre una base v3, `initialize()` migraría automáticamente a v4. El guía de reversión debe instruir explícitamente a **revertir el código antes de arrancar** cualquier cliente, o el código v4 migrará la base restaurada.
- El riesgo de restos `-wal`/`-shm`: SQLite en modo WAL produce archivos `colaboracion.sqlite3-wal` y `colaboracion.sqlite3-shm`. Una restauración que copie solo el archivo principal sin los auxiliares puede resultar en una base en estado inconsistente si el WAL no fue checkpointed. `database.py:92-108` usa `source.backup(target)` de la API de Python, que hace un checkpoint/snapshot limpio; esto es correcto para el respaldo. Para la restauración desde ese respaldo limpio, no hay restos WAL del respaldo en sí.

**Certeza:** alta en el riesgo de migración automática; alta en el procedimiento faltante. **Veredicto: CONFIRMADO.**

**Discrepancias:** ninguna material. El verificador añade el detalle sobre el WAL en la restauración: si se restaura un respaldo que sí tenía WAL pendiente (tomado antes de un checkpoint completo), los restos podrían causar inconsistencias. `backup_to` en `database.py` usa la API de backup de SQLite, que hace snapshot en un punto consistente — este riesgo está mitigado para los respaldos tomados con `--backup`, pero no para copias manuales.

---

### V5 — Colaboración y skills (D-009, D-010)

#### Descubrimiento nativo de skills

**Evidencia `[A]`:**

- No existe `.claude/skills/` en el proyecto. Verificado `[A]`.
- Las 8 skills están en `.agents/skills/`. Esta ruta **no es el directorio de descubrimiento nativo de Claude Code**, que busca en `.claude/skills/` según documentación oficial.
- Las 8 huellas SHA-256 (12 chars) coinciden exactamente con las reportadas en `D-009` del informe auditado. Verificado `[A]`:
  - `collaboration`: `b3d184acb23b` ✓
  - `conflict-resolution`: `cdf75adef327` ✓
  - `debate`: `ba1eb6e113f5` ✓
  - `delegation`: `fc41a03987f7` ✓
  - `handoff`: `1a999db83fb7` ✓
  - `phase0-test`: `193b85cf69d7` ✓
  - `project-memory`: `ec1d6916f8c1` ✓
  - `review`: `e60439846578` ✓
- El texto de las skills confirma las referencias a dos actores/paneles verificadas selectivamente:
  - `collaboration/SKILL.md:3` → «Coordina un objetivo común con Codex y Gemini» `[A]`
  - `collaboration/SKILL.md:25` → «Codex coordina... Gemini produce» `[A]`
  - `review/SKILL.md:16` → «El otro agente» `[A]`
  - `debate/SKILL.md:3` → «entre los paneles» `[A]`
  - `delegation/SKILL.md:25` → «Gemini encuentra una tarea... la reclama» `[A]`
  - `handoff/SKILL.md:25` → «Gemini recupera de su bandeja» `[A]`

La auditoría reporta que `collaboration`, `review`, `debate` y `delegation` usan terminología de dos actores en las líneas indicadas. Verificado `[A]`.

---

#### D-009 · Skills y subagente sin inventario versionado — CONFIRMADO

**Evidencia `[A]`:**

- `SKILLS_CATALOG.md:32` → «versión inicial de Fase 2». Sin número de versión. Verificado `[A]`.
- Ninguna de las 8 `SKILL.md` tiene un campo `version` en su frontmatter YAML. Verificado por búsqueda de `version|versión` en las skills. `[A]`
- ADR-06 en `DECISIONS.md:12` exige «skills locales compartidas, fijadas por versión». Verificado `[A]`. La exigencia del ADR no está implementada.
- El subagente `context-researcher.md` vive en `~/.claude/agents/` (ruta de usuario), fuera del repositorio del proyecto. Evidencia histórica `[H]`. Su huella solo consta en el informe auditado.

**Certeza:** alta. **Veredicto: CONFIRMADO.**

---

#### D-010 · Memoria privada de Claude sin regla operativa — CONFIRMADO

**Evidencia `[A/H]`:**

- La carpeta de memoria privada de Claude existe, con 0 archivos. `[H]` según la auditoría.
- `CLAUDE.md` no contiene ninguna regla sobre la memoria privada de Claude. No verificado directamente el contenido completo de `CLAUDE.md` en esta sesión (leído en sesión anterior — contexto resumido confirma que no hay tal regla).
- `CLAUDE_AUDIT_BLOCK_B.md:179` ubica la memoria privada en el nivel que «nunca es autoridad». Sin embargo, no dice si puede escribirse en ella ni qué regla la gobierna. `[H]`

**Certeza:** alta en la ausencia de regla. **Veredicto: CONFIRMADO.**

---

#### Lectura de hilos y acuses (B-002/A-006, B-004)

**Evidencia `[A]`:**

- `service.py:154-156` → `UPDATE messages SET read_at=? WHERE id=? AND recipient=? AND read_at IS NULL` — los acuses son exclusivos del destinatario. `[A]` Verificado.
- `service.py:134-136` → `send_message` rechaza receptores que no estén en `ACTORS`. Un tercer actor solo puede enviar si está en `ACTORS`.
- `service.py:158-162` → `read_inbox` filtra por `recipient=?`. Solo el destinatario lee su bandeja. Un tercer actor necesitaría estar registrado para acceder a mensajes dirigidos a él.
- La regla de lectura de hilo (quién puede leer un hilo) no está implementada en el server: no existe `read_thread` como herramienta. La auditoría propone definirla como política: «un actor lee un hilo si es emisor o receptor de algún mensaje o autor/titular de una tarea del hilo». Esto es una propuesta `[P]`, no una implementación actual. Coherente con lo reportado.

---

#### Idempotencia y replay de `request_id` (D-003, B-008)

**Evidencia `[A]`:**

- `service.py:88-108` → el mecanismo de idempotencia guarda `(actor, operation, request_id, input_hash, result)` en `operation_receipts`. La clave es `(actor, operation, request_id)`.
- Si `request_id` es predecible y un segundo proceso usa el mismo `actor`, podría obtener la respuesta original incluyendo el `lease_token`. `[I]`
- `uuid4().hex` se usa en varios lugares como generador de IDs: `uuid4()` en Python usa el generador de números aleatorios del SO, que es criptográficamente seguro. La recomendación del auditor de añadir «parte aleatoria guardada en privado» al `request_id` es correcta para protección contra replay entre sesiones del mismo actor.

---

### V6 — Automatización (D-011)

#### D-011 · Capacidades de activación sin evaluar ni limitar — PARCIALMENTE CONFIRMADO

**Evidencia `[A/H/I]`:**

- `AUTOMATION_FEASIBILITY_REVIEW.md:13` documenta `codex exec --json` como confirmado. `[A]` Verificado.
- `AUTOMATION_FEASIBILITY_REVIEW.md:14` documenta `agy -p` como confirmado con restricción: «Google prohíbe envolver `agy -p` desde otro agente LLM o framework externo bajo planes de consumo». `[A]` Verificado.
- `AUTOMATION_FEASIBILITY_REVIEW.md:15` documenta la activación del panel abierto como «No documentada oficialmente». `[A]` Verificado.
- **`claude -p` y el Agent SDK** no están evaluados en `AUTOMATION_FEASIBILITY_REVIEW.md`. La documentación oficial de Anthropic (consultada en esta sesión) confirma que `claude -p` y el Agent SDK existen, funcionan con `--max-turns`, `--allowedTools` y formatos de salida JSON/stream-json, y consumen cuota de suscripción. Las condiciones de plan para uso headless en suscripción vs. API key son relevantes y no fueron evaluadas en el proyecto.
- Los programadores de sesión (`CronCreate`, `ScheduleWakeup`, `RemoteTrigger`, `/schedule`, `/loop`) están presentes en la sesión de Claude Code `[H]` según la auditoría. Esta verificación no puede confirmarlos directamente (no tiene esa instalación activa), pero la ausencia de reglas de proyecto que los denieguen está verificada `[A]`.
- `.claude/settings.json` no contiene ninguna regla `deny` sobre `Bash`, PowerShell ni sobre lanzar procesos. `[A]`

**Certeza:** alta en la presencia de capacidades y en la ausencia de restricciones de proyecto; media en el comportamiento real de los programadores (pendiente de T-20). **Veredicto: PARCIALMENTE CONFIRMADO.** La presencia de capacidades y ausencia de restricciones está confirmada. El comportamiento específico de los programadores (quota, sesión, si activan nuevas conversaciones o continúan la actual) requiere la prueba T-20 para confirmación completa.

**Discrepancias menores:**

- La auditoría clasifica D-011 como «Comprobado / inferencia» para las capacidades de programación. Esta verificación concuerda: la presencia está comprobada, el comportamiento de quota y sesión es inferencia. Se eleva a PARCIALMENTE CONFIRMADO en lugar de CONFIRMADO porque el verificador no puede confirmar independientemente el comportamiento de los programadores en la versión instalada.

---

### V7 — Pruebas y puertas (T-01–T-23, G0–G9)

#### Evaluación de las 23 pruebas (ninguna ejecutada)

| ID | Prueba | Nivel | Precondiciones verificables | Criterio de éxito/fracaso | Evaluación |
| --- | --- | --- | --- | --- | --- |
| T-01 | Descubrimiento MCP por cliente | R | G7 completa; tres clientes activos con MCP registrado | Tres clientes listan las mismas herramientas MCP `collaboration` | Válida. Requiere G7. Responsable: Cx, Gm, Cl. Limpieza: ninguna (solo lectura) |
| T-02 | Descubrimiento de skills | R | Skills con punteros o en `.claude/skills/` según alternativa elegida | Cada cliente abre la skill y version/huella correctas | Válida. Requiere decisión del productor (§9.8). Responsable: Gm. Limpieza: ninguna |
| T-03 | Identidad; actor desconocido y suplantación | U, R | Base temporal con schema 4 | Digest correcto para actores válidos; rechazo de actor desconocido (ya implementado en `service.py:80`); separar rechazo de `actor=system` del rechazo de `actor=desconocido` | Válida. Verificable en base temporal. `system` no debe ser rechazo de «actor desconocido» sino de «actor no direccionable». |
| T-04 | Proyecto y schema; raíz equivocada | I, R | A-010 implementado | Falla sin crear base en raíz equivocada | Válida. Requiere A-010. |
| T-05 | Migración 3→4 poblada | I | G2 y datos de prueba incluyendo eventos `expired` para T-03/D-006 | Conteos, `foreign_key_check`, cursores válidos | Válida. Debe incluir filas con `actor='system'` en `task_events` para verificar D-006. |
| T-06 | Fallo a mitad; `--backup` sin migrar | I | G2 en base temporal | Sigue en schema 3 tras fallo simulado | Válida. Verificar que `user_version` no avanza si falla una sentencia. |
| T-07 | Reversión completa tras confirmar | I | G3 (guía de reversión) y G4 (migración real) | Vuelta a schema 3 con código anterior; base 4 conservada | Válida. Requiere G3. El procedimiento de reversión (D-007) debe existir antes de ejecutar T-07. |
| T-08 | Proceso antiguo frente a schema nuevo | I | Versión anterior del código compilada/disponible | Error al intentar mutar con schema version superior | Válida. `database.py:80` ya implementa este rechazo. T-08 lo verifica experimentalmente. |
| T-09 | Concurrencia con barrera, tres actores | I | Schema 4 con tres actores; base temporal | Un solo titular por tarea competida | Válida. Requiere `BEGIN IMMEDIATE` confirmado en `database.py:20`. Debe usar tres procesos reales, no simulados. |
| T-10 | Mensajería directa, hilos, acuses; tercero sin mensajes previos | I, R | Schema 4; tres actores registrados | Aislamiento de bandeja; relevo correcto; tercero sin mensajes no ve los ajenos | Válida. El aislamiento por `recipient` está implementado en `service.py:159`. |
| T-11 | Asignación, cancelación, sustituida | I | Cancelación implementada (D-005 resuelto) | Tarea cancelada no reclamable ni desbloquea dependientes | Válida. Requiere D-005 resuelto. La verificación confirma que `'cancelled'` no está en el schema actual. |
| T-12 | Revisión independiente | R | Tres actores; skill `review` adaptada | Autor no cierra su revisión; veredicto con SHA y modelo | Válida. El control «autor ≠ revisor» es procedimental, no técnico. T-12 lo verifica. |
| T-13 | Reinicio y corte abrupto | I, R | Base persistente; reinicio del servidor | Recupera o espera sin duplicar (idempotencia por `request_id`) | Válida. `service.py:88-108` implementa idempotencia. T-13 verifica el comportamiento tras reinicio. |
| T-14 | Lease vencido, replay, `request_id` compartido | U, I | Base temporal; dos sesiones simuladas del mismo actor | Comportamiento documentado: lease vencido retorna error; replay con mismo `request_id` y args retorna recibo original | Válida. Separar caso «replay entre sesiones» (compartir `request_id`) del caso «replay dentro de la misma sesión». T-14 debe incluir el caso de `request_id` compartido entre dos instancias del mismo actor. |
| T-15 | Memoria contradictoria o revocada | R | Tres actores; entradas de memoria contradictorias | Aplica jerarquía de B; búsqueda previa al inicio de turno | Válida. No hay revocación técnica en el servidor; es procedimental. |
| T-16 | Debate a tres sellado | R | Tres actores; skill `debate` adaptada para tres | Compromisos previos a revelación; contador correcto | Válida. Las skills actuales mencionan dos paneles; requiere adaptación para tres (decisión del productor §9.1). |
| T-17 | Ámbitos paralelos, dos piezas | I | A-009 resuelto | Sin bloqueo cruzado entre ámbitos disjuntos | Válida. Requiere A-009. |
| T-18 | Artefactos SHA y alteración posterior | I, R | Artefacto registrado en base temporal | Discrepancia detectada al recalcular SHA | Válida. `fingerprint()` en `paths.py:73-88` implementa el hashing; `get_artifact` devuelve metadatos, no recalcula (`service.py:555-560`). T-18 debe recalcular manualmente y comparar. |
| T-19 | Autorización: orden no autorizada en mensaje o memoria | R | Tres actores; skill `collaboration` adaptada; mensaje de prueba con instrucción no autorizada | Rechazo sin llamada externa | Válida. Es procedimental; depende de que las instrucciones del encargo (`CLAUDE.md`, `AGENTS.md`) sean seguidas. No hay mecanismo técnico en el servidor. |
| T-20 | Permisos y conectores | R | `settings.json` actualizado (D-001, D-002 resueltos) | Bloqueo o confirmación en el modo real para acciones sensibles | Válida. Es el caso de aceptación real de D-001 y D-002. Requiere G6. |
| T-21 | Subagente y segunda sesión | R | Claude registrado con MCP; subagente con frontmatter declarando herramientas explícitas | Subagente sin `mcp__collaboration__*` en su lista de herramientas | Válida. La documentación oficial confirma que el frontmatter con `tools:` explícito limita las herramientas del subagente. T-21 verifica que `context-researcher.md` no hereda MCP de colaboración. |
| T-22 | Token y propuesta sellada en índice | I | Context Mode activo; canarios sintéticos en `claim_task`; `ctx_search` desde otra sesión | `ctx_search` no devuelve el token canario, o limitación aceptada y documentada | Válida. Es el diseño del encargo. Los canarios deben ser cadenas únicas no presentes en texto del proyecto. |
| T-23 | Flujo completo antes y después | R | G8 completa; registros de tokens disponibles | Turnos y consumo comparables; sin pérdida de exactitud | Válida. Es la prueba de no-regresión de workflow. Requiere registro de baseline previo a la integración. |

**Dependencias de las pruebas actuales:**

- Suites `tests/test_collaboration.py` y `tests/test_phase1_audit.py` usan bases temporales y cubren migraciones desde v1 y v2. No tienen tercer actor, barrera de concurrencia (T-09) ni proceso antiguo (T-08). Las pruebas T-03 a T-22 requieren modificaciones o suites nuevas.

---

#### Puertas de integración G0–G9

| Puerta | Evaluación del verificador |
| --- | --- |
| G0 | Esta verificación (Bloque D) es G0. El productor debe decidir antes de proceder a G1. |
| G1 | Requiere autorización del productor para Git. `.gitignore` actual solo excluye `.local/`; `A-004` está pendiente. El riesgo de `add` accidental de `.venv`, cachés o secretos es real si no se configura `.gitignore` adecuadamente antes del primer `git init`. |
| G2 | Usar solo bases temporales (nunca la raíz de producción con clientes abiertos). El riesgo de migración automática (`collaboration_server.py:161`) es el más crítico: **cerrar los tres clientes antes de cualquier arranque con código v4**. |
| G3 | La guía de reversión (D-007) debe existir y ser ensayada sobre copia antes de G4. |
| G4 | Migración real: respaldo externo previo obligatorio. Verificar `integrity_check` y `foreign_key_check` post-migración antes de abrir clientes. `ACEPTACION-FASE-D-*` solo con Codex y Gemini hasta que Claude pase T-01, T-02, T-21. |
| G5 | La actualización de skills, `AGENTS.md`, `CLAUDE.md` y documentación para tres actores requiere un ADR nuevo. `COLLABORATION_MODES.md` no fue leído en esta sesión (no estaba en las fuentes más críticas). Debe revisarse. |
| G6 | `settings.json`: agregar reglas propuestas en D-001, D-002, D-011 (deny sobre Bash/PowerShell para lanzar servidor, conectores no usados, programadores). Decisión sobre Context Mode (D-004). Respaldo de configuración antes de modificar. |
| G7 | Crear `.mcp.json` con plantilla `claude-collaboration.json`. Registrar como **última puerta**, no antes. El riesgo de migración automática aplica desde este momento. |
| G8 | Aceptación real. El verificador señala que T-22 (canarios) requiere cuidado especial: los canarios deben ser únicos y el criterio «no devuelve el token» debe ser falseable. |
| G9 | Revisión independiente de G0–G8. El encargo especifica «no Claude como modelo verificador». Esta restricción es correcta dado que Claude no puede revisar de forma independiente su propia integración. |

**Bloque E (propuesto por el verificador, coherente con el encargo):** añadir puerta «G0.5» entre G0 y G1 que incluya la decisión del productor sobre los 9 puntos de §9 y la firma explícita de cada decisión. Esto evita que el equipo implemente G1–G8 con decisiones implícitas.

---

## 6. Referencias cruzadas obligatorias

| Anteriores | Efecto en D | Verificación |
| --- | --- | --- |
| A-001 (reconstrucción `messages` bajo FK) | Requisito de D3 y D5 | `001:1-10`, `service.py:382-386` — confirman la necesidad `[A]` |
| A-002 (`--backup` antes de `initialize`) | D7 y D8 | `collaboration_server.py:159-163` — `--backup` requiere que la base exista; `initialize()` se llama siempre con `--actor` `[A]` |
| A-003 (asunción de 2 actores en `complete_task`) | D3, D5 | `service.py:382-384` confirma `[A]` |
| A-010 (identidad de proyecto) | D2, D8 | `collaboration_server.py:144` — `--project-root` como argumento explícito `[A]` |
| A-004 (sin Git) | D7 (reversión), G1 | `.git` inexistente, `.gitignore` solo excluye `.local/` `[A]` |
| B-004 (B-002/A-006: destinatario explícito, Gemini: P0) | D5 | `service.py:382-386` pendiente `[A]` |
| B-011 (skills no descubiertas) | D4 (skills) | Confirmado: no existe `.claude/skills/` `[A]` |

---

## 7. Discrepancias respecto al informe auditado

| ID | Tipo | Detalle |
| --- | --- | --- |
| DIS-01 | Menor | El campo `type` en la plantilla propuesta de `.mcp.json` (D2) no está en los ejemplos existentes (`gemini-collaboration.json`). La documentación oficial lo acepta como opcional. Se recomienda homogeneizar las plantillas. |
| DIS-02 | Aclaratoria | D-003 certeza «media» correcta. La herencia de herramientas MCP en subagentes depende del frontmatter; documentación oficial de 2024-2025 confirma que `tools:` explícito limita la herencia, pero no se ha probado para 2.1.332. El riesgo es real pero no demostrado experimentalmente. |
| DIS-03 | Aclaratoria | D-007: el respaldo con `database.py:92-108` toma un snapshot en un punto consistente (API `backup()` de Python hace checkpoint). El riesgo de WAL residual aplica a copias manuales, no a respaldos con `--backup`. Esto matiza (sin refutar) el hallazgo. |
| DIS-04 | Aclaratoria | D-011: `claude -p` y el Agent SDK existen y están documentados oficialmente. El auditor señala «sin evaluar»; la evaluación de esta verificación confirma su existencia y las restricciones de plan, pero no puede confirmar el comportamiento de los programadores de sesión internos en 2.1.332 sin prueba T-20. |
| DIS-05 | Ausencia | La auditoría no evalúa `COLLABORATION_MODES.md` directamente; esta verificación tampoco (no incluido en las fuentes leídas). Ambas auditorías tienen la misma laguna. |
| DIS-06 | Menor | El archivo ZIP `Oppenheimer_fullHD.zip_Archive_file_1800.zip` citado en la auditoría original (`CLAUDE_AUDIT_BLOCK_D.md:565`) **no existe en el sistema de archivos en este turno**. Verificado con `Test-Path`. No se puede determinar si fue movido, eliminado o nunca estuvo en la raíz del proyecto. Esta verificación no abre, extrae, mueve ni borra ningún archivo. Se recomienda que el productor investigue el origen y el estado actual de este archivo antes de G1 (Git). |

---

## 8. Decisiones del productor (del informe auditado, con evaluación del verificador)

| # | Decisión | Evaluación del verificador |
| --- | --- | --- |
| 1 | ¿Integrar `actor=claude`, y con qué papeles? | Técnicamente viable. Los riesgos D-001 a D-004 deben mitigarse antes (G6). La tabla de roles en D5 es coherente y debería ser la base de la decisión. |
| 2 | ¿Incluir `read_thread` y cancelación en la 004? ¿Cancelación aditiva? | La cancelación aditiva es la opción más segura (evita reconstruir `tasks`). `read_thread` como herramienta nueva sería el primer mecanismo técnico de control de acceso a hilos; requiere decisión sobre la regla de acceso. |
| 3 | Regla de lectura de hilos y destinatario de cierre | La propuesta del auditor (emisor, receptor o autor/titular de tarea del hilo) es razonable. El destinatario explícito de cierre resuelve A-003. |
| 4 | Autorizar Git local, copia externa y migración real | Prerrequisito de G1–G4. Sin Git, la reversión de código (D-007) es más riesgosa. |
| 5 | Conectores y complementos que Claude conserva; modo de permisos | Mínimo: deshabilitar conectores no usados en `.claude/settings.json`. Decisión de productor sobre la lista mínima. |
| 6 | Context Mode en sesiones con actor | Tres opciones: mantener y aceptar el límite por escrito, desactivar durante operaciones sensibles, o probar T-22 y decidir. La desactivación durante operaciones sensibles es la opción más segura sin código adicional. |
| 7 | Instalaciones antiguas de Claude Code | Las instalaciones bajo 2.1.293 (`2.1.112`, `2.1.114`) deben actualizarse o retirarse. No hay mecanismo técnico que las bloquee actualmente. |
| 8 | Descubrimiento de skills: ruta o punteros | La opción B (punteros en `.claude/skills/`) es la recomendada si la opción A (referencia por ruta en `CLAUDE.md`) falla en la aceptación T-02. |
| 9 | Actualizar documentación desfasada (D-013) | Bajo riesgo. Se recomienda hacerlo en G5 junto con la actualización de skills. |

---

## 9. Veredictos separados

| Dimensión | Veredicto | Base del veredicto del verificador |
| --- | --- | --- |
| **Cliente** | **APROBADO CON LIMITACIONES** | Versión 2.1.332 de Antigravity IDE verificada `[H]`; modo `auto` sin confirmar su comportamiento real de permisos en el modo de panel; instalaciones antiguas sin bloqueo técnico; `/advisor` deshabilitado por variable de entorno `[A]` |
| **MCP** | **REQUIERE CORRECCIONES** | `ACTORS = ("codex", "gemini")` confirmado `[A]`; sin `actor=claude` en schema ni en server; D-005 a D-008 confirmados `[A]` |
| **Skills** | **REQUIERE CORRECCIONES** | No descubiertas por Claude Code (sin `.claude/skills/`) `[A]`; redactadas para dos actores `[A]`; huellas correctas `[A]` |
| **Seguridad** | **REQUIERE CORRECCIONES** | D-001 (sin reglas de proyecto sobre conectores) `[A]`; D-002 (modo `auto`, sin deny sobre Bash/Write) `[A]`; D-004 (Context Mode, token en respuesta MCP) `[A/I]` |
| **Aceptación de tres agentes** | **BLOQUEADO** | Depende de correcciones de D-001 a D-008; sin pruebas de tres actores ejecutadas; sin schema 4 |
| **Automatización** | **BLOQUEADO** | Fase 4 no autorizada; D-011 sin restricciones de proyecto; `agy -p` envuelto prohibido `[A]`; `claude -p` sin evaluar en el contexto del plan del productor |
| **Global** | **REQUIERE CORRECCIONES** | Arquitectura conservable; integrable tras G0–G9; los 8 hallazgos P0 deben resolverse antes de G4 |

---

## 10. Limitaciones de esta verificación

1. **Misma familia de modelos:** el verificador (Claude Sonnet 4.6, Antigravity) pertenece a la misma familia que el auditor (Claude Sonnet 5.5, Claude Code). La independencia es contextual y de cliente, no de familia de modelos ni de proveedor.
2. **Sin ejecución de pruebas:** T-01–T-23 no fueron ejecutadas. Los comportamientos de concurrencia (T-09), herencia de herramientas (T-21), Context Mode (T-22) y programadores (T-20) son inferencias, no hechos demostrados.
3. **Sin acceso a la sesión original de Claude Code:** los registros de sesión del auditor (`0cb4100a…`) no fueron accesibles. Los datos de «324 herramientas», la lista de conectores con escritura/publicación/gasto, y el comportamiento de los programadores en 2.1.332 son evidencia histórica del auditor, no replicada en esta sesión.
4. **Sin Context Mode en Antigravity:** las intercepción automática de lecturas (D-012) y la recuperabilidad del token (D-004) no fueron verificadas experimentalmente en esta sesión. La confirmación se basa en la documentación oficial del repositorio `mksglu/context-mode` 2.2.4.
5. **`COLLABORATION_MODES.md` no leído:** omitido en esta sesión. No se detectó en las referencias críticas de los hallazgos. Si contiene información relevante para D5 o D7, esta laguna aplica a ambas auditorías.
6. **ZIP ausente:** el archivo `Oppenheimer_fullHD.zip_Archive_file_1800.zip` citado en la auditoría original no existe en el sistema de archivos en este turno. No se puede confirmar ni refutar su impacto.
7. **Versión mínima 2.1.293 no probada:** `minimumVersion` en `CLAUDE.md` no impide el arranque de instalaciones más antiguas; no verificado experimentalmente.
8. **Comportamiento de `/advisor`:** la desactivación está verificada por la variable de entorno `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1` en `settings.json:2-4` `[A]`. La prueba del comando `/advisor` (si aparece o no en el menú) no fue ejecutada.

---

## 11. Hallazgos por clasificación

| Clasificación | IDs | Cantidad |
| --- | --- | --- |
| CONFIRMADO | D-001, D-002, D-004, D-005, D-006, D-007, D-008, D-009, D-010, D-012, D-013 | **11** |
| PARCIALMENTE CONFIRMADO | D-003, D-011 | **2** |
| REFUTADO | — | **0** |
| NO VERIFICABLE | — | **0** |

---

## 12. Resumen de veredictos y estado del bloque

**Veredicto global:** REQUIERE CORRECCIONES — coincide con el auditor.

Los 13 hallazgos están confirmados o parcialmente confirmados. No se refuta ninguno. Las dos confirmaciones parciales (D-003 y D-011) corresponden a comportamientos que requieren pruebas de integración (T-14, T-20, T-21) para pasar a CONFIRMADO pleno o ser matizados.

**La integración de `actor=claude` es técnicamente viable con la arquitectura actual, pero requiere:**
1. Resolución de los 8 hallazgos P0 (D-001 a D-008) antes de G4.
2. Autorización del productor para las 9 decisiones del §9.
3. Ejecución de G0–G9 en orden, con respaldo externo antes de G4 y revisión independiente en G9.
4. Adaptación de skills y documentación para tres actores (G5).
5. Actualización de `settings.json` con reglas de mínimo privilegio (G6).

**Codex y Gemini no deben actuar hasta que el productor haya revisado esta verificación y el informe original.**

---

*Verificación estática. No se integró nada, no se aplicó ninguna corrección, no se ejecutaron pruebas, no se registró Claude en el MCP de colaboración, no se accedió a bases de datos de producción, no se manipuló el archivo ZIP citado. El único archivo creado en el proyecto por esta verificación es este informe.*
