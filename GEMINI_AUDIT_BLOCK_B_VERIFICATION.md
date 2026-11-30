# Verificación independiente · Auditoría Global Bloque B

- **Verificador:** `actor=gemini` (**Gemini Hydrogen**)
- **Documento auditado:** [CLAUDE_AUDIT_BLOCK_B.md](CLAUDE_AUDIT_BLOCK_B.md)
  - **Tamaño verificado en disco:** `40,480` bytes (coincide)
  - **SHA-256 verificado en disco:** `768bef87e0636372baaad40641c5f71b97ad2411d616904656a69361b48fcbd6` (coincide exactamente con la huella esperada)
- **Veredicto:** **`REQUIERE CORRECCIONES`** *(antes de integrar al tercer agente `claude`; la colaboración manual actual con dos agentes es **`APROBADO CON LIMITACIONES`** y la automatización futura sigue **`BLOQUEADO`**)*

---

## 1. Resumen ejecutivo

El diagnóstico del Bloque B realizado por Claude sobre el sistema de colaboración es sólido y preciso: las **7 skills compartidas** (`.agents/skills/`) están bien delimitadas, no presentan contradicciones internas graves y no requieren crear nuevas skills ni infraestructura adicional. Sin embargo, el protocolo documental asume implícitamente **dos agentes** y un **hilo de mensajes legible por todos** que el servidor MCP actual no implementa.

Tras contrastar los **18 hallazgos (`B-001` a `B-018`)** contra `AGENTS.md`, `CLAUDE.md`, `COLLABORATION_MODES.md`, `SKILLS_CATALOG.md`, `MCP_TOOLS_REFERENCE.md`, las 7 skills y `collaboration_mcp/`, se **confirman 17 hallazgos** y se **confirma parcialmente 1 (`B-006`)**, sin refutaciones. Se recomienda agrupar las correcciones técnicas de Bloque A y Bloque B en una única **migración `004`** (actores + `cancelled` + `read_thread` si pasa a P0) y una única pasada documental sobre `AGENTS.md` y las 7 skills.

---

## 2. Alcance y metodología

- **Verificación de integridad:** cálculo directo de tamaño y `SHA-256` sobre `CLAUDE_AUDIT_BLOCK_B.md` antes de iniciar.
- **Inspección directa:** lectura completa de `CLAUDE_AUDIT_BLOCK_B.md`, `AGENTS.md`, `CLAUDE.md`, `COLLABORATION_MODES.md`, `SKILLS_CATALOG.md`, `MCP_TOOLS_REFERENCE.md`, `DECISIONS.md`, `videos/arthur-morgan/PROJECT.md` y los 7 archivos `.agents/skills/*/SKILL.md`, contrastados con `collaboration_server.py` y `collaboration_mcp/service.py`.
- **Sin ejecución de código ni cambios:** no se modificaron skills, configuraciones, código ni bases de datos, y no se ejecutaron suites ni renders.

---

## 3. Fuentes consultadas

- Auditoría y verificación previas: [CLAUDE_AUDIT_BLOCK_B.md](CLAUDE_AUDIT_BLOCK_B.md), [CLAUDE_AUDIT_BLOCK_A.md](CLAUDE_AUDIT_BLOCK_A.md), [GEMINI_AUDIT_BLOCK_A_VERIFICATION.md](GEMINI_AUDIT_BLOCK_A_VERIFICATION.md).
- Reglas y skills: [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md), [COLLABORATION_MODES.md](COLLABORATION_MODES.md), [SKILLS_CATALOG.md](SKILLS_CATALOG.md), [MCP_TOOLS_REFERENCE.md](MCP_TOOLS_REFERENCE.md), y las 7 skills en `.agents/skills/{collaboration,debate,review,delegation,handoff,project-memory,conflict-resolution}/SKILL.md`.
- Referencias del proyecto: [DECISIONS.md](DECISIONS.md), [PHASE_2_FINAL_REPORT.md](PHASE_2_FINAL_REPORT.md), [PHASE_3_IMPLEMENTATION_PLAN.md](PHASE_3_IMPLEMENTATION_PLAN.md), [AUTOMATION_FEASIBILITY_REVIEW.md](AUTOMATION_FEASIBILITY_REVIEW.md), [videos/arthur-morgan/PROJECT.md](videos/arthur-morgan/PROJECT.md), [service.py](collaboration_mcp/service.py), [collaboration_server.py](collaboration_server.py).

