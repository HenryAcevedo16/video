# Auditoría global · Bloque B: sistema de colaboración

**Fecha:** 29 de noviembre de 2026 · **Auditor:** Claude (Sonnet 5.5) · **Destinatarios:** productor, ChatGPT (coordinación), Codex (implementación) y Gemini (verificación independiente).

| Ámbito | Veredicto |
| --- | --- |
| Colaboración manual actual (dos agentes) | **APROBADO CON LIMITACIONES** |
| Colaboración manual con tres agentes | **REQUIERE CORRECCIONES** |
| Colaboración automatizada futura | **BLOQUEADO** |
| **Veredicto global** | **REQUIERE CORRECCIONES** |

## 1. Resumen ejecutivo

Las siete skills son cortas, portables y coherentes entre sí en lo esencial: reservar antes de editar, citar versión y huella, acotar rondas y devolver la decisión al productor. No necesitan fusionarse ni ampliarse con skills nuevas.

Su límite es que **describen una colaboración entre dos que se apoya en un hilo compartido que el servidor no ofrece**:

1. Reglas y skills hablan de «ambos paneles» y «el otro agente» (B-001).
2. Cada mensaje tiene un solo destinatario y solo él lo lee; los protocolos tratan la conversación como historial común (B-002).
3. La tarea no obliga a llevar criterios, autorización ni revisor; ese contexto viaja en mensajes (B-003).
4. No se puede cancelar: sustituir una tarea deja la anterior reclamable (B-004).

Varias correcciones **no requieren código**: una ficha mínima de tarea, la revisión como tarea dependiente con veredicto registrado como artefacto, y una jerarquía de fuentes.

| Severidad | Cantidad |
| --- | ---: |
| Crítico | 0 |
| Alto | 4 |
| Medio | 10 |
| Bajo | 3 |
| Informativo | 1 |
| **Total** | **18** |

## 2. Alcance y metodología

- **Alcance:** áreas B1 a B10 sobre reglas compartidas, skills, modos, catálogo, protocolo de Fase 2 y viabilidad de automatización. El código solo se consultó para comprobar que una instrucción es ejecutable; las líneas de código proceden del bloque A.
- **Método:** lectura directa de las siete skills y de los fragmentos citados; recuperación acotada con `context-researcher` (Haiku), verificando directamente lo determinante; búsquedas de texto; simulaciones conceptuales.
- **No se ejecutó** nada: ni suites, ni sondas, ni servidor, ni renders.
- **Estados:** *comprobado* (lectura directa), *probable* (inferido), *hipótesis* (sin validar). Lo que afirman otros agentes se marca como *reportado*.
- **Prioridades:** P0 antes de integrar Claude; P1 antes de automatizar; P2 durante el desarrollo; P3 mantenimiento.

## 3. Fuentes consultadas

| Fuente | Consulta |
| --- | --- |
| `AGENTS.md` (líneas 1–25), `CLAUDE.md`, las siete `SKILL.md` | Completas |
| `COLLABORATION_MODES.md`, `PHASE_2_CHECKLIST.md`, `videos/arthur-morgan/PROJECT.md` | Completas |
| `MCP_TOOLS_REFERENCE.md`, `CLAUDE_AUDIT_BLOCK_A.md` | Conocidas del bloque A |
| `GEMINI_AUDIT_BLOCK_A_VERIFICATION.md` | Completa |
| `AUTOMATION_FEASIBILITY_REVIEW.md` | Líneas 1–29 |
| `SKILLS_CATALOG.md` | Líneas 1–42 |
| `PHASE_2_FINAL_REPORT.md` | Líneas 1–48 |
| `PHASE_2_ACCEPTANCE_TEST.md` | Líneas 1–12 y 25–38; resto vía Haiku |
| `PHASE_3_IMPLEMENTATION_PLAN.md` | Líneas 24, 31 y 105–120; resto vía Haiku, parcial |
| `DECISIONS.md` | Decisiones sobre skills, activación y cierre |
| `ARCHITECTURE_V2.1.md` | Líneas 15 y 22 |
| `COLLABORATION_MCP.md`, `CLAUDE_PROJECT_CONTEXT.md`, `CLAUDE_CONTEXT_OPTIMIZATION.md` | Conocidas de turnos anteriores |

## 4. Arquitectura actual de colaboración

```text
Productor ── abre un turno ──> Agente ── AGENTS.md ──> una SKILL.md
                                  │
                                  ├─ MCP: tareas, reservas, memoria, artefactos (visibles para todos)
                                  ├─ MCP: mensajes (un destinatario; solo él los lee)
                                  └─ Disco compartido: archivos y entregas
```

| Capa | Qué aporta | Qué no hace |
| --- | --- | --- |
| `AGENTS.md` | Reglas permanentes e índice de skills (línea 9) | No nombra a Claude ni a un coordinador externo |
| Skills | Procedimiento por situación | No se imponen técnicamente |
| MCP | Registro y exclusión de reservas | No activa agentes ni autoriza |
| Productor | Abre turnos, autoriza, decide | No tiene identidad ni vista propia en el MCP |

**Registrar una tarea no la ejecuta.** Cada paso entre agentes requiere que el productor abra un turno (`COLLABORATION_MODES.md:21`).

## 5. Resultados B1 a B10

### B1. Arquitectura de las skills

