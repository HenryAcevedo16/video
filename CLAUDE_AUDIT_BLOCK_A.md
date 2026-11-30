# Auditoría global · Bloque A: fundamentos técnicos

**Fecha:** 29 de noviembre de 2026 · **Auditor:** Claude (Sonnet 5.5) · **Destinatarios:** productor, ChatGPT (coordinación), Codex (implementación) y Gemini (verificación independiente).

**Veredicto: REQUIERE CORRECCIONES** antes de incorporar un tercer agente. La operación manual actual con dos agentes puede continuar con las limitaciones descritas.

## 1. Resumen ejecutivo

El núcleo de coordinación es pequeño, legible y correcto en lo esencial: las mutaciones usan `BEGIN IMMEDIATE`, las reservas se validan por titular, token, vigencia y revisión, las migraciones son transaccionales y la gestión de rutas es cuidadosa. No encontré hallazgos críticos. SQLite sigue siendo adecuado para tres agentes locales.

El sistema no está preparado para un tercer agente:

1. La tabla `messages` solo admite `codex` y `gemini`, y las formas habituales de reconstruirla **fallan** con el ejecutor de migraciones actual (reproducido en memoria).
2. El servidor migra la base al arrancar, y también antes de hacer un respaldo con `--backup`: no hay instantánea previa garantizada.
3. El supuesto de dos actores está repartido; al cerrar una tarea propia, el aviso va al primer «otro» de una tupla.
4. No hay control de versiones.

| Severidad | Cantidad |
| --- | ---: |
| Crítico | 0 |
| Alto | 4 |
| Medio | 9 |
| Bajo | 7 |
| Informativo | 3 |
| **Total** | **23** |

## 2. Alcance y metodología

**Alcance:** áreas A1 a A7 sobre `collaboration_server.py`, `collaboration_mcp/`, migraciones, pruebas del MCP, skills, configuración de ejemplo, dependencias y documentación relacionada. Los contratos audiovisuales quedan fuera, salvo la comparación de su validador de rutas.

**Método:**

- Lectura directa del código del servidor, las tres migraciones y la mayor parte de las pruebas del MCP.
- Recuperación documental con `context-researcher` (Haiku). Su informe fue **parcial**; las citas usadas como evidencia determinante se abrieron directamente.
- **Sondas en memoria:** scripts por entrada estándar con el Python de `.venv` (`-I -B`), usando el código real sobre bases `:memory:`. No escribieron archivos ni abrieron la base de producción. No son las suites del proyecto.
- No se ejecutaron suites, renders ni el servidor.

**Estados de certeza usados**

| Etiqueta | Significado |
| --- | --- |
| Comprobado | Inspección directa del código o sonda en memoria |
| Probable | Inferido de la implementación o de la semántica de SQLite, sin reproducir |
| Hipótesis | Pendiente de validación |
| Reportado | Afirmado por otro agente; no repetido aquí |

**Prioridades:** P0 bloquea la integración de Claude; P1 antes de automatizar la colaboración; P2 durante el desarrollo; P3 opcional.

**Advisor y Opus:** no se invocaron. `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1` presente y las respuestas recientes de la sesión no registran `advisorModel`.

## 3. Fuentes consultadas

| Fuente | Consulta | Vigencia observada |
| --- | --- | --- |
| `AGENTS.md`, `CLAUDE.md` | Completas | Vigentes |
| `CLAUDE_PROJECT_CONTEXT.md` | Completa en el turno de preparación | Vigente salvo §18 (advisor) |
| `CLAUDE_CONTEXT_OPTIMIZATION.md` | Completa en preparación | Vigente (§15) |
| `ARCHITECTURE_V2.1.md` | Líneas sobre MCP, SQLite y Git | Vigente como diseño; parte sin implementar |
| `DECISIONS.md` | ADR-01, 02, 06, 07, 11 y cabecera | Cabecera desfasada (A-020) |
| `COLLABORATION_MCP.md` | Líneas 1–34 | Línea 3 desfasada |
| `MCP_TOOLS_REFERENCE.md` | Completa | Concuerda con el código en lo contrastado |
| `PHASE_0_FINAL_REPORT.md` | Cabecera y sandbox | Histórico |
| `PHASE_1_FINAL_REPORT.md` | Vía `context-researcher` | Histórico |
| `PHASE_1_ACCEPTANCE_TEST.md`, `PHASE_1_INTEGRATION_REPORT.md` | Rangos citados | Históricos |
| `PHASE_2_FINAL_REPORT.md` | Líneas 41–48 | Histórico, útil |
| `GEMINI_PHASE_1_FINAL_AUDIT.md` | Veredicto y vía `context-researcher` | Histórico |
| `ENVIRONMENT_REPORT.md` | Vía `context-researcher` | Histórico en versiones |
| `COMPATIBILITY.md` | Líneas 3 y 21 | Desfasado en versiones |
| `POST_NODE_UPGRADE_REGRESSION_REPORT.md` | Completo en preparación | Vigente |
| Código | `collaboration_server.py`, `service.py`, `database.py`, `paths.py` completos; 3 migraciones | |
| Pruebas | `test_collaboration.py` y `test_phase1_audit.py`, casi completas | |
| Skills | `collaboration`, `delegation`, `handoff`, `review`, `debate`, `project-memory`, `conflict-resolution` | |

Los 15 documentos solicitados existen. Los informes de fase son fotografías históricas; ante contradicción prevalece el código.

**Clasificación de las afirmaciones documentales**

| Clase | Ejemplos |
| --- | --- |
| Decisiones aprobadas | ADR-01 (stdio, actor fijo, turnos manuales), ADR-02 (SQLite), ADR-07 (sin despachador) |
| Implementado | 15 herramientas, esquema 3, reservas, idempotencia, FTS5, respaldo manual |
| Resultados comprobados por otros | 47/47 tras Node 24.22.3 (Codex); aceptación de fases 1 y 2 |
| Propuestas pendientes | Trabajador local, caché, `actor=claude`, F3.2a, Fase 4 |
| Obsoleto | Ver A-020 |