---

## 4. Verificación individual de los 18 hallazgos

| ID | Estado | Evidencia directa | Sev. orig. → rec. | Prio. orig. → rec. | Solución / alternativa más sencilla | Certeza | Dep. Bloque A | Limitaciones |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **B-001** | **CONFIRMADO** | `AGENTS.md:3`, `COLLABORATION_MODES.md:3`, `collaboration/SKILL.md:3,16,25`, `debate/SKILL.md:3`, `review/SKILL.md:16`, `delegation/SKILL.md:25`, `handoff/SKILL.md:25`. *(Defecto documental ante 3 agentes).* | Alto → **Alto** | P0 → **P0** | Generalizar a *N* participantes y «revisor designado» en una sola pasada junto con `B-016` y `B-017`. | Alta | `A-003` | Inspección directa. |
| **B-002** | **CONFIRMADO** | `COLLABORATION_MODES.md:19`, `collaboration:16-17`, `debate:18`, `handoff:18` vs `service.py:158-163` y `MCP_TOOLS_REFERENCE.md:17-18`. *(Defecto de diseño/protocolo).* | Alto → **Alto** | P0 → **P0** | Inmediata: estado en `description` y artefactos. Definitiva (junto con `A-006`): `read_thread` de solo lectura por `conversation_id`. | Alta | `A-006` | Ver V3. |
| **B-003** | **CONFIRMADO** | `001_coordination.sql:12-33` solo tiene `title`, `description`, `priority`, `dependencies`, `scope_paths`, `worktree_ref`. *(Limitación de contrato).* | Alto → **Alto** | P0 → **P0** | Ficha mínima en `description`, **escalonada por nivel de complejidad** (no imponer 10 campos a consultas simples). | Alta | `A-006`, `A-007` | Ver V2. |
| **B-004** | **CONFIRMADO** | `001:17` (`pending`/`claimed`/`completed`), `service.py:340,591` (un dependiente se desbloquea con `status='completed'`). *(Defecto funcional).* | Alto → **Alto** | P1 → **P0** *(apoyado)* | Prohibir `complete_task` para anular; añadir estado `cancelled` (junto con `A-001`/`A-003` en la migración `004`). | Alta | `A-007` | Ver V4. |
| **B-005** | **CONFIRMADO** | `AGENTS.md:7,16` vs `CLAUDE.md:25`; `debate:18` («autoridad delegada» sin definir); ChatGPT no figura en `AGENTS.md`. *(Defecto documental).* | Medio → **Medio** | P0 → **P0** | Matriz de autonomía en `AGENTS.md` + separar **Autoridad** de **Evidencia** + línea `Autorización` en ficha. | Alta | `A-005` | Ver V5. |
| **B-006** | **PARCIALMENTE CONFIRMADO** | `review/SKILL.md:16-19,23` ya exige versión, SHA-256 y no editar lo ajeno, y Fase 2/3 usó veredictos en artefactos; pero faltan `reviewer` designado, bloqueo de autoaprobación, contador persistente entre sucesoras y escala unificada. | Medio → **Medio** | P1 → **P0 (parcial)** | P0 documental: designar revisor ≠ autor en la ficha, registrar veredicto como artefacto y unificar escala de severidad. P1: listas factuales/creativas. | Alta | `A-006`, `A-007`, `A-008` | Ver V6. |
| **B-007** | **CONFIRMADO** | `debate/SKILL.md:16` pide formar postura antes de leer sin procedimiento de sellado ni distinción entre niveles de independencia. *(Limitación conocida).* | Medio → **Medio** | P1 → **P1** | Declarar exposición previa y modelo en cada veredicto; sellado SHA-256 solo en decisiones críticas/disputadas; no atribuir independencia cognitiva al hash. | Alta | `A-005` | Ver V6. |
| **B-008** | **CONFIRMADO** | `delegation/SKILL.md:18` («guarda en privado» el token); sin almacén persistente entre sesiones tras corte de cuota. *(Limitación conocida).* | Medio → **Medio** | P1 → **P1** | `release_task` en cierres ordenados, reservas cortas (300–900 s), checkpoints en disco y `request_id` derivable opcional en `handoff`. | Media-alta | `A-007`, `A-015` | Ver V7. |
| **B-009** | **CONFIRMADO** | `AGENTS.md:16` no ordena precedencia entre capas; `project-memory:29` deja visibles entradas antiguas. *(Defecto documental).* | Medio → **Medio** | P1 → **P1** | Incorporar jerarquía de 7 niveles en `AGENTS.md` y regla de cita de sustitución. | Alta | `A-011`, `A-020` | Context Mode es exclusivo de Claude. |
| **B-010** | **CONFIRMADO** | `search_memory` falta en `collaboration`, `delegation`, `handoff`, `review` y en `AGENTS.md:5-9`. *(Defecto documental).* | Medio → **Medio** | P1 → **P1** | Añadir consulta `search_memory` por tema en el inicio de turno de `AGENTS.md` (sin inflar cada skill). | Alta | `A-011` | Inspección directa. |
| **B-011** | **CONFIRMADO** | No existe `.claude/skills/`; `CLAUDE.md:9` hoy excluye a Claude; existen skills/herramientas de terceros cargadas en su entorno. *(Riesgo de integración).* | Medio → **Medio** | P0 → **P0** | Aclarar precedencia de `.agents/skills/<nombre>/SKILL.md` en `CLAUDE.md` y exigir prueba real de descubrimiento en Claude. | Media-alta | `A-003` | No se probó el runtime de Claude. |
| **B-012** | **CONFIRMADO** | `collaboration_server.py:139-143` no tiene vista de consola para el productor ni estado «en espera». *(Limitación funcional).* | Medio → **Medio** | P1 → **P1** | Inmediata: bloque obligatorio de cierre de turno. Futura: `--status` / `--inspect` de solo lectura. | Alta | `A-006`, `A-007` | Agrupable con `B-013`. |
| **B-013** | **CONFIRMADO** | `collaboration_server.py:139-141` exige `--actor`; `service.py:578-586` liga digest al actor y `next_tasks` no filtra colisiones de ámbito. *(Funcionalidad futura).* | Medio → **Medio** | P1 → **P1** *(antes de automatizar)* | Modo observador de solo lectura sin actor antes de Fase 4. | Alta | `A-005`, `A-022` | Fuera de alcance actual. |
| **B-014** | **CONFIRMADO** | `review/SKILL.md` no incluye verificación de fuentes/fechas ni derechos de uso de terceros. *(Mejora de dominio).* | Medio → **Medio** | P2 → **P2** *(antes de producción Arthur Morgan)* | Añadir criterios factuales y de derechos en `review/SKILL.md` (o referencia compartida) antes de guiones/ingesta. | Alta | `A-008` | — |
| **B-015** | **CONFIRMADO** | `debate/SKILL.md:16-18` sobre `send_message` 1:1 implica 6 envíos/ronda con 3 agentes. *(Limitación de eficiencia).* | Bajo → **Bajo** | P2 → **P2** | Publicar posturas como artefactos (o usar `read_thread` de `A-006`) + facilitar sin voto propio en decisiones críticas. | Media | `A-006` | Agrupable con `B-002`. |
| **B-016** | **CONFIRMADO** | Límites y reglas de reserva repetidos entre `AGENTS.md` y 4 skills (`AGENTS.md:15-16`, `debate:16`, `review:23`, `delegation:18`, `handoff:23`, `conflict-resolution:21`). *(Mejora de mantenimiento).* | Bajo → **Bajo** | P2 → **P2** | Centralizar reglas permanentes en `AGENTS.md` y referenciarlas al editar `B-001`. | Alta | — | Agrupable con `B-001`. |
| **B-017** | **CONFIRMADO** | `SKILLS_CATALOG.md:32` marca pendiente la aceptación en paneles (ya cerrada) y `:42` enlaza `ARCHITECTURE_V2.md`. *(Desfase menor).* | Bajo → **Bajo** | P3 → **P3** | Actualizar junto con `B-001`. | Alta | `A-020` | Agrupable con `B-001`. |
| **B-018** | **CONFIRMADO** | `PHASE_2_FINAL_REPORT.md:41` y `PHASE_2_ACCEPTANCE_TEST.md:7`: Fase 2 probó 2 actores (`codex`, `gemini`) y fixtures sintéticos. *(Hecho informativo).* | Info → **Info** | P1 → **P0 (puerta de aceptación)** | Ejecutar prueba compacta de aceptación con 3 actores (`codex`, `gemini`, `claude`) antes de dar por integrado a Claude. | Alta | `A-013` | Ver V6 y §9. |