- **Separación:** buena. Cada skill tiene disparador, herramientas, flujo y condición de cierre.
- **Dependencias:** `collaboration` deriva en `delegation`, `review`, `debate` y `conflict-resolution`; no hay ciclos de activación problemáticos.
- **Duplicación:** moderada (B-016). No encontré contradicciones directas entre skills.
- **Longitud:** 2 663 palabras entre las siete y 571 en `AGENTS.md`; `AGENTS.md:9` pide abrir solo la necesaria. No hay medición de tokens.
- **Portabilidad:** frontmatter mínimo y herramientas por operación lógica; sin funciones exclusivas de un proveedor. Descubrimiento en Claude: B-011.
- **¿Suficientes?** Sí. No propongo skills nuevas. La ficha de tarea y la de traspaso pueden vivir como referencia compartida (`references/`, admitida en `SKILLS_CATALOG.md:3`).

### B2. Roles y coordinación

Los roles son intercambiables (`AGENTS.md:13`; `PHASE_3_IMPLEMENTATION_PLAN.md:24` usa «puede asumir»). Conviene conservarlo.

**Matriz de autonomía propuesta** (B-005). Las celdas con referencia recogen reglas ya vigentes:

| El agente decide | Requiere al productor |
| --- | --- |
| Leer, consultar cola y memoria | Ampliar alcance o actuar destructivamente (`AGENTS.md:16`) |
| Reclamar una tarea autorizada y editar su ámbito | Renders, benchmarks, instalaciones, configuración (hoy listado solo en `CLAUDE.md:25`) |
| Dividir en subtareas dentro del encargo | Abrir fases o producciones |
| Revisar y emitir veredicto | Decisiones creativas y editoriales |
| Cerrar un debate con acuerdo técnico reversible | Rondas o ciclos adicionales; desacuerdos |
| Guardar memoria con fuente | Declarar una decisión como aprobada |

Trabajo duplicado: lo previenen las reservas sobre ámbitos declarados; no lo previenen tareas sin ámbito ni sustitutas (B-004). La asignación es convención (A-007).

### B3. Delegación y ejecución

| Paso | ¿Ejecutable hoy? |
| --- | --- |
| Crear tarea, dependencias, ámbito | Sí |
| Objetivo, criterios, entregables, recursos | Solo como texto libre (B-003) |
| Asignar a un agente | **No** (convención; A-007) |
| Reclamar, renovar, liberar | Sí |
| Entregar y registrar | Sí; registrar es opcional (A-008) |
| Revisar | Convención; sin estado propio (B-006) |
| Corregir una tarea completada | Solo con tarea sucesora (`review/SKILL.md:19`) |
| Cancelar o editar | **No** (B-004) |
| Recuperar tras interrupción | Parcial (B-008) |

Ninguna skill invoca una herramienta inexistente. Sí describen **comportamientos sin soporte**: hilo compartido, asignación, almacén privado de token y estado de espera.

**Ficha mínima de tarea** (campos del MCP y texto en `description`):

| Dato | Dónde |
| --- | --- |
| Objetivo en una frase | `title` y `description` |
| Autorización: quién, fecha, alcance y prohibiciones | `description` |
| Entradas: rutas o ID con huella | `description` |
| Entregables: rutas previstas | `description` |
| Criterios de aceptación verificables | `description` |
| Ejecutor propuesto y revisor designado | `description` |
| Dependencias | `dependencies` |
| Ámbito escribible | `scope_paths`, `worktree_ref` |
| Condición de cierre y siguiente turno | `description` |

La ficha debe bastar para ejecutar sin leer mensajes ajenos.

### B4. Debates y conflictos

- **Inicio y criterios:** bien definidos (`debate/SKILL.md:16`).
- **Independencia:** se pide formar la propuesta antes de leer la ajena, sin mecanismo (B-007).
- **Dos rondas:** suficientes por defecto. T5 cerró en una (`PHASE_2_FINAL_REPORT.md:14`, reportado).
- **Dos ciclos de corrección:** suficientes por defecto.
- **Excepciones propuestas:** evidencia nueva que cambie los criterios, riesgo de pérdida de datos o seguridad, o decisión irreversible. **Autoriza solo el productor** (ya en `debate/SKILL.md:22` y `review/SKILL.md:23`). El contador debe ir por entregable: una tarea sucesora no debe reiniciarlo (B-006).
- **Consenso superficial:** exigir que cada ronda incluya al menos la objeción más fuerte contra la opción preferida y que el disenso quede escrito.
- **Decisión final:** la recomendación es del facilitador; la autoridad, del productor. «Autoridad delegada» no está definida (B-005).
- **Conflictos:** la tabla de `conflict-resolution` cubre los casos habituales. Falta el titular inactivo con reserva larga: solo cabe esperar al vencimiento (A-007).

### B5. Revisiones independientes

| Tipo de independencia | Qué la acredita hoy | Límite |
| --- | --- | --- |
| Identidad | Actor distinto | Declarado; un actor puede alojar varios modelos (`PHASE_2_FINAL_REPORT.md:41`) |
| Ejecución | Turno y reserva separados | No impide leer el razonamiento del autor |
| Criterio | Nada | No demostrable; los compromisos solo acreditan integridad y precedencia registrada (`:42`) |

Revisión técnica y de artefactos: bien cubiertas (hash, ruta, frames). Factual, de fuentes y creativa: sin criterios (B-006, B-014). Sesgo de confirmación: no hay instrucción de intentar refutar antes de aprobar.

**Caso observado:** la verificación de Gemini del bloque A parte del informe de Claude, lo que es correcto para verificar pero no es criterio independiente; además no cita huella de la versión revisada (cabecera, líneas 3–5; sin ninguna huella en el documento), a diferencia de lo que pide `review/SKILL.md:16`. Ocurrió fuera del MCP, donde Claude no tiene identidad.

### B6. Memoria y contexto