## 4. Arquitectura actual comprobada

```text
Panel A ── stdio ── proceso collaboration_server.py --actor codex  ─┐
Panel B ── stdio ── proceso collaboration_server.py --actor gemini ─┤── .local/collaboration.sqlite3 (WAL)
                                                                    └── archivos del proyecto (solo lectura y huella)
```

| Capa | Archivo | Responsabilidad |
| --- | --- | --- |
| Transporte y contratos | `collaboration_server.py` (169 líneas) | 15 herramientas, esquema estricto, CLI de mantenimiento |
| Dominio | `service.py` (599) | Mensajes, tareas, reservas, memoria, artefactos, resumen |
| Persistencia | `database.py` (109) | Conexión, migraciones, respaldo |
| Rutas y huellas | `paths.py` (88) | Contención, recursos editoriales, SHA-256 |

Las 15 herramientas coinciden con la lista del encargo (registro en `collaboration_server.py:43-132`; prueba en `test_collaboration.py:284-287`). No hay proceso central: cada panel lanza su servidor y la coordinación ocurre en SQLite.

## 5. Resultados de A1 a A7

### A1. Arquitectura del servidor

- **Separación y modularidad:** adecuadas para el tamaño. `service.py` concentra todo el dominio; dividirlo hoy no aporta.
- **Nuevas herramientas:** coste bajo (método en `service.py` y envoltorio en el servidor).
- **Contratos:** `additionalProperties: false` y validación del SDK (`collaboration_server.py:25-32`). Depende de internos del SDK (A-019).
- **Errores:** texto libre sin códigos (A-022).
- **Windows:** UTF-8 y LF forzados (`:34-35`); resolución de archivo abierto para evitar redirecciones (`paths.py:44-64`).
- **Tres agentes:** no admitidos hoy (A-001, A-003).
- **Puntos únicos de fallo:** el archivo SQLite. Un fallo de un proceso no detiene a los demás.
- **Simplificación:** el actor se declara en tres lugares; basta uno.

### A2. SQLite y persistencia

**Adecuado.** Tres procesos locales con escrituras cortas caben en un solo escritor. No recomiendo otra infraestructura.

| Aspecto | Resultado |
| --- | --- |
| Esquema | Normalizado, con claves foráneas y `CHECK` de estado coherentes (`001:17, 28-32`) |
| Índices | Cubren bandeja, cola, expiración y listados (`002:1-4`, `003:47-50`) |
| Transacciones | `BEGIN IMMEDIATE` con un reintento y `busy_timeout=5000` (`database.py:17-27, 49`) |
| Durabilidad | WAL, `synchronous=FULL`, puerta de versión WAL (`database.py:51, 58-66`) |
| Migraciones | Atómicas y ordenadas (`:68-85`); sin respaldo previo (A-002) ni reconstrucción posible de `messages` (A-001) |
| Compatibilidad | Una versión de esquema superior se rechaza al iniciar (`:80-81`). Un proceso ya abierto no vuelve a comprobarla |
| Respaldo | API en línea con `integrity_check` y `foreign_key_check`, sin sobrescribir (`:92-109`). Manual |
| FTS5 | Solo disparador de inserción (`002:12-15`); correcto mientras no haya actualización o borrado. Un purgado futuro deberá mantener el índice |
| Retención y crecimiento | No hay política (A-015); crecimiento no medido |
| Interrupciones y corrupción | Transacciones, WAL y `synchronous=FULL` dan una base razonable. No hay prueba de interrupción a mitad de transacción o migración (A-013); los respaldos son manuales (A-002) |

### A3. Concurrencia y consistencia

| Escenario | Resultado | Evidencia | Estado |
| --- | --- | --- | --- |
| Dos agentes reclaman la misma tarea | Solo uno: reclamo dentro de una transacción `BEGIN IMMEDIATE` | `service.py:97, 306-356`; pruebas `test_phase1_audit.py:499-529` | Comprobado en código; la prueba no fuerza solapamiento (A-013) |
| Tres agentes a la vez | SQLite serializa escrituras; el tercer actor no existe | `service.py:16` | Hipótesis sin prueba |
| Pérdida del lease durante el trabajo | La siguiente operación se rechaza; **el disco no se protege** | `service.py:366-373` | Comprobado (A-021) |
| Completar una tarea ajena o vencida | Rechazado | `:368-370`; `test_phase1_audit.py:69-82` | Comprobado |
| Interrupción antes de registrar artefactos | La reserva vence y otro puede reclamar; no queda registro de los archivos | Skill `handoff`; la prueba de caída interrumpe un proceso inactivo (`:659-662`) | Comprobado en código |
| Dos agentes sobre el mismo recurso | Excluido si hay solapamiento físico o editorial **declarado** | `:338-346`; límites en A-009 | Comprobado |
| Completar con dependencias pendientes | Imposible por construcción: no se reclama sin dependencias completadas, no se editan y `completed` es terminal | `:338-346, 386` | Comprobado |

- **Creación, renovación y liberación:** exigen reserva vigente donde corresponde; la renovación nunca acorta el vencimiento (`:407-412`) y la expiración se aplica en el siguiente reclamo (`:318-321`).
- **Estados inválidos:** protegidos por `CHECK`.
- **Reinicio:** el estado persiste en la base.
- **Idempotencia:** correcta ante reintentos con el mismo `request_id` (`:87-108`). Una respuesta vacía de reclamo también queda guardada; está documentado (`MCP_TOOLS_REFERENCE.md:10`) y reproducido.
- **Dependencias:** no hay ciclos posibles (solo referencian tareas existentes).
- **Canonicalización:** ámbitos resueltos al crear y revalidados al reclamar (`:186-190, 260-286`).

### A4. Seguridad y límites de confianza

Contexto: un usuario, máquina local. El modelo protege frente a **errores de coordinación**, no frente a un proceso hostil con la misma cuenta.