---

## 5. Tabla consolidada de resultados y agrupación técnica

| Clasificación | Cantidad | IDs |
| --- | ---: | --- |
| **CONFIRMADO** | **17** | B-001, B-002, B-003, B-004, B-005, B-007, B-008, B-009, B-010, B-011, B-012, B-013, B-014, B-015, B-016, B-017, B-018 |
| **PARCIALMENTE CONFIRMADO** | **1** | B-006 |
| **REFUTADO / NO VERIFICABLE** | **0** | — |

**Grupos de implementación única (para evitar duplicar trabajo):**
- **Grupo 1 (Documentación 3 actores + reglas):** `B-001` + `B-005` + `B-009` + `B-010` + `B-016` + `B-017`.
- **Grupo 2 (Migración 004 + servidor):** `A-001` + `A-003` + `B-004`/`A-007` (`cancelled`) + `B-002`/`A-006`/`B-015` (`read_thread` si es P0).
- **Grupo 3 (Plantillas y revisión):** `B-003` + `B-006` + `B-012` (cierre de turno).
- **Grupo 4 (Aceptación de 3.er agente):** `B-011` + `B-018`.

---

## 6. Revisión de las verificaciones prioritarias (V1 a V7)

### V1. Skills y reglas compartidas (`B-001`, `B-011`, `B-016`, `B-017`)
- **Suficiencia y contradicciones:** las 7 skills son suficientes y no tienen contradicciones reales entre sí; sus 2,663 palabras totales son manejables. No se necesitan skills nuevas.
- **Generalización a *N* agentes:** sustituir «ambos paneles» / «el otro agente» por «los participantes» y «revisor designado».
- **Reparto entre `AGENTS.md`, `CLAUDE.md` y cada `SKILL.md`:**
  - En **`AGENTS.md`**: reglas permanentes (jerarquía de fuentes, matriz de autonomía/autorización, inicio/cierre de turno incluyendo `search_memory`, propiedad editorial, límites por defecto de rondas/ciclos y reglas de reservas/tokens).
  - En cada **`SKILL.md`**: únicamente el procedimiento específico de ese modo, referenciando `AGENTS.md` sin duplicar listas de reglas.
  - En **`CLAUDE.md`**: mantener `@AGENTS.md`, reglas propias de modelos/Context Mode de Claude y **orden explícita de precedencia** de `.agents/skills/<nombre>/SKILL.md` por ruta frente a cualquier skill homónima de terceros o plugins.
