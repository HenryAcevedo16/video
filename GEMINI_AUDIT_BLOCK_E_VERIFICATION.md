# Verificación independiente — Bloque E: plan maestro de implementación

## 1. Identidad y condiciones de inicio

| Campo | Valor verificado |
| --- | --- |
| **Modelo efectivo** | Gemini 4 Hydrogen (Medium) |
| **Cliente** | Antigravity |
| **ID de conversación** | `1d2e6f96-cb97-4d92-be61-54898b002fc6` (conversación nueva) |
| **Fecha** | 2026-11-29 |
| **Actor MCP** | `gemini` (verificado mediante `collaboration.get_project_digest`, sin enviar mensajes ni acusar) |
| **Encargo** | [ENCARGO_VERIFICACION_BLOQUE_E.md](file:///e:/proyectos/redes/ENCARGO_VERIFICACION_BLOQUE_E.md) |
| **Documento verificado** | [CLAUDE_AUDIT_BLOCK_E.md](file:///e:/proyectos/redes/CLAUDE_AUDIT_BLOCK_E.md) |

Se verificaron las seis áreas **V1–V6** y el marcador final `FIN DEL ENCARGO — VERIFICACIÓN BLOQUE E COMPLETA.` en [ENCARGO_VERIFICACION_BLOQUE_E.md](file:///e:/proyectos/redes/ENCARGO_VERIFICACION_BLOQUE_E.md#L30). No se ejecutaron pruebas, sondas, migraciones, renders, instalaciones, comandos Git ni cambios de configuración.

## 2. Integridad, fuentes y cobertura

### Integridad de documentos principales

| Archivo | Líneas | Bytes | SHA-256 verificado | Coincidencia |
| --- | ---: | ---: | --- | --- |
| `CLAUDE_AUDIT_BLOCK_E.md` | 761 | 76.194 | `11e31f71873f9769d254bde6e492438190412d20e431367a893ab68af00121ec` | Exacta |
| `ENCARGO_VERIFICACION_BLOQUE_E.md` | 30 | — | `7699ffab9076f6702d6e74ff457bc7dee8262867dd356d3383bbedeb89cee11f` | Leído íntegro |

### Integridad de las ocho auditorías A–D

| Archivo | Bytes | Líneas | SHA-256 verificado en disco |
| --- | ---: | ---: | --- |
| `CLAUDE_AUDIT_BLOCK_A.md` | 43.962 | 574 | `f232b94983431588b473359f0f81d2d9b1786d73c7f75d81938e52539dfebbee` |
| `GEMINI_AUDIT_BLOCK_A_VERIFICATION.md` | 25.061 | 183 | `ce118f427b0f36d7c54c930e3bdac45e691d53daba555467d161aab7e172e541` |
| `CLAUDE_AUDIT_BLOCK_B.md` | 40.480 | 548 | `768bef87e0636372baaad40641c5f71b97ad2411d616904656a69361b48fcbd6` |
| `GEMINI_AUDIT_BLOCK_B_VERIFICATION.md` | 22.210 | 181 | `41e2169ba88615c2bdec02b24974a075eb41f685d6b6b1982fb9f88c07a1471d` |
| `CLAUDE_AUDIT_BLOCK_C.md` | 51.360 | 666 | `38ba42e6b10de2afd862abfd5e25f2520b27e7a3c832efd9107cca65050dd18e` |
| `GEMINI_AUDIT_BLOCK_C_VERIFICATION.md` | 36.449 | 219 | `2b720e4aca85de011867095a898e6edffc7318833e34ca96eddf08a3e0f6a351` |
| `CLAUDE_AUDIT_BLOCK_D.md` | 48.953 | 579 | `10aa6a90f158df818fac7061be34639fc3f78af26d009c772334a2fbbb0c82f0` |
| `GEMINI_AUDIT_BLOCK_D_VERIFICATION.md` | 50.245 | 510 | `c5dbc887ba2e05facecd868cf1ac26f378443248377a794e5f292ce354ef6587` |

### Cobertura de lectura directa en esta sesión

- `CLAUDE_AUDIT_BLOCK_E.md`: íntegro (líneas 1–761).
- `ENCARGO_VERIFICACION_BLOQUE_E.md`: íntegro (líneas 1–30).
- `GEMINI_AUDIT_BLOCK_D_VERIFICATION.md` (1–45) y `GEMINI_AUDIT_BLOCK_B_VERIFICATION.md` (1–45).
- Código y migraciones: `collaboration_mcp/database.py` (1–109), `collaboration_mcp/service.py` (1–30, 85–166, 320–365, 570–599), `collaboration_server.py` (130–169), `collaboration_mcp/migrations/001_coordination.sql` (1–90), `002_memory_search.sql` (1–17), `003_audit_corrections.sql` (1–50).
- Documentos y fixtures contrastados: `PHASE_1_INTEGRATION_REPORT.md` (55–69), `CLAUDE_CONTEXT_OPTIMIZATION.md` (70–95, 214–238), `.claude/settings.json` (1–25), `PHASE_3_IMPLEMENTATION_PLAN.md` (1–95), `GEMINI_PHASE_3_1_AUDIT.md` (40–52), `GEMINI_PHASE_0_REPORT.md` (105–125), `packages/contracts/fixtures/benchmark-240.json` (1–60 y búsqueda de `marks`/`audio`/`duration`).

---

## 3. Veredictos por área (V1–V6)

| Área | Veredicto | Síntesis |
| --- | --- | --- |
| **V1 · Trazabilidad** | **APROBADO CON OBSERVACIONES** | Cuentas exactas (77 originales, K01–K26 únicos sin faltantes, 5 nuevos E-001–005, 82 total, 26 paquetes, 43 pruebas, 29 decisiones, 71/6 vs 70/7). `A-021` (Info) queda omitido en el listado explícito de `W08`. DX-02 y DX-03 verificados. |
| **V2 · Migración y seguridad de datos** | **REQUIERE CORRECCIONES** | E-001 confirmado y cancelación explícita justificada; pero `CLAUDE_AUDIT_BLOCK_E.md` omite recrear `task_queue` y `task_expiry` (`002_memory_search.sql:3-4`) al reconstruir `tasks` en `W03`. |
| **V3 · Colaboración y cliente Claude** | **APROBADO CON OBSERVACIONES** | E-002 y E-003 confirmados; `request_id` aleatorio y controles por capa bien separados. Se debe acotar `read_thread` para evitar acceso amplio por reclamo libre mientras no exista asignatario. |
| **V4 · Plan y dependencias** | **REQUIERE CORRECCIONES** | Sin ciclos, pero hay tres desajustes de grafo: `AV1` requiere `B-005` (`W05`) pese a declararse independiente de `G2–G9`; `W06` lista `W04` sin condición si `DEC-08` lo aplaza; y cambios MCP (`A-008`, `A-012`, `A-016`, `A-018`) están incrustados en paquetes `AV`. |
| **V5 · Audiovisual** | **APROBADO** | E-004 y E-005 confirmados contra `PHASE_3_IMPLEMENTATION_PLAN.md` y `benchmark-240.json`. Protocolo v2 previo, entornos Chrome/Windows y postura prudente sobre derechos/licencias `[Ext]` son correctos. |
| **V6 · Pruebas y decisiones** | **APROBADO CON OBSERVACIONES** | `P-00`–`P-42` y `DEC-01`–`DEC-29` cubren los riesgos principales. Falta exigir `P-01` en `W02`/`W03` (no solo `W07`), detallar los 3 índices de `tasks` en `P-02` y ordenar las 29 decisiones en lotes de aprobación. |

---

## 4. Verificación de los cinco hallazgos nuevos (E-001–E-005)

| ID | Veredicto | Evidencia directa contrastada | Observación |
| --- | --- | --- | --- |
| **E-001** | **CONFIRMADO** | `database.py:79-81` solo valida `user_version` en `initialize()`; `service.py:97-108` no revalida en `write_transaction`; `service.py:328-331` reclama `status='pending'` y `service.py:586-593` resume `pending`/`claimed`. | La guarda SQL en disparadores sigue sin probarse (`[I]`); el cierre verificado de procesos + estado explícito `cancelled` sí está sustentado en código. |
| **E-002** | **CONFIRMADO** | `CLAUDE_AUDIT_BLOCK_D.md:521-522` (referenciado) separaba migración (G4) y textos (G5); A-003 exige despliegue conjunto con el servidor. | Preparar en rama de G2 y desplegar en G4 resuelve el desfase para Codex y Gemini. |
| **E-003** | **CONFIRMADO** | `CLAUDE_AUDIT_BLOCK_D.md` situaba decisiones de permisos/Context Mode en G6 antes del registro G7, mientras T-21/T-22 exigían Claude registrado. | El ensayo aislado `W09` (G6) sobre proyecto desechable y base sintética resuelve la circularidad. |
| **E-004** | **CONFIRMADO** | `PHASE_3_IMPLEMENTATION_PLAN.md:59-74` fija tolerancias v1 y marcas `251.200`/`491.200` (de la PoC de 450 frames, l. 95); `packages/contracts/fixtures/benchmark-240.json:83,88` tiene `marks: []` y pista de 20 frames. | Aprobar protocolo v2 antes de medir y decidir si F3.2a excluye audio o usa fixture con marcas válidas ≤ 384.000 muestras. |
| **E-005** | **CONFIRMADO** | `PHASE_3_IMPLEMENTATION_PLAN.md:15,17` hace depender F3.4 de F3.2b y F3.3, y F3.6 de F3.5; las escenas de 450 frames (l. 86-90) usan Remotion e HyperFrames. | Condicionar el segundo adaptador exige reescribir dependencias y PoC en el mismo ADR. |

---

## 5. Discrepancias detectadas con evidencia

1. **Omisión de índices de `tasks` en reconstrucción (`W03` / §4.1):**
   - *Evidencia:* `collaboration_mcp/migrations/002_memory_search.sql:3-4` crea `task_queue` y `task_expiry` sobre `tasks`; `003_audit_corrections.sql:47` crea `task_list_order`. Sin embargo, `CLAUDE_AUDIT_BLOCK_E.md:313` solo menciona recrear `task_list_order` y `W03` (`CLAUDE_AUDIT_BLOCK_E.md:550`) solo menciona recrear los índices de `messages` (`inbox_sequence`, `inbox_unread`).
   - *Impacto:* Reconstruir `tasks` con `DROP TABLE tasks` eliminaría `task_queue` y `task_expiry` silenciosamente.
2. **Omisión de `A-021` en `W08`:**
   - *Evidencia:* `CLAUDE_AUDIT_BLOCK_E.md:183` asigna `A-021` (Info, límite consultivo de reglas cliente) a «Declarar en G5», pero `W08` (`CLAUDE_AUDIT_BLOCK_E.md:560`) lista `D-001–D-003` sin citar `A-021`.
3. **Dependencia oculta de `AV1` sobre `W05` (`B-005`):**
   - *Evidencia:* `CLAUDE_AUDIT_BLOCK_E.md:574` exige la matriz de autorización (`B-005`) antes de ejecutar F3.2a (`AV1`), pero `AV1` (`CLAUDE_AUDIT_BLOCK_E.md:579`) solo lista `AV0, G1` y la sección (§7, l. 572) declara Fase 3 independiente de `G2–G9`.
4. **Bloqueo de `W06` si `DEC-08` aplaza `W04`:**
   - *Evidencia:* `CLAUDE_AUDIT_BLOCK_E.md:31` indica que si `DEC-08` aplaza `read_thread`, `W04` sale de la ruta; pero `W06` (`CLAUDE_AUDIT_BLOCK_E.md:556`) fija `Prerr.: W03, W04` de forma incondicional.
5. **Cambios de infraestructura MCP incrustados en paquetes `AV`:**
   - *Evidencia:* `CLAUDE_AUDIT_BLOCK_E.md:581-585` coloca `A-016` (`paths.py`) en `AV3`, `A-008` (`service.py:555-560`) en `AV4`, `A-018` (`service.py`) en `AV6` y `A-012` (`service.py:134-144`) en `AV7`. Esto mezcla código del servidor MCP con paquetes audiovisuales y omite regresión MCP en sus criterios de salida.
6. **Acceso amplio en `read_thread` por reclamo libre:**
   - *Evidencia:* `CLAUDE_AUDIT_BLOCK_E.md:338-339` reconoce que cualquier actor puede reclamar una tarea de revisión sin asignatario y adquirir acceso de lectura al hilo.
7. **Actor `claude` habilitado en `004` antes de `G7`:**
   - *Evidencia:* `DEC-05` (`CLAUDE_AUDIT_BLOCK_E.md:683`) propone incluir `claude` en la migración `004` (`G4`), antes de endurecer y registrar al cliente (`G5–G7`). Dado que `--actor` es atribución declarativa (`collaboration_server.py:140`), Codex o Gemini podrían invocar `--actor claude` antes de `G7` salvo restricción operativa hasta `G7`.
8. **Regresión completa (`P-01`) diferida a `W07`:**
   - *Evidencia:* `W02` y `W03` (`CLAUDE_AUDIT_BLOCK_E.md:548,550`) no incluyen `P-01` en sus criterios de salida; recién aparece en `W07` (`CLAUDE_AUDIT_BLOCK_E.md:558`).

---

## 6. Correcciones mínimas propuestas

1. **En `W03` y §4.1:** Añadir explícitamente la recreación de los tres índices de `tasks` (`task_queue`, `task_expiry`, `task_list_order`) y verificar `foreign_key_check` sobre todas las tablas hijas (`task_dependencies`, `task_scopes`, `task_editorial_scopes`, `task_events`, `artifacts`).
2. **En `W08`:** Añadir `A-021` al alcance documental declarado en `G5`, y prohibir editar `CLAUDE.md` o `AGENTS.md` mientras `W05` esté activo.
3. **En `W06`:** Cambiar prerrequisitos a `W03` (y `W04` solo si `DEC-08` aprueba `read_thread` en `G2`).
4. **En `W02`/`W03`:** Incluir `P-01` (suite de regresión completa en temporales) como criterio de salida de `W02` y `W03`, no solo de `W07`.
5. **En `W04` / §4.3 (`read_thread`):** Restringir `read_thread` a participantes explícitos (emisor/receptor de mensajes del hilo, autor de tarea del hilo o asignatario si existe) y no conceder acceso por reclamo libre de tareas sin asignatario; como alternativa mínima, diferir `read_thread` en `DEC-08`.
6. **En `W05` / `AV1`:** Extraer `B-005` (matriz de autonomía en `AGENTS.md`) como prerrequisito transversal previo a `AV1` (o incluirlo explícitamente en `AV1` si `W05` aún no desplegó).
7. **Desacoplar cambios MCP de `AV`:** Mover `A-008`, `A-012`, `A-016` y `A-018` a un paquete transversal de infraestructura MCP (ej. `W12a`, con `P-01`, `P-13`, `P-14`, `P-15`) que actúe como prerrequisito de `AV3`/`AV4`/`AV6`/`AV7`, manteniendo `AV` limitado a contratos, render, composición y CLI audiovisual.

---

## 7. Ruta crítica corregida

- **Integración:** `G0 → G0.5 (W00) → G1 (W01) → G2 (W02 → W03 → [W04 si DEC-08] + W05 en rama) → G3 (W06) → G4 (W07: despliegue conjunto código + textos + migración real tras autorización DEC-04) → G7 (W10) → G8/G9 (W11)`.
  - En paralelo desde `W01`: `W08 (G5)` → junto con `W03` desbloquea `W09 (G6)` → converge antes de `W10 (G7)`.
- **Audiovisual:** `G0.5 → AV0 → [G1 + B-005] → AV1 → AV2 → [A-016] → AV3 → [A-008] → AV4 → [AV5 si DEC-19 = 2 adaptadores] → [A-018] → AV6 → [A-012] → AV7 → AV8 → AV9 → AV10`.
- **Bloqueada:** `F4` (automatización).

---

## 8. Ajustes a pruebas (`P-00`–`P-42`)

- **`P-01`:** Exigir ejecución en `W02` y `W03` (además de `W07`).
- **`P-02`:** Verificar explícitamente existencia y definición de `task_queue`, `task_expiry`, `task_list_order`, `inbox_sequence`, `inbox_unread` y `memory_fts`.
- **`P-07(a)`:** Alinear criterio con `DEC-10`: si se aprueba guarda SQL, debe fallar la escritura del binario v3; si solo se aprueba cierre verificado, documentar comportamiento actual sin bloquear `G2`.
- **`P-18`:** Mantener exclusivamente canarios sintéticos de varios tamaños, cubriendo `ctx_search`, subagente (`P-17`) y reinicio de sesión; sin secretos reales.

---

## 9. Agrupación y orden práctico de decisiones (`DEC-01`–`DEC-29`)

*Nota: Se propone el orden práctico para el productor; ninguna decisión queda aprobada aquí.*

1. **Lote 1 · Gobierno, Git, respaldo y reglas de ejecución (desbloquea `W00`–`W01`):** `DEC-01`, `DEC-02`, `DEC-03`, `DEC-06`, `DEC-29`.
2. **Lote 2 · Diseño de migración 004 y dominio (desbloquea `W02`–`W05` en temporales; NO autoriza migración real):** `DEC-05`, `DEC-07`, `DEC-08`, `DEC-09`, `DEC-10`, `DEC-11`.
3. **Lote 3 · Endurecimiento de cliente Claude y ensayo aislado (desbloquea `W08`–`W09` en paralelo desde `W01`):** `DEC-12`, `DEC-13`, `DEC-14`, `DEC-15`.
4. **Lote 4 · Arranque audiovisual Fase 3 (desbloquea `AV0`–`AV1`, tras `G1` y `B-005`):** `DEC-18`, `DEC-19`, `DEC-20`, `DEC-21`, `DEC-26`.
5. **Puerta separada · Migración real (`G4`, solo tras aprobar `G3`/`W06`):** `DEC-04`.
6. **Puertas separadas · Descargas, licencias, derechos y producción (`AV3` y `AV10`):** `DEC-22`, `DEC-23` (antes de `AV3`); `DEC-24`, `DEC-25` (antes de `AV10`).
7. **Lote 5 · Mantenimiento posterior (`W12`–`W13`) y bloqueo (`F4`):** `DEC-16`, `DEC-17`, `DEC-28`; `DEC-27` permanece **bloqueada**.

---

## 10. Limitaciones

- Verificación estrictamente estática y de solo lectura; no se ejecutaron pruebas (`P-00`–`P-42`), migraciones, sondas ni renders.
- No se accedió a `.local/`, bases reales, credenciales ni configuraciones privadas de usuario.
- Las fuentes externas `[Ext]` (licencias de Remotion/HyperFrames/GSAP/FFmpeg/Fish Speech, derechos de gameplay, flags de Claude Code y Context Mode) permanecen sin contraste externo en esta sesión y siguen bloqueando `AV3` y `AV10` hasta su verificación oficial.

---

## 11. Veredicto G0

- **Veredicto G0:** **`REQUIERE CORRECCIONES`** *(menores y puntuales: recreación explícita de `task_queue` y `task_expiry` en `W03`, ajuste de prerrequisitos en `W06`/`AV1`, inclusión de `A-021` en `W08`, desacoplamiento de cambios MCP respecto de paquetes `AV`, acotación de `read_thread` y ejecución de `P-01` desde `W02`/`W03`)*.
- **Puerta G0.5:** **NO APROBADA.** Requiere revisión de ChatGPT y aprobación explícita, una por una, del productor.
- **Estado:** Detenido en espera de revisión de ChatGPT y del productor. No se inició implementación ni F3.2a.