| Nivel | Elementos |
| --- | --- |
| 1. Controles obligatorios | `CHECK` y claves foráneas de SQLite (eludibles editando el archivo); reglas de permisos de Claude Code, que solo valen para sesiones de Claude y con las excepciones ya documentadas |
| 2. Validaciones del servidor (solo para quien usa el MCP) | Actor fijo por proceso, campos extra rechazados, reservas, filtro de bandeja, contención de rutas, ámbito de artefactos, huella |
| 3. Instrucciones a agentes | Tratar mensajes y memoria como contexto, token privado, sin secretos en memoria |
| 4. Cooperación voluntaria | Editar solo bajo reserva, conservar bytes entregados, propietario editorial, asignación y revisión |

- **Identidad:** `--actor` es declarativo (A-005).
- **Autorización e identidad frente a rol:** el servidor no modela roles. Cualquier actor crea y reclama cualquier tarea; solo restringe la bandeja al destinatario y las escrituras de tarea al titular (A-007).
- **Rutas:** se rechazan absolutas, `..`, nombres reservados y salidas por *junction* (`paths.py:23-35`; pruebas `test_collaboration.py:173-191`). Un caso de letra de unidad se reinterpreta sin salir de la raíz (A-016). Los enlaces duros no se detectan: un enlace duro dentro del ámbito a un archivo externo daría su huella (**probable**, impacto limitado a huella y tamaño).
- **Cambio entre verificación y uso:** `register_artifact` rehace las comprobaciones dentro de la transacción (`service.py:521-529`). Las escrituras de los agentes en disco no pasan por el servidor.
- **Inyección por mensajes o memoria:** el contenido llega íntegro al contexto del otro agente; la única defensa es de instrucciones (A-011).
- **Secretos:** `lease_token` se guarda en claro en `tasks` y en los recibos (A-015). No accedí a credenciales ni a configuraciones globales.
- **Transporte `stdio`:** sin puerto de red; confía en quien lanza el proceso.

### A5. Integridad y trazabilidad

| Pregunta | ¿Reconstruible? | Cómo y límites |
| --- | --- | --- |
| Quién hizo una tarea | Parcial | `task_events.actor`: identidad operativa, no modelo ni sesión (A-005) |
| Qué recursos usó | **No** | No se registran entradas (A-008) |
| Qué artefactos produjo | Si se registraron | Registrar es opcional (A-008) |
| Quién revisó | No de forma estructurada | Mensajes o tareas nuevas (A-007) |
| Qué se aprobó | Parcial | `DECISIONS.md` y memoria, mantenidos a mano |
| Qué existía antes de una revisión | Parcial | Marcas de tiempo y huellas; los bytes solo si alguien los conservó |

- **Integridad:** SHA-256 permite comprobar que unos bytes coinciden con lo registrado, siempre que alguien vuelva a calcularlo.
- **Precedencia:** el orden de secuencias y fechas vale mientras nadie edite la base; no hay encadenamiento ni firma.
- **Independencia cognitiva:** no demostrable. El propio proyecto lo reconoce (`PHASE_2_FINAL_REPORT.md:42`).
- **Compromisos y memoria:** los compromisos de la Fase 2 son una práctica sobre mensajes y huellas, no una función del servidor; la memoria conserva autor, fecha y fuente declarada.
- **Reproducibilidad y fases anteriores:** sin entradas ni versiones ligadas a cada artefacto no se puede repetir una entrega desde el registro. Las evidencias de aceptación se citan en los informes y no se verificaron (A-023).
- **Precedente real:** un artefacto histórico quedó apuntando a un documento actualizado después; sus bytes sobrevivieron por una copia archivada (`PHASE_2_FINAL_REPORT.md:46`, reportado).

### A6. Git y reproducibilidad

Sigue sin repositorio: `git rev-parse` devuelve `not a git repository` (comprobado; Git está instalado). Código, documentos y skills carecen de historial: una modificación errónea solo se recupera de copias manuales, los cambios simultáneos pueden sobrescribirse y no hay auditoría de diferencias. Detalle en A-004 y §11.

### A7. Cobertura de pruebas

27 funciones: 10 en `test_collaboration.py` y 17 en `test_phase1_audit.py` (recuento comprobado). Su aprobación el 29-11 es **reportada** por Codex.

| Cubierto | Pruebas representativas |
| --- | --- |
| Migración v1→v3 y v2→v3 con datos | `test_collaboration.py:42-59`; `test_phase1_audit.py:294-332` |
| Aislamiento de bandeja, recibos | `test_collaboration.py:61-76` |
| Prioridad, dependencias, expiración exacta, renovación | `:78-113`; audit `:63-98, 243-268` |
| Reversión atómica de `complete_task` | `:115-125` |
| Solape y exclusión editorial directa, *junctions* | `:127-139, 173-191`; audit `:190-241, 426-497` |
| Artefactos, rutas inválidas | `:141-171` |
| Respaldo, restauración, origen corrupto | `:193-219`; audit `:334-368` |
| Transporte UTF-8/LF, parámetros falsificados | `:222-260`; audit `:545-623` |

- **Invariantes verificados:** un titular por tarea, revisión creciente en los casos probados, integridad de la base tras contención.
- **Concurrencia:** dos procesos reclamando y escribiendo, y carreras editoriales por `stdio`, sin forzar el solapamiento.
- **Recuperación:** reversión de un cierre, caída de un proceso inactivo y restauración desde respaldo.
- **Migraciones:** cubren las actuales; ninguna anticipa la reconstrucción de `messages`.
- **Tres agentes:** no representados. Huecos y falsa seguridad: A-013 y §8.

## 6. Fortalezas del sistema

1. Diseño pequeño, sin dependencias de infraestructura.
2. Reservas con token, vigencia y revisión esperada.
3. Mensaje de cierre y cambio de estado en una sola transacción.
4. Migraciones atómicas y rechazo de esquemas futuros.
5. Rutas cuidadas, incluida la verificación del archivo realmente abierto en Windows.
6. Huella calculada fuera de la transacción y revalidada dentro.
7. Eventos de tarea con actor y detalle.
8. Esquemas MCP estrictos y consultas parametrizadas.
9. Resumen acotado a 4 KiB.
10. Documentación que reconoce sus límites (independencia, aislamiento, turnos manuales).