- **Evidencia faltante para Claude:** leer `SKILL.md` por instrucción no prueba descubrimiento nativo; se requiere una prueba de aceptación en sesión real de Claude comprobando que identifica y abre las 7 skills del estudio y no activa workflows de terceros conflictivos.

### V2. Contrato de delegación (`B-003`, `A-007`)
- La ficha de 10 puntos propuesta por Claude es completa, pero **no debe aplicarse con igual peso a todas las tareas**:
  - **Campos estructurados en MCP:** `title`, `dependencies`, `scope_paths`, `worktree_ref`, `conversation_id` (y futuro `assignee` opcional).
  - **Campos en `description` según complejidad:**
    1. *Consulta sencilla / Investigación:* `Objetivo`, `Alcance`, `Criterio de cierre`, `Autorización`.
    2. *Implementación / Revisión:* añade `Entradas (ID/huella)`, `Entregables`, `Criterios verificables`, `Responsable y Revisor designado`.
    3. *Operación de alto riesgo (migraciones, instalaciones, cambios de esquema/config):* ficha completa + referencia explícita a la autorización del productor y condición de rollback.
- **Prevención de trabajo no autorizado:** regla en `delegation/SKILL.md`: una tarea sin `Autorización` y `Criterios` claros (o con contradicción entre `description` y `scope_paths`) **no se reclama**; el agente informa el hueco y espera corrección.

### V3. Comunicación compartida (`B-002`, `B-012`, `B-015`, `A-006`)
- La convención documental (estado en tareas y artefactos; mensajes como punteros) permite operar manualmente con limitaciones, pero **con 3 agentes eleva el riesgo de relevos ciegos** y obliga a reenvíos manuales.
- **Evaluación de `A-006` (P0 según ChatGPT):** añadir una herramienta acotada `read_thread(conversation_id, limit, after)` (o filtro autorizado por `conversation_id`) **manteniendo `read_inbox` aislado por `recipient` y los acuses `read_at` exclusivos del destinatario real**, resuelve simultáneamente `B-002`, el acceso del auditor (`A-006`), parte de `B-015` y evita difusión indiscriminada. Dado que ya habrá cambios de servidor/migración `004` antes de integrar a Claude, incluir `read_thread` es de coste bajo y recomendable.