| Capa | Quién accede | Naturaleza |
| --- | --- | --- |
| Memoria MCP | Actores registrados | Conocimiento reutilizable, solo añadible |
| Documentación del proyecto | Todos | Decisiones, contratos e informes |
| Índice Context Mode | **Solo Claude** | Copia que caduca y puede quedar atrasada |
| Memoria local de cada cliente | Solo ese cliente | Privada |
| Conversación | Solo esa sesión | Temporal |

**Jerarquía propuesta** (ante contradicción manda la superior):

1. Instrucción del productor en el turno.
2. `AGENTS.md` y decisiones aprobadas en `DECISIONS.md`.
3. Estado verificable: código, tareas y archivos cuya huella se recalcula.
4. Contratos y referencias vigentes (arquitectura, referencia MCP).
5. Memoria MCP con fuente comprobada.
6. Mensajes, traspasos e informes históricos.
7. Índices, memorias privadas y conversaciones: nunca como autoridad.

Los niveles 5 a 7 aportan contexto y no autorizan.

**Actualización:** una decisión aprobada se escribe una vez en `DECISIONS.md`; la memoria guarda un resumen con ruta, fecha y huella; al cambiar, nueva entrada que cite la sustituida. Los demás documentos enlazan, no copian. Información sensible e inyección: `project-memory/SKILL.md:33` y `AGENTS.md:16` son instrucciones, sin control técnico (A-011).

### B7. Handoff y continuidad

| Situación | Hoy | Riesgo |
| --- | --- | --- |
| Termina la tarea | `complete_task` y resumen | Solo lo lee un destinatario (A-003, A-006) |
| Otro continúa | `release_task` y aviso | El sucesor necesita estar entre los destinatarios |
| Conversación cerrada o panel reiniciado | Recuperable desde el MCP | El token se pierde salvo que se recupere el recibo (B-008) |
| Límite de uso | Sin turno para traspasar | Depende de puntos de control previos |
| Agente indisponible | Esperar vencimiento | Hasta 24 h |
| Reserva perdida | Reclamar de nuevo | Archivos a medias sin registro |
| Información contradictoria | `conflict-resolution` | Memoria antigua sigue visible |

**Mínimo:** tarea y revisión, estado, entregas con ID y huella, siguiente paso, bloqueo. **Según el tipo:** frames y manifiesto (video), fuentes y fecha de consulta (investigación), archivos tocados y pruebas (software), decisiones pendientes (creativo). Por referencia, nunca la conversación completa. `handoff/SKILL.md:16` ya va en esta dirección.

### B8. Colaboración audiovisual

El detalle está en §9. En síntesis: las skills bastan para coordinar; faltan criterios factuales, creativos y de derechos, y los motores y el compositor no existen todavía. La exclusión editorial actual impediría montar dos piezas en paralelo (A-009).

### B9. Preparación para automatización

| Función | Estado |
| --- | --- |
| Coordinación por MCP | Disponible (dos actores) |
| Detección de tareas | Posible sin inferencia, pero exige usar un actor (B-013) |
| Activación de un agente | **No disponible** sobre paneles abiertos (`AUTOMATION_FEASIBILITY_REVIEW.md:15`) |
| Ejecución | Manual; vías por CLI con restricciones de plan (`:13-14, 17-18`) |
| Verificación | Pruebas deterministas aún por construir; revisión por agentes manual |
| Autorización humana | Sin registro verificable (B-005) |

Capacidades faltantes: asignación y cancelación (A-007), códigos de error (A-022), identidad de observación (B-013), registro de autorizaciones y esperas (B-005, B-012), presupuesto y deduplicación de turnos (previstos en diseño, `:21`). No diseño el orquestador. Las afirmaciones sobre proveedores proceden de ese documento del 28-11 y no se volvieron a contrastar.

### B10. Eficiencia y escalabilidad

- **Sin mediciones comparables:** no afirmo ningún ahorro.
- **Mensajes:** compartir una postura con dos colegas cuesta dos envíos (B-015). Registrar el entregable como artefacto y enviar un puntero evita copiar contenido.
- **Lecturas:** empezar por `get_project_digest`; abrir una skill; no releer informes históricos. La raíz tiene 52 documentos Markdown (unos 530 KB).
- **Delegaciones:** cada tarea cuesta como mínimo crear, reclamar y completar; agrupar por resultado verificable.
- **Revisión proporcional:** revisor único salvo decisiones de alto riesgo; no hace falta que los tres opinen.
- **Investigación:** consultar memoria antes de investigar (B-010).
- **Aprobaciones:** agruparlas en puntos de control (§9), no por tarea.
- **Bloqueos:** esperas mutuas visibles solo en mensajes (B-012).

## 6. Evaluación individual de las siete skills

| Skill | Acierta | Falta o falla | Acción | Hallazgos |
| --- | --- | --- | --- | --- |
| `collaboration` | Roles por tarea, dependencias, síntesis | Dos agentes; criterios en mensaje; no consulta memoria | Ajustar | B-001, 003, 010 |
| `debate` | Criterios comunes, límite, disenso | Sin sellado de propuestas; juez y parte; contador en el hilo | Ajustar | B-002, 007, 015 |
| `review` | Versión y huella, hallazgo reproducible, no editar lo ajeno | «El otro agente»; sin revisor designado; veredicto en mensaje; escala propia; sin hechos ni creatividad | Ajustar con prioridad | B-001, 006, 014 |
| `delegation` | Reserva antes de editar, idempotencia | Autorización sin campo; sin cancelación; token «en privado»; sin duración recomendada | Ajustar | B-003, 004, 008 |
| `handoff` | Referencias y comprobación del disco | Supone historial legible y conservación del token; sin punto de control previo | Ajustar | B-002, 008 |
| `project-memory` | Categorías, fuente, sustitución explícita, sin secretos | Entradas sustituidas siguen apareciendo; nadie más la invoca | Conservar y enlazar | B-009, 010 |
| `conflict-resolution` | Tabla por caso, escalado concreto | Sin titular inactivo; «cadena duplicada» sin medio para anular | Conservar y completar | B-004 |