## 7. Hallazgos clasificados

### Tabla consolidada

| ID | Título | Severidad | Prioridad | Impacto | Coste |
| --- | --- | --- | --- | --- | --- |
| A-001 | `messages` no puede migrarse para un tercer actor | Alto | P0 | Bloquea la integración | Medio |
| A-002 | Las migraciones preceden a cualquier respaldo | Alto | P0 | Pérdida sin punto de retorno | Bajo |
| A-003 | Supuesto de dos actores disperso | Alto | P0 | Avisos mal dirigidos, cambios incompletos | Medio |
| A-004 | Sin control de versiones | Alto | P0 | Sin historial ni reversión | Bajo |
| A-005 | Identidad declarada, sin procedencia de sesión o modelo | Medio | P1 | Atribución ambigua | Bajo |
| A-006 | Solo el destinatario puede leer un mensaje | Medio | P1 | Revisor sin contexto | Bajo |
| A-007 | Modelo de tarea sin asignación, revisión ni cancelación | Medio | P1 | Colas atascadas, revisión informal | Medio |
| A-008 | Artefactos mutables, sin verificación ni entradas | Medio | P1 | Trazabilidad incompleta | Medio |
| A-009 | Exclusión editorial: bloquea de más y de menos | Medio | P1 | Serialización o colisión | Bajo |
| A-010 | Una raíz equivocada crea una base vacía en silencio | Medio | P1 | Agentes aislados sin aviso | Bajo |
| A-011 | Memoria y mensajes sin revocación ni marca de confianza | Medio | P1 | Información obsoleta o inyectada persiste | Bajo |
| A-012 | Entradas sin límite de tamaño | Medio | P1 | Contexto y base saturados | Bajo |
| A-013 | Pruebas que no demuestran lo que nombran y huecos | Medio | P1 (parte P0) | Falsa seguridad | Medio |
| A-014 | El reclamo de un actor puede revocar la reserva de otro | Bajo | P2 | Doble edición ante error de inspección | Bajo |
| A-015 | Recibos y datos sin retención; token en claro | Bajo | P3 | Crecimiento, respuestas obsoletas | Bajo |
| A-016 | Validadores de ruta divergentes | Bajo | P2 | Ruta reinterpretada | Bajo |
| A-017 | Se admiten ámbitos sobre infraestructura | Bajo | P2 | Bloqueo o registro indebido | Bajo |
| A-018 | Operaciones de disco bloqueantes | Bajo | P2 | Esperas y tiempos agotados | Medio |
| A-019 | Dependencias en archivos de diagnóstico y acoplamiento al SDK | Bajo | P2 | Actualización frágil | Bajo |
| A-020 | Documentación desfasada | Bajo | P3 | Decisiones sobre datos viejos | Bajo |
| A-021 | Las reservas son consultivas | Informativo | — | Límite conocido | — |
| A-022 | Errores en texto libre | Informativo | P3 | Automatización frágil | Bajo |
| A-023 | Evidencias de aceptación solo en `.local/` | Informativo | P2 | Evidencia no versionada | Bajo |

### Área, fase, certeza y estado

| ID | Área | Fase recomendada | Certeza | Estado |
| --- | --- | --- | --- | --- |
| A-001 | A2, A1 | Integración de Claude | Alta | Comprobado |
| A-002 | A2 | Antes de la migración 004 | Alta | Comprobado |
| A-003 | A1, A3 | Integración de Claude | Alta | Comprobado |
| A-004 | A6 | Antes de que un tercer agente edite | Alta | Comprobado |
| A-005 | A4, A5 | Antes de automatizar | Alta | Comprobado |
| A-006 | A1, A5 | Antes de automatizar | Alta | Comprobado |
| A-007 | A3, A5 | Antes de automatizar | Alta | Comprobado |
| A-008 | A5 | Antes de automatizar | Alta | Comprobado |
| A-009 | A3 | Antes de automatizar | Alta | Comprobado |
| A-010 | A1 | Antes de automatizar; verificar al registrar Claude | Media-alta | Comprobado en código; escenario sin ejecutar |
| A-011 | A4 | Antes de automatizar | Alta en el diseño | Comprobado; explotación hipotética |
| A-012 | A4 | Antes de automatizar | Alta | Comprobado |
| A-013 | A7 | P0 con A-001 a A-003; resto antes de automatizar | Alta; media en el caso WAL | Comprobado y probable |
| A-014 | A3 | Desarrollo | Media | Probable |
| A-015 | A2, A4 | Mantenimiento | Alta | Comprobado |
| A-016 | A4 | Desarrollo | Alta | Comprobado |
| A-017 | A4 | Desarrollo | Alta | Comprobado |
| A-018 | A1, A3 | Desarrollo, al manejar medios | Media | Probable |
| A-019 | A1, A6 | Desarrollo | Alta | Comprobado |
| A-020 | Documentación | Mantenimiento | Alta | Comprobado |
| A-021 | A3, A4 | Sin corrección propuesta | Alta | Comprobado |
| A-022 | A1 | Mantenimiento | Alta | Comprobado |
| A-023 | A5 | Desarrollo | Media | Reportado |

Las líneas de código sin ruta completa pertenecen a `collaboration_mcp/`.

---

### A-001 · `messages` no puede migrarse para un tercer actor
**Alto · P0 · A2/A1 · Coste medio · Fase: integración de Claude · Certeza alta · Comprobado**

- **Descripción:** `messages.sender` y `recipient` tienen `CHECK IN ('codex','gemini')`. SQLite exige reconstruir la tabla, pero `tasks.completion_message_id` la referencia y el ejecutor abre la transacción con claves foráneas activas.
- **Evidencia:** `migrations/001_coordination.sql:4-5, 27`; `database.py:50, 78-85`.
- **Reproducción (memoria, con una tarea completada):** crear `messages_new`, copiar, borrar y renombrar dentro de una transacción da `FOREIGN KEY constraint failed` en tres variantes: sin pragma, con `defer_foreign_keys=ON` y con `foreign_keys=OFF` emitido dentro de la transacción. Control: con `foreign_keys=OFF` **antes** de `BEGIN`, la misma secuencia funciona con 0 violaciones; los índices de bandeja desaparecen y hay que recrearlos. No probé la alternativa de reconstruir en cascada todas las tablas dependientes.
- **Impacto:** una migración 004 escrita como la 003 impediría arrancar todos los servidores (se revierte, sin corrupción).
- **Solución:** que el ejecutor desactive las claves foráneas fuera de la transacción, ejecute `PRAGMA foreign_key_check` antes de confirmar y las reactive; en la 004, sustituir la lista fija (por una tabla `actors` referenciada, o quitar el `CHECK` y validar en el servidor) y recrear índices.