### V4. Cancelación segura (`B-004`, `A-007`)
- **Comprobado:** hoy una tarea sustituida queda `pending` y reclamable; cerrarla con `complete_task` como «anulada» **desbloquea sus dependientes** (`service.py:340,591`), lo cual es peligroso. Reclamar solo por ID mitiga parcialmente en turnos manuales, pero no protege `get_project_digest().next_tasks` ni dependencias.
- **Apoyamos elevar la cancelación segura a P0** aprovechando la migración `004` ya obligatoria:
  - Añadir estado **`cancelled`** (terminal, **nunca** desbloquea `task_dependencies`, excluido de `next_tasks` y de `claim_task`).
  - Solo puede cancelarse si está `pending` (o por su autor/titular tras liberar o vencer; si hay reserva activa y completar/cancelar compiten, `BEGIN IMMEDIATE` + `expected_revision` serializan y el ganador deja estado terminal único).
  - La tarea sustituta referencia a la anulada en `description` (o `detail` en `task_events`), conservando trazabilidad completa.

### V5. Autorizaciones y autoridad (`B-005`)
- **Separación de ChatGPT (Jerarquía A: Autoridad para actuar vs. Jerarquía B: Evidencia sobre el estado real):** **totalmente válida y necesaria.** Evita que una decisión aprobada convierta en verdadero un dato técnico erróneo, y evita que una memoria o transcripción de otro agente conceda permisos de escritura.
- **Distinción operativa:** el **productor** tiene la única autoridad originaria sobre alcance, fases, gastos y acciones destructivas; **ChatGPT** (coordinador externo) propone planes y criterios; los **agentes** delegan dentro del ámbito ya autorizado; los permisos del cliente (`.claude/settings.json`) son controles locales por herramienta y las reservas MCP son consultivas.
- **Registro mínimo local:** añadir en `AGENTS.md` la matriz de autonomía unificada y exigir en la ficha de tarea la línea `Autorización: <productor/turno/fecha>` para todo encargo que cree código, modifique configuración o ejecute pruebas/renders.

### V6. Revisión independiente (`B-006`, `B-007`, `B-018`)
- Distinción clara: **independencia de identidad** (actor distinto), **de ejecución** (turno y reserva separados) y **de criterio** (formar postura sin leer la del autor; no demostrable por SHA-256).
- **Controles P0 antes de integrar a Claude:**
  1. Revisor designado en la ficha, **distinto del autor** (prohibida autoaprobación).
  2. Veredicto registrado como **artefacto** (citando ID y SHA-256 exacto de la versión revisada) mediante tarea dependiente.
  3. Escala única de severidad (`crítico`, `alto`, `medio`, `bajo`, `informativo`) y contador persistente de ciclos (máx. 2) en la ficha aunque se abra tarea sucesora.
  4. **Puerta `B-018`:** prueba compacta de aceptación con los **3 actores** (`codex`, `gemini`, `claude`).
- **Controles P1 (pueden esperar tras integrar):** checklists factuales/derechos (`B-014`) y procedimiento general de sellado SHA-256 en `debate/SKILL.md` (`B-007`).

### V7. Recuperación de reservas y handoff (`B-008`)
- Si una sesión se interrumpe antes de liberar (`handoff`), el `lease_token` privado se pierde y la reserva bloquea el ámbito hasta vencer (`900 s` por defecto, hasta `86400 s`).
- Mitigación inmediata sin código: usar reservas cortas (`300–900 s`), `release_task` en cierres planificados y checkpoints en disco dentro del ámbito. La convención de `request_id` derivable (`claim:<id>:<rev>`) permite recuperar el recibo por idempotencia si el mismo actor reintenta con argumentos idénticos, aunque debe documentarse junto con `A-015` (token almacenado en recibos).

---

## 7. Pruebas realizadas