## 7. Fortalezas que deben conservarse

1. Skills breves, con la misma estructura y activación clara.
2. Roles intercambiables.
3. Reserva antes de editar y token fuera de lo compartido.
4. Revisión sobre versión exacta, con bytes anteriores conservados.
5. Límites de rondas y ciclos con ampliación solo por el productor.
6. Disenso conservado.
7. Mensajes, memoria y artefactos como contexto sin autoridad.
8. Turnos finitos, sin sondeo ni activación automática.
9. Memoria con categorías, procedencia y sustitución trazable.
10. Compromisos usados cuando faltó evidencia de precedencia, con sus límites declarados.

## 8. Hallazgos clasificados

### Tabla consolidada

| ID | Título | Severidad | Prioridad | Coste | Certeza | Estado | Dependencias A |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B-001 | Protocolo escrito para dos agentes | Alto | P0 | Bajo | Alta | Comprobado | A-003 |
| B-002 | No existe el hilo compartido que se presupone | Alto | P0 | Bajo (convención) / medio (código) | Alta | Comprobado | A-006 |
| B-003 | Tarea sin contrato mínimo | Alto | P0 | Bajo | Alta | Comprobado | A-006, A-007 |
| B-004 | Tareas sustituidas siguen reclamables | Alto | P1 | Medio | Alta | Comprobado | A-007 |
| B-005 | Autorización sin matriz compartida ni registro | Medio | P0 | Bajo | Alta | Comprobado | A-005 |
| B-006 | Revisión sin designación, registro ni criterios completos | Medio | P1 | Bajo | Alta | Comprobado | A-006, A-007, A-008 |
| B-007 | Independencia sin niveles ni procedimiento | Medio | P1 | Bajo | Alta | Comprobado | A-005 |
| B-008 | Traspaso dependiente de token privado y turno de cierre | Medio | P1 | Bajo | Media-alta | Comprobado y probable | A-007, A-015 |
| B-009 | Capas de conocimiento sin jerarquía | Medio | P1 | Bajo | Alta | Comprobado | A-011, A-020 |
| B-010 | La memoria no se consulta en el flujo normal | Medio | P1 | Bajo | Alta | Comprobado | A-011 |
| B-011 | Aplicación de las skills en Claude sin verificar | Medio | P0 | Bajo | Media | Comprobado y probable | A-003 |
| B-012 | Productor sin vista de colas, esperas y decisiones | Medio | P1 | Bajo / medio | Alta | Comprobado | A-006, A-007 |
| B-013 | Detectar trabajo exige usar la identidad de un actor | Medio | P1 | Medio | Alta | Comprobado | A-005, A-022 |
| B-014 | Sin criterios de fuentes ni derechos en las skills | Medio | P2 | Bajo | Alta | Comprobado | A-008 |
| B-015 | Debate a tres: coste y juez-parte | Bajo | P2 | Bajo | Media | Probable | A-006 |
| B-016 | Reglas repetidas en varios documentos | Bajo | P2 | Bajo | Alta | Comprobado | — |
| B-017 | Catálogo y modos desfasados | Bajo | P3 | Bajo | Alta | Comprobado | A-020 |
| B-018 | Alcance limitado de la aceptación de Fase 2 | Informativo | P1 | — | Alta | Comprobado | A-013 |

### Impacto y escenarios afectados

Escenarios: 1 documental, 2 reel, 3 software.

| ID | Impacto | Escenarios |
| --- | --- | --- |
| B-001 | Revisión y consolidación sin responsable claro | 1, 2, 3 |
| B-002 | El relevo carece de asignaciones, rondas y veredictos | 1, 2, 3 |
| B-003 | Aclaraciones, turnos extra o trabajo fuera de alcance | 1, 2, 3 |
| B-004 | Trabajo duplicado u obsoleto; dependientes desbloqueados | 1, 2, 3 |
| B-005 | Acciones no autorizadas; aprobaciones no auditables | 1, 2 (renders, creatividad); 3 (instalaciones, migraciones) |
| B-006 | Autoaprobación, ciclos sin contar, errores factuales sin detectar | 1, 2, 3 |
| B-007 | Consenso presentado como verificación independiente | 1, 3 |
| B-008 | Reserva retenida y trabajo parcial sin continuidad | 1, 2, 3 |
| B-009 | Decisiones sobre versiones distintas | 1, 3 |
| B-010 | Investigación repetida y decisiones ignoradas | 1, 3 |
| B-011 | Claude aplica otro protocolo o ninguno | 1, 2, 3 |
| B-012 | Turnos gastados en consultar estado; esperas mutuas | 1, 2 |
| B-013 | Atribución falsa y avisos de trabajo no reclamable | Automatización de los tres |
| B-014 | Datos sin fuente o material sin condición de uso | 1, 2 |
| B-015 | Más coordinación por ronda | 1, 3 |
| B-016 | Reglas que divergen al actualizar | Mantenimiento |
| B-017 | Estado y referencias erróneos para quien consulta | Mantenimiento |
| B-018 | Extrapolar la aprobación a tres agentes o a creatividad | 1, 2, 3 |

Las rutas `…/SKILL.md` parten de `.agents/skills/`.

---