### A-002 · Las migraciones preceden a cualquier respaldo
**Alto · P0 · A2 · Coste bajo · Fase: antes de la migración 004 · Certeza alta · Comprobado**

- **Descripción:** `main()` llama a `initialize()` antes de atender `--backup`. Cualquier arranque de panel aplica las migraciones pendientes.
- **Evidencia:** `collaboration_server.py:159-165`; `database.py:57-85`. La recuperación documentada advierte que arrancar el servidor vuelve a migrar (`PHASE_1_INTEGRATION_REPORT.md:69`).
- **Escenario:** se añade `004_*.sql`; un panel se abre, o se ejecuta `--backup`: la base se migra antes de existir la copia.
- **Impacto:** sin retorno si la migración es correcta sintácticamente pero errónea en datos. No hay respaldos automáticos y los manuales quedan bajo la misma raíz y disco.
- **Solución:** que `--backup` no migre; antes de aplicar una migración, respaldo automático con `backup_to`; protocolo: cerrar paneles, respaldar, migrar, verificar.
- **Mientras tanto:** respaldar **antes** de colocar cualquier archivo nuevo en `migrations/`.

### A-003 · Supuesto de dos actores disperso
**Alto · P0 · A1/A3 · Coste medio · Fase: integración · Certeza alta · Comprobado**

- **Evidencia:** `collaboration_server.py:19, 73, 79`; `service.py:16, 382-384`; `001:4-5`; `config/examples/`; skills `collaboration` (líneas 3, 16, 25), `delegation` y `handoff` nombran agentes; `MCP_TOOLS_REFERENCE.md:3, 11, 17, 34`.
- **Defecto de comportamiento:** si el titular es el autor, el resumen va a `next(actor for actor in ACTORS if actor != self.actor)`. Si `claude` se añade al final de la tupla, Codex avisaría a Gemini, y Gemini y Claude a Codex: Claude no recibiría el cierre de ninguna tarea que otro creó y completó por sí mismo.
- **Impacto:** avisos mal dirigidos y riesgo de actualizar unos puntos y olvidar otros.
- **Solución:** una sola fuente de actores de la que deriven el `Literal` y las validaciones; decidir el destinatario (parámetro explícito `notify`, o difusión a los demás); actualizar skills y referencia en la misma entrega.

### A-004 · Sin control de versiones
**Alto · P0 · A6 · Coste bajo · Fase: antes de que un tercer agente edite · Certeza alta · Comprobado**

- **Evidencia:** `git rev-parse --show-toplevel` falla; `.gitignore` contiene solo `.local/`. `ARCHITECTURE_V2.1.md:15` pide guardar plantillas en Git.
- **Impacto:** sin historial, atribución de cambios ni reversión; la inmutabilidad depende de copias manuales.
- **Solución:** §11. No inicializado: requiere autorización.

### A-005 · Identidad declarada, sin procedencia de sesión o modelo
**Medio · P1 · A4/A5 · Coste bajo · Certeza alta · Comprobado**

- **Evidencia:** `collaboration_server.py:140, 164-165`; eventos solo guardan `actor` (`003:9-20`). Dos modelos distintos operaron como `gemini` (`PHASE_2_FINAL_REPORT.md:41`, reportado).
- **Impacto:** cualquier proceso del usuario puede declararse cualquier actor o editar la base; dos sesiones del mismo actor son indistinguibles salvo por el token.
- **Solución:** aceptar el límite y documentarlo. Añadir un argumento de procedencia declarada (modelo, sesión) guardado en los eventos. No añadir autenticación para `stdio` local.

### A-006 · Solo el destinatario puede leer un mensaje
**Medio · P1 · A1/A5 · Coste bajo · Certeza alta · Comprobado**

- **Evidencia:** `service.py:158-163`; no existe `get_message`. Sonda: tras cerrar una tarea, el ejecutor no ve su propio resumen.
- **Impacto:** un tercer revisor ve `completion_message_id` pero no su contenido; nadie relee lo que envió. El hilo no se reconstruye desde una sola identidad.
- **Solución:** permitir lectura por ID o por `conversation_id` a participantes (o a todos, como ya ocurre con memoria y tareas), sin permitir acusar mensajes ajenos.

### A-007 · Tarea sin asignación, revisión ni cancelación
**Medio · P1 · A3/A5 · Coste medio · Certeza alta · Comprobado**

- **Evidencia:** estados `pending`, `claimed`, `completed` (`001:17`); no hay herramientas para cancelar, editar, reasignar o aprobar. La asignación es convención (skill `delegation`).
- **Escenarios:** una tarea con ámbito erróneo, o que depende de otra nunca completable, queda para siempre; un reclamo sin ID toma trabajo destinado a otro; si se pierde la respuesta del reclamo sin `request_id`, la tarea queda retenida hasta que venza (900 s por defecto, 24 h como máximo).
- **Solución:** campo opcional `assignee` respetado por `claim_task`; estado `cancelled`; liberación forzada por CLI del productor; el veredicto de revisión puede seguir siendo una tarea dependiente con convención explícita antes de crear estados nuevos.

### A-008 · Artefactos mutables, sin verificación ni entradas
**Medio · P1 · A5 · Coste medio · Certeza alta · Comprobado**