1. **Verificación de integridad de `CLAUDE_AUDIT_BLOCK_B.md`:** `Get-Item` + `Get-FileHash -Algorithm SHA256` → `40,480` bytes, `768bef87e0636372baaad40641c5f71b97ad2411d616904656a69361b48fcbd6` (coincidencia exacta).
2. **Inspección cruzada directa** de los 7 `SKILL.md`, `AGENTS.md`, `CLAUDE.md`, `COLLABORATION_MODES.md`, `MCP_TOOLS_REFERENCE.md` y `service.py` (sin sondas destructivas ni ejecución de suites).

---

## 8. Discrepancias con Claude

1. **`B-006` (parcialmente confirmado):** `review/SKILL.md:16` ya exige citar versión y huella exacta y en Fase 2/3 se publicaron veredictos como artefactos; lo faltante es designación obligatoria de revisor ≠ autor, contador persistente entre sucesoras y escala unificada.
2. **Carga de la ficha `B-003`:** conviene escalonarla según complejidad de tarea para no burocratizar consultas simples.
3. **Prioridad de `B-004` y `B-018`:** elevar ambas a **P0** (ver §9) para aprovechar la migración `004` y cerrar la brecha de aceptación de 3 actores.

---

## 9. Evaluación de las prioridades propuestas por ChatGPT

- **`A-006` / `B-002` a P0 (`read_thread`):** **Apoyado** (bajo coste al tocar ya `collaboration_server.py` para 3 actores y evita relevos/auditorías a ciegas sin romper el aislamiento de `read_inbox`).
- **`B-004` (`cancelled`) a P0:** **Apoyado** (incluir el estado `cancelled` en la migración `004` evita una migración `005` posterior y elimina el riesgo de que `complete_task` desbloquee dependientes de tareas anuladas).
- **`B-006` (parcial) a P0:** **Apoyado** en sus controles documentales (revisor ≠ autor, veredicto como artefacto, escala unificada).
- **`B-018` (aceptación 3 actores) a P0:** **Apoyado** como puerta final antes de operar con Claude en producción.

---

## 10. Hallazgos adicionales

1. **Separación de roles de revisión vs. verificación:** como evidenció la propia verificación del Bloque A (`CLAUDE_AUDIT_BLOCK_B.md:159`), conviene que todo informe de verificación cite explícitamente el **SHA-256** del documento auditado en su cabecera (aplicado en este informe).

---

## 11. Correcciones imprescindibles antes de integrar Claude

1. **Bloque A (P0):** Git local (`A-004`), `--backup` sin migrar (`A-002`), migración `004` con `actors` + reconstrucción segura de `messages` (`A-001`, `A-003`), `project_uid` + `schema_version` (`A-010`).
2. **Código Bloque B elevado a P0 (en la misma migración `004`/entrega):** estado `cancelled` (`B-004`) y lectura acotada `read_thread` (`B-002`/`A-006`).
3. **Documentación unificada (P0):** actualizar `AGENTS.md` (3+ participantes, matriz de autonomía/jerarquía de fuentes `B-005`/`B-009`, `search_memory` al inicio `B-010`, cierre de turno `B-012`), `CLAUDE.md` (precedencia de `.agents/skills/` `B-011`) y ajustar las 7 skills (`B-001`, `B-003`, `B-006`, `B-016`, `B-017`).
4. **Aceptación de 3 actores (`B-011`, `B-018`):** probar descubrimiento de las 7 skills en Claude, mensajería/hilos entre los 3 actores, cancelación y revisión con veredicto en artefacto.

---

## 12. Recomendaciones antes de automatizar

- Implementar asignación (`assignee`), liberación administrativa (`A-007`), códigos de error estables (`A-022`), límites de tamaño (`A-012`), modo observador sin actor (`B-013`) y políticas de retención/revocación de memoria (`A-011`, `A-015`).

---

## 13. Limitaciones

- Verificación documental y estática; no se ejecutaron pruebas ni se abrió la sesión de Claude Code ni la base de producción.
- El apartado `V7` de la solicitud del usuario concluyó en «Revisa B-008.», por lo que se cubrió íntegramente `B-008` (recuperación de reservas y `handoff`) con base en `CLAUDE_AUDIT_BLOCK_B.md` y `handoff/SKILL.md`.

---

## 14. Veredicto final

**`REQUIERE CORRECCIONES`** *(antes de integrar a `claude` en el entorno MCP; la operación manual actual con dos agentes sigue **`APROBADO CON LIMITACIONES`** y la automatización futura permanece **`BLOQUEADO`**).*