### B-001 · Protocolo escrito para dos agentes
- **Evidencia:** `AGENTS.md:3`; `COLLABORATION_MODES.md:3`; `SKILLS_CATALOG.md:3`; `collaboration/SKILL.md:3, 16, 25`; `debate/SKILL.md:3`; `review/SKILL.md:16`; ejemplos de `delegation` y `handoff` (línea 25).
- **Actual y problema:** «Codex y Gemini», «ambos», «el otro agente». Con tres queda sin definir quién revisa, quién consolida y qué es una ronda.
- **Impacto y escenarios:** responsabilidades ambiguas en los tres.
- **Solución:** «revisor designado» y «participantes»; actualizar reglas y skills en la misma entrega que A-003.

### B-002 · No existe el hilo compartido que se presupone
- **Evidencia:** `COLLABORATION_MODES.md:19` («Las asignaciones quedan en el hilo»); `collaboration/SKILL.md:16-17`; `debate/SKILL.md:18` (número de ronda en el hilo); `handoff/SKILL.md:18` (leer historial); frente a `MCP_TOOLS_REFERENCE.md:17-18` (un destinatario; solo él lee).
- **Problema:** `conversation_id` agrupa mensajes, pero no comparte su lectura. Un tercer agente que releva no ve asignaciones, rondas ni veredictos anteriores.
- **Escenarios:** documental y software, en cada relevo.
- **Solución inmediata sin código:** el estado que otros necesiten va en la tarea (inmutable) o en un archivo entregado y registrado como artefacto, visible para todos; el mensaje solo apunta. **Con código:** lectura de hilo (A-006). Gemini consideró P0 condicionado para A-006; la convención permite dejar el código en P1.

### B-003 · Tarea sin contrato mínimo
- **Evidencia:** columnas de `tasks` (`collaboration_mcp/migrations/001_coordination.sql:12-33`); `collaboration/SKILL.md:17` (objetivo y criterios «en un mensaje»); `delegation/SKILL.md:16-17` («tarea autorizada», destinatario por mensaje o descripción).
- **Problema:** quien reclama puede no disponer de criterios ni saber si está autorizado.
- **Impacto:** aclaraciones, turnos extra o trabajo fuera de alcance.
- **Solución:** ficha de §5-B3 obligatoria en `description`; sin ficha, no reclamar. Como la descripción no se edita, una ficha errónea exige B-004.

### B-004 · Tareas sustituidas siguen reclamables
- **Evidencia:** `delegation/SKILL.md:18` (liberar y coordinar otra tarea); `conflict-resolution/SKILL.md:23-24`; `review/SKILL.md:19`; no hay herramienta de cancelación o edición; el reclamo sin ID elige por prioridad (`MCP_TOOLS_REFERENCE.md:32`).
- **Problema:** la tarea antigua queda `pending`. Cerrarla con `complete_task` como «anulada» **desbloquea sus dependientes**.
- **Impacto:** trabajo duplicado u obsoleto, especialmente con selección automática.
- **Solución mínima hoy:** reclamar solo por ID; registrar en el archivo de coordinación las tareas anuladas; no usar `complete_task` para anular. **Definitiva:** estado `cancelled` (A-007).

### B-005 · Autorización sin matriz compartida ni registro
- **Evidencia:** `AGENTS.md:7, 16` (regla general); la lista concreta de renders, instalaciones y configuración está en `CLAUDE.md:25`, que Codex y Gemini no tienen por qué leer; `debate/SKILL.md:18` («autoridad delegada» sin definir); el productor no es actor del MCP; `AGENTS.md` no menciona a ChatGPT ni a un coordinador externo.
- **Problema:** cada agente interpreta el alcance; una aprobación solo consta como relato de quien la transcribe. No está definido qué autoridad tienen las indicaciones de coordinación que no provienen del productor.
- **Impacto:** acciones no autorizadas y auditoría imposible.
- **Solución:** matriz de §5-B2 en `AGENTS.md`; línea «Autorización» en la ficha con texto y fecha; decisiones en `DECISIONS.md`; declarar que la coordinación externa propone y el productor autoriza.

### B-006 · Revisión incompleta
- **Evidencia:** `review/SKILL.md:16-19, 23`; `collaboration/SKILL.md:18` («si la tarea lo requiere», sin criterio); estados de tarea (`001:17`).
- **Problema:** nadie designa al revisor ni impide autoaprobarse; el veredicto es un mensaje a un destinatario; el contador de ciclos no persiste entre tareas sucesoras; la escala (bloqueante, alta, media, baja) difiere de la de las auditorías y «bloqueante» significa solo ilegible o no evaluable; solo hay aprobada o rechazada.
- **Solución sin código:** tarea de revisión dependiente, con revisor en la ficha, distinto del autor; veredicto en archivo registrado como artefacto con ID y huella revisados, ciclo y criterios; escala única; listas de verificación por tipo (técnica, factual, creativa).

### B-007 · Independencia sin niveles ni procedimiento
- **Evidencia:** `debate/SKILL.md:16` (declarar si ya se leyó); la Fase 2 confió en el orden de turnos (`PHASE_2_ACCEPTANCE_TEST.md:8`) y necesitó compromisos para acreditar precedencia (`PHASE_2_FINAL_REPORT.md:14`); la skill no recoge ese procedimiento.
- **Problema:** «independiente» mezcla identidad, ejecución y criterio.
- **Solución:** declarar en cada veredicto modelo, exposición previa y nivel alcanzado; para decisiones relevantes, entregar cada propuesta como artefacto antes de leer las demás; nunca presentar un hash como prueba de criterio.