- **Evidencia:** solo metadatos (`service.py:541-545`); `get_artifact` no abre el archivo (`:555-560`); `complete_task` no exige ni reverifica artefactos (`:375-389`, sonda: completada sin ninguno); la versión es única por tarea y ruta (`001:79`); no hay referencias de entrada. Antecedente en `PHASE_2_FINAL_REPORT.md:46`.
- **Impacto:** una entrega «aprobada» puede cambiar en disco sin que nada lo señale.
- **Solución:** opción de verificar en `get_artifact` (recalcular y comparar); comprobar huellas al completar; `inputs` como lista de IDs en `metadata` por convención. Copiar bytes solo para entregas pequeñas que se aprueben; Git cubre código y documentos.

### A-009 · Exclusión editorial: bloquea de más y de menos
**Medio · P1 · A3 · Coste bajo · Certeza alta · Comprobado**

- **Evidencia:** el recurso se identifica solo como `timeline.json` o `design/tokens.json` (`paths.py:10-20`); un directorio lo adquiere únicamente si contiene el archivo directamente (`service.py:283-285`); conflicto global (`:342-345`).
- **Reproducción 1:** reservar el *timeline* de un reel impide reservar el de otro proyecto sin relación.
- **Reproducción 2:** el ámbito `contracts` de un árbol, que contiene `fixtures/design/tokens.json` anidado, y otra tarea sobre `otra-copia/design/tokens.json` se reclaman a la vez. Dentro del mismo árbol el solape físico sí protege.
- **Decisión pendiente:** si la exclusión global es intencionada (un solo propietario editorial en el estudio). Con tres agentes y varias piezas, limitará el paralelismo.
- **Solución:** identificar el recurso por pieza (ruta relativa al árbol) y documentar que un directorio no cubre archivos anidados, o buscarlos.

### A-010 · Raíz equivocada, base vacía en silencio
**Medio · P1 · A1 · Coste bajo · Certeza alta · Comprobado en código; escenario no ejecutado**

- **Evidencia:** `collaboration_server.py:149-152, 161`; `database.py:45-46, 67`. El resumen no informa raíz, base ni esquema (`service.py:586`).
- **Escenario:** al registrar el tercer cliente se escribe otra `--project-root`; arranca sin error y muestra bandeja vacía.
- **Solución:** con `--actor`, exigir que la base exista (`--init` la crea) y añadir al resumen una huella de la base y la versión de esquema.

### A-011 · Memoria y mensajes sin revocación
**Medio · P1 · A4 · Coste bajo · Certeza alta (diseño), explotación no probada**

- **Evidencia:** solo inserción (`service.py:449-460`); la sustitución es convención (`project-memory/SKILL.md:29`); `source` es texto libre sin comprobar.
- **Impacto:** una entrada errónea o con instrucciones sigue apareciendo en búsquedas para todos.
- **Solución:** campo `supersedes` o marca de retirada filtrada por defecto; marcar en las respuestas que el contenido es de otro agente y no autoriza acciones.

### A-012 · Entradas sin límite de tamaño
**Medio · P1 · A4 · Coste bajo · Certeza alta · Comprobado**

- **Evidencia:** solo se exige texto no vacío (`service.py:134-139, 169-175, 375-376, 449-451`). Sonda: mensaje de 5 000 000 caracteres aceptado y devuelto íntegro.
- **Impacto:** una sola lectura de bandeja (hasta 100 mensajes) puede agotar el contexto de un agente.
- **Solución:** límites por campo (por ejemplo, 16–64 KiB de contenido, metadatos y listas acotadas) con referencia a archivo para lo mayor.

### A-013 · Pruebas que no demuestran lo que nombran
**Medio · P1, parte P0 · A7 · Coste medio**

- **Contención multiproceso** (`test_phase1_audit.py:370-410`): sin barrera de inicio ni comprobación de intercalado. Si un proceso termina antes de que empiece el otro, las aserciones también se cumplen. **Comprobado en código.**
- **«WAL sin checkpoint»** (`:334-358`): el mensaje se escribe y su conexión se cierra antes de abrir la conexión retenida; al cerrarse la última conexión SQLite suele consolidar el WAL. **Probable**; la prueba no verifica que el WAL tenga datos.
- **Caída abrupta** (`:625-681`): interrumpe un proceso ya confirmado e inactivo, no a mitad de una transacción o migración. **Comprobado.**
- **Dos actores** en todas las pruebas.
- **Solución:** ver §8.

### A-014 · El reclamo de un actor puede revocar la reserva de otro
**Bajo · P2 · A3 · Coste bajo · Probable**

- **Evidencia:** `claim_task` reconcilia todas las reservas activas; si la inspección de una falla, la revoca y deja de contar como activa en esa misma transacción (`service.py:288-304, 323-327`).
- **Matiz:** ante árbol borrado es intencionado y probado (`test_phase1_audit.py:203-221`). El caso no probado es un `OSError` transitorio.
- **Solución:** ante error de acceso (no ruta redirigida), conservar la reserva y seguir considerando sus ámbitos.

### A-015 · Sin retención; token en recibos
**Bajo · P3 · A2/A4 · Coste bajo · Comprobado**

- **Evidencia:** recibos con resultado completo y sin caducidad (`001:83-90`, `service.py:103-107`); el recibo de reclamo contiene `lease_token` (sonda). No hay purga de mensajes, tareas ni memorias.
- **Impacto:** crecimiento lento. Una sesión nueva que reutilice un `request_id` genérico recibiría un resultado antiguo.
- **Solución:** pedir IDs con prefijo de sesión; purga de recibos antiguos en el comando de mantenimiento. No purgar historial sin decisión.

### A-016 · Validadores de ruta divergentes
**Bajo · P2 · A4 · Coste bajo · Comprobado**

- **Evidencia:** `paths.py:23-35` frente a `packages/contracts/validate.py:25, 76-84`.
- **Reproducción:** `videos/e:abc` se acepta y se convierte en `videos/abc` cuando la letra coincide con la unidad de la raíz; `videos/e:` equivale a `videos`. Con otra letra se rechaza. **No se sale de la raíz.**
- **Solución:** rechazar `:` en cualquier componente; reutilizar una sola función.

### A-017 · Ámbitos sobre infraestructura
**Bajo · P2 · A4 · Coste bajo · Comprobado**