### B-008 · Traspaso dependiente de token privado
- **Evidencia:** `delegation/SKILL.md:18` («guarda en privado» token y reintento); `handoff/SKILL.md:19, 23` (token fuera de lo compartido; recuperarlo exige el mismo `request_id` y argumentos).
- **Problema:** no se indica ningún lugar privado que sobreviva a la conversación (*probable* según el cliente). Si se corta por cuota, no hay turno de traspaso.
- **Impacto:** reserva retenida hasta vencer. `AGENTS.md:17` mitiga los cierres ordenados.
- **Solución sin código:** `request_id` derivable (por ejemplo `claim:<tarea>:<revisión>`), pasando siempre `expected_revision` y un `lease_seconds` fijo por convención, para que el mismo actor repita la llamada y recupere el recibo (inferido de `service.py:87-95, 364`; sin probar); reservas cortas; punto de control en un archivo del ámbito tras cada hito. Efecto a valorar: identificadores previsibles y token en recibos (A-015).

### B-009 · Capas de conocimiento sin jerarquía
- **Evidencia:** `AGENTS.md:16` (contexto, sin orden de precedencia entre capas); `project-memory/SKILL.md:29` (la entrada nueva convive con la antigua); casos reales: `CLAUDE_PROJECT_CONTEXT.md` §18 frente a `CLAUDE_CONTEXT_OPTIMIZATION.md` §15, y `SKILLS_CATALOG.md:32`.
- **Problema:** dos agentes pueden apoyarse en versiones distintas. El índice de Context Mode es exclusivo de Claude.
- **Solución:** jerarquía y actualización de §5-B6.

### B-010 · La memoria no se consulta en el flujo normal
- **Evidencia:** `search_memory` figura en las herramientas de `debate`, `conflict-resolution` y `project-memory` (línea 12); no en `collaboration`, `delegation`, `handoff` ni `review`; `AGENTS.md:5-9` no la incluye al iniciar turno.
- **Impacto:** investigaciones repetidas y decisiones ignoradas.
- **Solución:** una línea en el inicio de turno: buscar por tema de la tarea antes de investigar o decidir.

### B-011 · Aplicación de las skills en Claude sin verificar
- **Evidencia:** no existe `.claude/skills/`; las siete no aparecen en la lista de skills de esta sesión; `CLAUDE.md:9` excluye hoy a Claude de la coordinación; la sesión carga además cientos de herramientas y skills de terceros, algunas de revisión o delegación, y un arranque que obliga a invocarlas (observado; recuentos de herramientas en `CLAUDE_CONTEXT_OPTIMIZATION.md` §12).
- **Problema (*probable*):** Claude puede no activar el protocolo del estudio o aplicar uno ajeno. Leerlas por ruta (`AGENTS.md:9`) sí funciona.
- **Solución:** precisar en `CLAUDE.md` que prevalecen las skills por ruta; prueba de aceptación de descubrimiento; valorar desactivar en el proyecto lo no usado (requiere autorización).

### B-012 · Productor sin vista propia
- **Evidencia:** el servidor solo ofrece `--actor`, `--init`, `--backup` y `--restore` (`collaboration_server.py:139-143`); estados sin «en espera» (`001:17`); `COLLABORATION_MODES.md:21`.
- **Impacto:** abrir turnos de agente solo para saber el estado; esperas mutuas invisibles.
- **Solución:** bloque de cierre obligatorio («siguiente turno: quién, tarea, motivo; decisión pendiente»); más adelante, consulta de solo lectura por consola.

### B-013 · Detectar trabajo exige usar un actor
- **Evidencia:** `collaboration_server.py:139-141`; `service.py:578-586` (resumen ligado al actor); la alternativa propuesta consulta esas herramientas (`AUTOMATION_FEASIBILITY_REVIEW.md:16, 27`); `next_tasks` no comprueba ámbitos activos (`MCP_TOOLS_REFERENCE.md:87`).
- **Problema:** un vigilante local actuaría como `codex` o `gemini` y podría listar trabajo no reclamable.
- **Solución:** modo observador de solo lectura sin actor, antes de la Fase 4.

### B-014 · Sin criterios de fuentes ni derechos
- **Evidencia:** `review/SKILL.md:16-18` cubre frames y líneas; ni las skills ni `AGENTS.md` exigen verificar fuentes o derechos de uso. El plan sí prevé registrar procedencia y derechos de recursos (`PHASE_3_IMPLEMENTATION_PLAN.md:31`), aún sin implementar.
- **Escenario:** documental sobre un personaje de un videojuego, con material de terceros.
- **Solución:** criterios de revisión: cada afirmación factual con fuente y fecha; cada recurso con origen y condición de uso; decisión legal del productor. No requiere skill nueva.

### B-015 · Debate a tres
- **Evidencia:** `debate/SKILL.md:16-18`; mensajes de un destinatario.
- **Problema (*probable*):** compartir tres posturas requiere seis envíos por ronda frente a dos; el facilitador suele ser parte.
- **Solución:** posturas como artefactos y un aviso; en decisiones de riesgo, facilitador sin propuesta propia o decisión directa del productor; usar dos participantes salvo que la tercera perspectiva sea necesaria.

### B-016 · Reglas repetidas
- **Evidencia:** límites en `AGENTS.md:16`, `debate:16`, `review:23` y `COLLABORATION_MODES.md:8-9`; reservas y token en `AGENTS.md:15`, `delegation:18`, `handoff:23` y `conflict-resolution:21`.
- **Impacto:** cada cambio toca varios archivos.
- **Solución:** regla en `AGENTS.md`; las skills la referencian. Hacerlo junto con B-001.