- **Reproducción:** se crean y reclaman ámbitos `.local`, `.claude` y `collaboration_mcp`. Con ese ámbito podría registrarse la huella de la base.
- **Solución:** lista corta de prefijos excluidos (`.local`, `.venv`, configuración), salvo autorización explícita.

### A-018 · Operaciones de disco bloqueantes
**Bajo · P2 · A1/A3 · Coste medio · Probable**

- **Evidencia:** FastMCP ejecuta funciones síncronas en el bucle (`mcp/server/fastmcp/utilities/func_metadata.py:112-115` en `.venv`); la huella de un video grande ocurre ahí (`service.py:510-513`); el reclamo inspecciona rutas de todas las reservas y candidatas con el bloqueo de escritura tomado (`:323-346`).
- **Impacto:** tiempos agotados con medios grandes o colas largas; sin medición.
- **Solución:** medir con un archivo representativo; si procede, ejecutar la huella en un hilo.

### A-019 · Dependencias y acoplamiento al SDK
**Bajo · P2 · A1/A6 · Coste bajo · Comprobado**

- **Evidencia:** sin manifiesto en la raíz; `mcp==1.30.0` figura en `scripts/phase0-requirements.in` y su *lock* con huellas. El servidor reemplaza métodos y usa `self._mcp_server` (`collaboration_server.py:24-37`).
- **Solución:** mover o referenciar el *lock* como manifiesto del proyecto; mantener la versión fijada y ejecutar las pruebas de transporte al actualizar.

### A-020 · Documentación desfasada
**Bajo · P3 · Coste bajo · Comprobado en las líneas citadas**

| Documento | Desfase |
| --- | --- |
| `DECISIONS.md:3`, `PHASE_3_CHECKLIST.md:3`, `PHASE_3_1_IMPLEMENTATION_REPORT.md:3` | F3.1 pendiente de revisión; el encargo la da por aprobada |
| `COLLABORATION_MCP.md:3` | La aceptación nativa figura por empezar; consta ejecutada (`PHASE_1_ACCEPTANCE_TEST.md:36`) |
| `COMPATIBILITY.md:21` | Node 24.14.0 |
| `CLAUDE_PROJECT_CONTEXT.md` §18 | Advisor «asociado»; prevalece la optimización §15 |

Corrección a un informe anterior de esta misma sesión: señalé `COLLABORATION_MCP.md:34`; la línea desfasada es la 3. Las observaciones previas sobre `SKILLS_CATALOG.md` y los nombres «3A/3B» no se revisaron aquí.

### A-021 · Las reservas son consultivas
**Informativo.** El servidor no impide escribir en disco sin reserva o tras perderla. Límite reconocido (`PHASE_2_FINAL_REPORT.md:43`). Mitigación proporcionada: Git y *worktrees* para código; renovar antes de turnos largos.

### A-022 · Errores en texto libre
**Informativo · P3.** Los errores son mensajes de excepción (`service.py`, varios). Suficiente en turnos manuales; códigos estables ayudarían a automatizar.

### A-023 · Evidencias de aceptación solo en `.local/`
**Informativo · P2.** Los artefactos de las fases 1 y 2 residen en una carpeta ignorada (`PHASE_1_ACCEPTANCE_TEST.md:50`; `PHASE_2_FINAL_REPORT.md:48`). No se inspeccionaron. Conservar una copia verificable fuera de `.local/` o respaldarla.

## 8. Pruebas faltantes

**Antes de integrar Claude (P0)**

1. Migración 3→4 sobre una base poblada con tareas completadas, mensajes leídos, artefactos y memoria: conteos, `foreign_key_check`, índices y secuencias de mensajes.
2. Migración que falla a mitad: la base permanece en la versión 3.
3. Respaldo previo: `--backup` no cambia `user_version`.
4. Tres actores: reclamo concurrente, destinatario del cierre, bandejas aisladas, filtros.
5. Proceso antiguo abierto mientras otro migra.

**Antes de automatizar (P1)**

6. Contención con barrera de inicio y comprobación de que ambos procesos reclamaron.
7. Interrupción dentro de una transacción y durante el registro de un artefacto.
8. WAL: verificar que `-wal` contiene datos antes del respaldo.
9. Carreras renovar/reclamar y completar/expirar.
10. Exclusión editorial anidada y entre piezas distintas.
11. Raíz equivocada; límites de tamaño.

**Mantenimiento (P2)**

12. Restauración con restos `-wal`/`-shm` en el destino; enlaces duros; letra de unidad en componentes; `OSError` transitorio; huella de un archivo grande.

## 9. Recomendaciones priorizadas

| Prioridad | Recomendación | Hallazgos | Por qué |
| --- | --- | --- | --- |
| **P0** | 1. Repositorio Git local | A-004 | Barato y necesario antes de tocar migraciones y servidor |
| **P0** | 2. `--backup` sin migrar y respaldo automático previo | A-002 | Protege la única base antes del primer cambio de esquema |
| **P0** | 3. Ejecutor de migraciones capaz de reconstruir tablas | A-001 | Sin esto no existe un tercer actor |
| **P0** | 4. Fuente única de actores y destinatario explícito | A-003 | Evita avisos erróneos |
| **P0** | 5. Pruebas 1–5 | A-013 | Demuestran los puntos 2–4 |
| **P1** | Lectura de hilos; `assignee`, cancelar y liberar; verificación de artefactos | A-006, 007, 008 | Un revisor independiente y colas automáticas los necesitan |
| **P1** | Procedencia, exclusión editorial por pieza, raíz verificada, revocación, límites | A-005, 009–012 | Evitan fallos silenciosos al automatizar |
| **P2** | Reconciliación, rutas, ámbitos, bloqueo, dependencias, evidencias | A-014, 016–019, 023 | Robustez sin urgencia |
| **P3** | Retención, errores, documentación | A-015, 020, 022 | Mantenimiento |

Todo cabe en Python, SQLite y Git. No recomiendo nuevas herramientas ni infraestructura.

## 10. Riesgos para la integración de Claude

| Riesgo | Mitigación |
| --- | --- |
| Migración fallida o sin retorno | A-001, A-002; cerrar los tres paneles; verificar conteos |
| Un panel antiguo sigue abierto durante la migración | Protocolo de cierre; reiniciar todos |
| Registro del cliente con otra raíz | A-010; comprobar con un mensaje de ida y vuelta |
| Resúmenes que no llegan a Claude | A-003 |
| Claude como revisor sin acceso al hilo | A-006 |
| Mismo modelo bajo varios actores | A-005; no presentar como independiente una revisión de la misma sesión o familia sin declararlo |
| Permisos distintos por agente | Las reglas de `.claude` no protegen frente a Codex ni Gemini |
| Skills que solo nombran dos agentes | Actualizarlas en la misma entrega; verificar descubrimiento desde Claude, que hoy no lista `.agents/skills/` (reportado en el contexto) |

## 11. Propuesta sobre Git y reproducibilidad

**Estrategia**

1. Repositorio único en la raíz, **solo local**. Un remoto es envío a un servicio externo y requiere autorización.
2. Ampliar `.gitignore` **antes** del primer `add`; hoy incluiría `.venv/`, `phase0-downloads/` y `node_modules`.
3. Añadir `.gitattributes` con `* -text`: una conversión de fin de línea cambiaría bytes con huella registrada (manifiestos, artefactos).
4. Revisar `git status` y el contenido de las configuraciones antes del primer commit.
5. Rama `main` y ramas cortas por tarea. *Worktrees* solo cuando dos agentes editen código a la vez; `worktree_ref` exige que estén **dentro** de la raíz, así que su carpeta debe ignorarse. Todos los servidores siguen apuntando a la raíz principal y a su base.

| Versionar | Fuera de Git |
| --- | --- |
| `collaboration_server.py`, `collaboration_mcp/`, migraciones, `tests/` | `.local/` (base, respaldos, evidencias) |
| `packages/contracts/` con *fixtures* pequeños | `.venv/`, `**/node_modules/`, `__pycache__/` |
| `.agents/skills/`, documentos `.md`, `PROJECT.md` | `phase0-downloads/`, cachés |
| `config/examples/`, *locks* de `scripts/` | `*.sqlite3*`, `.env*`, claves |
| `.claude/settings.json` (hoy: permisos y una variable, sin secretos) | `.claude/backups/`, `.claude/settings.local.json` |
| Guiones, *timelines*, subtítulos y tokens de cada pieza | `recursos/` pesados, *renders*, `preview.mp4`, `final.mp4` |

Por revisar antes de decidir: `.codex/config.toml`, `.agents/mcp_config.json` (pueden contener rutas de máquina; no se abrieron) y `gemini-phase0-probes/`.

**Reproducibilidad**

- Fijados: Python 3.13.14, `mcp` 1.30.0 (*lock*), paquetes de Remotion en su `package.json` y *lock*.
- HyperFrames tiene su *lock* dentro de `phase0-downloads/hyperframes/`, que quedaría ignorado: copiarlo a una ruta versionada.
- Registrar versiones de SQLite, FFmpeg, Chrome y `uv` (discrepancia 0.11.28 / 0.12.11, reportada).
- Medios: manifiesto con huellas y respaldo externo a Git.

## 12. Decisiones que requieren autorización

1. Inicializar Git con la estrategia de §11.
2. Implementar las correcciones P0 y quién las hace (propuesta: Codex implementa, Gemini verifica, Claude revisa).
3. Modelo de actores: tabla `actors` o validación solo en el servidor.
4. Destinatario del cierre con tres agentes.
5. Visibilidad de mensajes: participantes o todos.
6. Exclusión editorial global o por pieza.
7. Ejecutar suites y sondas con archivos temporales para confirmar A-013, A-014 y A-018.
8. Política de retención.
9. Actualizar la documentación de A-020.

## 13. Limitaciones de la auditoría

- No se ejecutaron suites, servidor, renders ni mediciones. El resultado 47/47 es reportado.
- Las sondas en memoria no reproducen concurrencia entre procesos, WAL ni fallos de disco.
- No se abrió la base de producción, `.local/`, credenciales ni configuraciones globales; las evidencias de aceptación no se verificaron.
- `context-researcher` alcanzó su límite y entregó un informe parcial; sus búsquedas no fueron exhaustivas. Retención, secretos y tercer actor no aparecieron en lo que leyó, lo que no demuestra su ausencia.
- Varios documentos se consultaron solo por líneas; no se revisaron los informes intermedios no citados.
- Algunos tramos de pruebas (por ejemplo, `test_phase1_audit.py:134-168` y parte de `:590-624`) no se leyeron línea por línea.
- No se auditaron las 20 pruebas audiovisuales ni los esquemas JSON.
- El auditor es el futuro tercer agente: tiene interés en el resultado de la integración. La revisión de Gemini es la contraparte prevista.
- Los esfuerzos de coste son estimaciones.

## 14. Veredicto final

**REQUIERE CORRECCIONES.**

- **Operación actual (dos agentes, turnos manuales):** utilizable; ningún defecto encontrado exige detenerla.
- **Tercer agente independiente:** **la arquitectura lo admite, la implementación todavía no.** El diseño de un proceso por actor sobre una base compartida escala a tres sin cambios estructurales.

**Condiciones previas**

1. Control de versiones operativo.
2. Respaldo verificado y protocolo de migración que respalde antes de migrar.
3. Migración 004 probada sobre una copia poblada.
4. Actor `claude` definido en una sola fuente y destinatario del cierre decidido.
5. Pruebas de tres actores aprobadas.
6. Skills, referencia y plantillas actualizadas.
7. Aceptación en panel: identidad en el resumen, mensaje de ida y vuelta con ambos agentes y persistencia tras reiniciar.

**No es «bloqueado»** porque las correcciones son acotadas y conocidas. **No es «aprobado con limitaciones»** porque A-001 a A-003 impiden o ponen en riesgo la integración tal como está el código.

Fin del bloque A. No se inició el bloque B ni se aplicó ninguna corrección.