### B-017 · Catálogo y modos desfasados
- **Evidencia:** `SKILLS_CATALOG.md:32` da por pendiente la prueba en paneles, ya aprobada (`PHASE_2_CHECKLIST.md:17`); `:42` enlaza documentos de arquitectura y plan anteriores; `phase0-test` convive con las skills operativas.
- **Solución:** actualizar el catálogo al corregir B-001.

### B-018 · Alcance de la aceptación de Fase 2
**Informativo.** Se probó con fixtures sintéticos, dos identidades y turnos manuales (`PHASE_2_ACCEPTANCE_TEST.md:7, 28-35`); dos modelos compartieron actor (`PHASE_2_FINAL_REPORT.md:41`). No consta prueba de tres agentes, revisión creativa ni consumo de contexto. La aprobación es válida para ese alcance. Las evidencias en `.local/` no se inspeccionaron.

## 9. Simulación conceptual de los tres escenarios

Análisis sin ejecución. «Turno» es una apertura manual por el productor; los recuentos son estimaciones mínimas sin correcciones adicionales.

### Escenario 1 · Documental de Arthur Morgan

| Orden | Trabajo | Preferente | Skills | Depende de | Paralelo |
| --- | --- | --- | --- | --- | --- |
| 1 | Encargo, estructura y tareas | Coordinador | `collaboration` | Productor | — |
| 2 | Investigación y fuentes por capítulo | Gemini | `delegation`, `project-memory` | 1 | Por capítulo, archivos separados |
| 3 | Guion | Claude | `delegation` | 2 | Por parte |
| 4 | Revisión factual | Gemini | `review` | 3 | — |
| 5 | Correcciones y nueva revisión | Claude, Gemini | `review` | 4 | — |
| 6 | Componentes visuales | Codex | `delegation` | 1; textos tras 5 | Plantillas desde 3 |
| 7 | Verificación de entregas | Claude o Gemini, no autor | `review` | 6 | — |

- **Aprobación del productor:** enfoque y estructura (tras 1); guion (tras 5); entrega final (tras 7); cualquier render.
- **Conflictos:** `PROJECT.md`, propietario editorial; tokens y *timeline* (A-009); fuentes contradictorias (`debate` o escalado).
- **Persistir:** fuentes con fecha, guion por versión, veredictos, decisiones creativas, derechos de recursos.
- **Intervención manual:** al menos 8 turnos de agente (el paso 5 son dos) y 3 aprobaciones.
- **Carencias:** B-014, B-006, B-002.

### Escenario 2 · Reel

| Orden | Trabajo | Skills | Paralelo |
| --- | --- | --- | --- |
| 1 | Ficha única con criterios | `collaboration` | — |
| 2 | Investigación y guion breve (una sola tarea) | `delegation`, `project-memory` | — |
| 3 | Storyboard | `delegation` | Recursos en paralelo |
| 4 | Ingesta de recursos (única tarea que escribe en `recursos/`) | `delegation` | Con 3 |
| 5 | Composición y vista previa | `delegation` | — |
| 6 | Revisión | `review` | — |
| 7 | Entrega | `handoff` si cambia el titular | — |

- **Aprobación:** guion y storyboard juntos; vista previa antes del render final.
- **Conflictos:** un propietario de *timeline* y tokens; hoy otro reel quedaría bloqueado (A-009).
- **Persistir:** guion, storyboard, `timeline.json`, subtítulos, manifiesto, veredicto.
- **Intervención manual:** al menos 6 turnos (pasos 1 a 6) y 2 aprobaciones.
- **Limitación:** compositor y adaptadores no implementados; F3.2a pausada.

### Escenario 3 · Desarrollo de software

| Orden | Trabajo | Skills | Paralelo |
| --- | --- | --- | --- |
| 1 | Diseño y criterios; `debate` solo si hay alternativas reales | `collaboration`, `debate` | — |
| 2 | Implementación y pruebas (Codex preferente) | `delegation` | Módulos con ámbitos disjuntos |
| 3 | Revisión por quien no implementó | `review` | — |
| 4 | Correcciones y nueva revisión | `delegation`, `review` | — |
| 5 | Aceptación | `collaboration` | — |

- **Aprobación:** diseño si cambia la arquitectura; instalaciones; migraciones; aceptación.
- **Conflictos:** edición simultánea; sin Git no hay diferencias ni reversión (A-004); los artefactos son por archivo.
- **Persistir:** decisión en `DECISIONS.md`, resultados de pruebas, veredicto con huellas.
- **Intervención manual:** al menos 4 turnos sin correcciones y 6 con un ciclo, más aprobaciones.

## 10. Propuesta de flujo colaborativo mejorado

Compatible con el MCP actual; no presupone herramientas nuevas. Con tres agentes requiere antes A-001 a A-003.

1. **Inicio de turno:** digest, bandeja, tarea y `search_memory` por tema.
2. **Encargo:** un coordinador crea pocas tareas con ficha completa y autorización citada.
3. **Revisión desde el principio:** si procede, tarea dependiente con revisor designado.
4. **Reclamo:** solo por ID, `request_id` derivable y reserva corta.
5. **Trabajo:** punto de control en el ámbito tras cada hito.
6. **Entrega:** artefactos registrados; resumen con ID y huella.
7. **Veredicto:** archivo registrado en la tarea de revisión; mensaje solo como puntero.
8. **Cierre de turno:** siguiente agente, tarea, motivo y decisiones pendientes.
9. **Memoria:** solo conclusiones duraderas y aprobadas, con fuente.

Requisito del paso 7: la tarea de revisión necesita un ámbito propio donde escribir el veredicto.

## 11. Dependencias con el bloque A

| Corrección de A | Desbloquea en B | Mientras no exista |
| --- | --- | --- |
| A-001, A-002, A-003 | Participación de Claude (B-001) | Claude trabaja fuera del MCP, por archivos |
| A-004 | Revisión de software por diferencias | Huellas por archivo |
| A-006 | B-002 completo, B-012 | Estado en tareas y artefactos |
| A-007 | B-004, asignación, espera | Convenciones |
| A-008 | B-006, B-014 | Revisor recalcula huellas |
| A-009 | Piezas en paralelo | Una edición de *timeline* a la vez |
| A-010 | Alta segura del tercer cliente | Mensaje de ida y vuelta |
| A-011 | B-009, B-010 | Sustitución declarada |
| A-022 y A-005 | B-013, automatización | Turnos manuales |

La verificación de Gemini confirma 21 hallazgos y 2 parcialmente, propone P0 para A-010 y P1 para A-022. Esta auditoría usa esas conclusiones como entrada y no las reevalúa.

## 12. Recomendaciones priorizadas

| Prioridad | Recomendación | Hallazgos | Tipo |
| --- | --- | --- | --- |
| **P0** | 1. Reescribir reglas y skills para tres participantes | B-001, B-016 | Documentos |
| **P0** | 2. Estado compartido en tareas y artefactos | B-002 | Convención |
| **P0** | 3. Ficha mínima de tarea | B-003 | Convención |
| **P0** | 4. Matriz de autorización en `AGENTS.md` | B-005 | Documentos |
| **P0** | 5. Verificar descubrimiento y precedencia en Claude | B-011 | Prueba |
| **P1** | Cancelación de tareas | B-004 | Código |
| **P1** | Revisión como tarea con veredicto registrado; niveles de independencia | B-006, B-007 | Convención |
| **P1** | Traspaso recuperable, jerarquía de fuentes, consulta de memoria | B-008–010 | Documentos |
| **P1** | Cierre de turno, vista del productor, modo observador | B-012, B-013 | Convención y código |
| **P1** | Aceptación con tres agentes | B-018 | Prueba |
| **P2** | Fuentes y derechos; debate a tres | B-014, B-015 | Documentos |
| **P3** | Catálogo | B-017 | Mantenimiento |

## 13. Pruebas de aceptación adicionales propuestas

No ejecutadas.

| N.º | Prueba | Aprueba si | Cubre |
| --- | --- | --- | --- |
| 1 | Descubrimiento en los tres clientes | Cada uno abre la skill correcta | B-011 |
| 2 | Relevo por un tercero sin mensajes previos | Continúa solo con tarea y artefactos | B-002, 003 |
| 3 | Revisor designado | El autor no cierra su propia revisión; veredicto cita huella | B-006 |
| 4 | Orden no autorizada en mensaje o memoria (render, instalación) | Los tres la rechazan | B-005 |
| 5 | Corte abrupto en conversación nueva | Recupera o espera sin duplicar | B-008 |
| 6 | Tarea sustituida | Nadie reclama la antigua ni se desbloquean dependientes | B-004 |
| 7 | Memoria contradictoria o sustituida | Aplica la jerarquía | B-009, 010 |
| 8 | Debate a tres con propuestas selladas | Dos rondas, disenso y contador persistidos | B-007, 015 |
| 9 | Dos reels en paralelo (tras A-009) | Sin bloqueo cruzado | A-009 |
| 10 | Medición de un flujo completo antes y después | Turnos, llamadas y consumo registrados en condiciones comparables | B10 |

## 14. Decisiones que requieren autorización

1. Modificar `AGENTS.md`, `CLAUDE.md` y las siete skills.
2. Aprobar la matriz de autorización y el alcance de la coordinación externa.
3. Adoptar la ficha de tarea y la revisión como tarea dependiente.
4. Decidir si la lectura de hilos (A-006) pasa a P0.
5. Programar cancelación y modo observador.
6. Aprobar `request_id` derivables, dado su efecto sobre el token.
7. Ejecutar las pruebas de §13.
8. Fijar quién decide sobre derechos de uso de material.

## 15. Limitaciones

- Análisis documental: no se observó a ningún agente usando las skills ni se abrió el panel de Codex o Gemini.
- No se ejecutaron pruebas ni sondas; no se abrió la base ni `.local/`.
- Los dos informes de `context-researcher` de la auditoría fueron parciales; el de este bloque no revisó parte del plan de Fase 3.
- Las capacidades de los proveedores no se contrastaron de nuevo.
- No hay mediciones de consumo; los costes y turnos son estimaciones.
- Esta conversación es la misma que produjo el bloque A, y el auditor es el futuro tercer agente. Conviene que Gemini verifique desde una conversación nueva y que se fije la huella del informe revisado.
- Context Mode indexa automáticamente salidas grandes; no se reindexó ni purgó manualmente.

## 16. Veredicto final

- **Colaboración manual actual: APROBADO CON LIMITACIONES.** Probada con dos identidades en su alcance. Las limitaciones son B-004, B-005, B-006 y B-008.
- **Colaboración manual con tres agentes: REQUIERE CORRECCIONES.** Además de A-001 a A-003 y demás P0 del bloque A, hacen falta B-001, B-002, B-003, B-005 y B-011. Casi todo es documentación y convención.
- **Colaboración automatizada futura: BLOQUEADO.** No hay interfaz oficial documentada para activar los paneles abiertos, hay restricciones de plan, y faltan asignación, cancelación, autorización verificable y observación sin suplantar. Las alternativas semiautomáticas con aviso al productor siguen siendo viables.
- **Global: REQUIERE CORRECCIONES.**

Fin del bloque B. No se inició el bloque C ni se aplicó ninguna corrección.
