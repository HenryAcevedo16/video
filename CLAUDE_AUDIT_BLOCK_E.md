# Consolidación global · Bloque E: plan maestro de implementación

**29 de noviembre de 2026** · Autor: Claude Code (`claude-sonnet-5-5`), sin registro como actor MCP · Destinatarios: productor y ChatGPT (coordinación); después, Gemini Hydrogen (verificación) y Codex (implementación, cuando se autorice) · Encargo: [ENCARGO_BLOQUE_E.md](ENCARGO_BLOQUE_E.md), 8.313 bytes, SHA-256 (16) `1eb2717bb4b7c7a4`.

Este informe consolida y propone. **No autoriza ni ejecuta nada.** Codex y Gemini no deben actuar hasta la revisión del productor.

**Etiquetas:** `[A]` comprobado en esta sesión · `[H]` documentado en informes anteriores · `[I]` inferencia · `[P]` propuesta no aprobada · `[Ext]` afirmación externa no contrastada aquí.

## 1. Resumen ejecutivo

| Medida | Resultado |
| --- | --- |
| Hallazgos originales conservados | **77** (A 23, B 18, C 23, D 13), ninguno eliminado |
| Elementos consolidados | **26** (K01–K26) |
| Hallazgos nuevos del bloque E | **5** (E-001–E-005: 4 medios, 1 bajo) |
| Registro total | **82** entradas |
| Severidad de los 77 | 0 críticos, 19 altos, 37 medios, 15 bajos, 6 informativos |
| Verificación de los 77 | 71 confirmados y 6 parciales según verificadores; **70 y 7** con la reclasificación de D-004 |
| Paquetes de implementación | **26**: 14 de integración (W00–W13), 11 audiovisuales (AV0–AV10), 1 de automatización bloqueado (F4) |
| Pruebas consolidadas | **43** (P-00–P-42); ninguna ejecutada |
| Decisiones pendientes | **29** |

**Conclusiones**

1. La arquitectura (Python MCP `stdio`, SQLite WAL, raíz compartida) se conserva. Claude no puede registrarse hoy como actor.
2. **No todo P0 bloquea lo mismo.** De 24 P0 consolidados, 1 bloquea la puerta de Git, 16 la migración, 6 solo el registro de Claude y 1 la aceptación.
3. Se propone **cancelación con estado explícito**, en contra de la recomendación aditiva de D-005: el código v3 abierto ignora una cancelación aditiva y podría reclamar la tarea (E-001).
4. El plan G0–G9 necesita tres ajustes: desplegar textos junto con el servidor (E-002), ensayar permisos, subagente y Context Mode **antes** del registro (E-003) y rechazar procesos antiguos (E-001).
5. La automatización sigue bloqueada. La producción audiovisual real sigue bloqueada. F3.2a no consta autorizada.

**Ruta crítica de integración:** G0 → G0.5 → W01 → W02 → W03 → W04 → W06 → W07 → W10 → W11. W05 debe llegar a W07; W08 y W09 deben cerrar antes de W10. Si DEC-08 aplaza la lectura de hilos, W04 sale de la ruta.

## 2. Inicio, inventario y cobertura (E1)

### Condiciones de inicio

| Condición | Resultado `[A]` |
| --- | --- |
| Conversación nueva | Cumple. ID `4ec876b8-ec2c-4509-b2c0-bfc5345214e9`, primer registro 13:31:20Z, sin registros de resumen. Distinto de `0cb4100a…` (D), `0a0f8e0a…`, `581b61dd…` y `221ea22f…` |
| E1–E8 y marcador | Recibidas; `FIN DEL ENCARGO — BLOQUE E COMPLETO.` en la línea 29 |
| Modelos | Principal `claude-sonnet-5-5`; dos `context-researcher` sin parámetro `model`, ambos registran `claude-haiku-5-5` |
| Advisor y Opus | `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1`; 0 registros `advisorModel` en los registros revisados; sin Opus |
| Cliente | 2.1.332, entrada `claude-vscode` |
| Estado del árbol | Sin `.git`, `.mcp.json` ni `.claude/skills/`; migraciones 001–003 |

La comprobación de modelos y Advisor cubre el hilo principal y los dos subagentes hasta el momento del último recuento, anterior a la entrega.

### Auditorías (leídas íntegramente y de forma directa por Sonnet)

| Documento | Bytes | SHA-256 (16) | Líneas leídas | Autor o verificador declarado |
| --- | ---: | --- | --- | --- |
| CLAUDE_AUDIT_BLOCK_A.md | 43.962 | `f232b94983431588` | 1–574 | Claude Sonnet 5.5 |
| GEMINI_AUDIT_BLOCK_A_VERIFICATION.md | 25.061 | `ce118f427b0f36d7` | 1–183 | `gemini`, Gemini Hydrogen |
| CLAUDE_AUDIT_BLOCK_B.md | 40.480 | `768bef87e0636372` | 1–548 | Claude Sonnet 5.5 |
| GEMINI_AUDIT_BLOCK_B_VERIFICATION.md | 22.210 | `41e2169ba88615c2` | 1–181 | `gemini`, Gemini Hydrogen |
| CLAUDE_AUDIT_BLOCK_C.md | 51.360 | `38ba42e6b10de2af` | 1–666 | Claude Sonnet 5.5 |
| GEMINI_AUDIT_BLOCK_C_VERIFICATION.md | 36.449 | `2b720e4aca85de01` | 1–219 | Gemini Hydrogen, conversación `221ea22f…` |
| CLAUDE_AUDIT_BLOCK_D.md | 48.953 | `10aa6a90f158df81` | 1–579 | `claude-sonnet-5-5` |
| GEMINI_AUDIT_BLOCK_D_VERIFICATION.md | 50.245 | `c5dbc887ba2e05fa` | 1–510 | **Claude Sonnet 4.6 en Antigravity** (no Gemini Hydrogen), conversación `221ea22f…` |

La huella y el tamaño de la verificación D coinciden con los del encargo. Los nombres previstos existen sin diferencias.

Huellas completas:

```text
f232b94983431588b473359f0f81d2d9b1786d73c7f75d81938e52539dfebbee  CLAUDE_AUDIT_BLOCK_A.md
ce118f427b0f36d7c54c930e3bdac45e691d53daba555467d161aab7e172e541  GEMINI_AUDIT_BLOCK_A_VERIFICATION.md
768bef87e0636372baaad40641c5f71b97ad2411d616904656a69361b48fcbd6  CLAUDE_AUDIT_BLOCK_B.md
41e2169ba88615c2bdec02b24974a075eb41f685d6b6b1982fb9f88c07a1471d  GEMINI_AUDIT_BLOCK_B_VERIFICATION.md
38ba42e6b10de2afd862abfd5e25f2520b27e7a3c832efd9107cca65050dd18e  CLAUDE_AUDIT_BLOCK_C.md
2b720e4aca85de011867095a898e6edffc7318833e34ca96eddf08a3e0f6a351  GEMINI_AUDIT_BLOCK_C_VERIFICATION.md
10aa6a90f158df818fac7061be34639fc3f78af26d009c772334a2fbbb0c82f0  CLAUDE_AUDIT_BLOCK_D.md
c5dbc887ba2e05facecd868cf1ac26f378443248377a794e5f292ce354ef6587  GEMINI_AUDIT_BLOCK_D_VERIFICATION.md
```

### Resto de fuentes

| Fuente | Lectura |
| --- | --- |
| `AGENTS.md` (`31d4438c0a064db5`), `CLAUDE.md` (`3ba744cc0c40dd1b`) | Contexto inicial |
| `DECISIONS.md` (`8e59e10845d09a8a`), `COLLABORATION_MODES.md` (`fc099f54c419fe01`), `SKILLS_CATALOG.md` (`d129734c36240ab0`), `AUTOMATION_FEASIBILITY_REVIEW.md` (`695138f0d436616a`) | Directa, completa |
| `PHASE_3_IMPLEMENTATION_PLAN.md` (`eed307cbc8638a5a`), `POST_NODE_UPGRADE_REGRESSION_REPORT.md` (`830d811e86c4fb60`), `CLAUDE_CONTEXT_OPTIMIZATION.md` (`682fb59c94d53984`) | Directa, completa por rangos |
| Siete skills operativas | Directa, completa; huellas iguales a las de D |
| Informes de fase: plan general, listas, resultados, correcciones, implementación, aceptación, riesgos y auditorías de Gemini de las fases 0–3 | Vía `context-researcher` (Haiku), completos salvo lo indicado abajo |
| `GEMINI_PHASE_0_REPORT.md`, `ENVIRONMENT_REPORT.md` | Haiku líneas 1–60 aprox.; el resto directo (60–204 y 61–84) |
| `PHASE_1_INTEGRATION_REPORT.md` | Haiku completo; directo 1–20 y 58–69 |
| Código `[A]` | `database.py` 1–109; `service.py` 1–165, 180–444, 555–599; `collaboration_server.py` 134–169; migraciones 001 y 003; `settings.json` 1–20 y recuento (43 `deny`, 6 `ask`) |

Huellas de código sin cambios respecto a D `[A]`: `service.py` `e7059988e2d3f172`, `database.py` `0985fea3cbb6840f`, `collaboration_server.py` `cea66c6955b852e5`, `paths.py` `1fba9b280e157111`. La evidencia de línea de A–D sobre esos archivos sigue vigente.

No se leyeron `VIDEO_POC_PLAN.md`, `VIDEO_PIPELINE.md`, `MCP_TOOLS_REFERENCE.md` ni `ARCHITECTURE_V2.1.md` completos (no figuran en E1; de la arquitectura solo líneas puntuales). Los dos informes de Haiku son lectura delegada: sus citas no determinantes no se reabrieron.

## 3. Registro consolidado (E2)

### Recuentos

| Bloque | Total | Alto | Medio | Bajo | Info | Confirmados | Parciales |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| A | 23 | 4 | 9 | 7 | 3 | 21 | A-013, A-020 |
| B | 18 | 4 | 10 | 3 | 1 | 17 | B-006 |
| C | 23 | 8 | 13 | 1 | 1 | 22 | C-011 |
| D | 13 | 3 | 5 | 4 | 1 | 11 | D-003, D-011 |
| **Verificadores** | **77** | **19** | **37** | **15** | **6** | **71** | **6** |
| **Con reclasificación de ChatGPT** | 77 | | | | | **70** | **7** (añade D-004, sin prueba MCP real) |

Ningún verificador refutó hallazgos ni cambió severidades.

### Prioridades

Regla aplicada (encargo E2): P0 antes de la integración según dependencia; P1 antes de la operación correspondiente; P2 antes de la producción o fase afectada; P3 mantenimiento. La severidad no cambia; la **puerta** dice cuándo hace falta.

| Prioridad | Original | Consolidada (77) | Nuevos E | Registro (82) |
| --- | ---: | ---: | ---: | ---: |
| P0 | 17 | 24 | 3 | 27 |
| P1 | 20 | 15 | 0 | 15 |
| P2 | 32 | 31 | 2 | 33 |
| P3 | 7 | 6 | 0 | 6 |
| Sin prioridad | 1 | 1 | 0 | 1 |

Cambios y su origen: A-006 P1→P0 (verificación B; sujeto a DEC-08) · A-007 P1→P0 solo en cancelación (B-004) · A-010 P1→P0 (verificación A) · A-013 P1→P0 en migración y tres actores (verificación A) · A-022 P3→P1 (verificación A) · B-004, B-006 (parte documental) y B-018 P1→P0 (verificación B) · D-012 P2→P1 (encargo E3).

Reparto de los 24 P0: **G1:** A-004. **Hasta G4 (16):** A-001, A-002, A-003, A-006, A-007, A-010, A-013, B-001, B-002, B-003, B-004, B-005, B-006, D-005, D-006, D-007. **Solo registro, G5–G7 (6):** B-011, D-001, D-002, D-003, D-004, D-008. **Aceptación, G8 (1):** B-018.

### Elementos consolidados

| ID | Tema | Hallazgos | Prioridad | Paquete |
| --- | --- | --- | --- | --- |
| K01 | Resguardo y reproducibilidad | A-004, A-019, A-023 | P0 | W01, AV3 |
| K02 | Tercer actor en schema y servidor | A-001, A-003, D-006 | P0 | W02, W03 |
| K03 | Arranque, identidad, migración y reversión | A-002, A-010, D-007 | P0 | W02, W06 |
| K04 | Cancelación y ciclo de vida | A-007, B-004, D-005 | P0 | W03, W12 |
| K05 | Lectura de hilos | A-006, B-002 | P0 | W04 |
| K06 | Identidad de sesión, token y continuidad | A-005, A-015, B-008, D-003 | P0 | W05, W08, W12 |
| K07 | Registro de Claude | D-008 | P0 | W10 |
| K08 | Context Mode | D-004, D-012 | P0 | W08, W09 |
| K09 | Permisos, conectores y límites | A-021, D-001, D-002 | P0 | W08 |
| K10 | Reglas y skills compartidas | B-001, B-011, B-016, D-009 | P0 | W05, W08 |
| K11 | Contrato de tarea y autorización | B-003, B-005 | P0 | W05 |
| K12 | Revisión e independencia | B-006, B-007, B-015 | P0 | W05, W11 |
| K13 | Conocimiento y memoria | A-011, B-009, B-010, D-010 | P1 | W05, W12 |
| K14 | Artefactos | A-008 | P1 | AV4 |
| K15 | Ámbitos y rutas | A-009, A-014, A-016, A-017 | P1 | W12, AV3, AV10 |
| K16 | Robustez del servidor | A-012, A-018 | P1 | AV6 (A-018), AV7 (A-012) |
| K17 | Pruebas y aceptación | A-013, B-018 | P0 | W02, W03, W11 |
| K18 | Observación y automatización | A-022, B-012, B-013, D-011 | P1 | W05, W08, F4 |
| K19 | Documentación vigente | A-020, B-017, D-013 | P3 | W05, W13 |
| K20 | Contratos audiovisuales v2 | C-001, C-002, C-003, C-014, C-015 | P2 | AV2, AV4 |
| K21 | Color, precisión y banco | C-004, C-005, C-016 | P2 | AV1, AV6 |
| K22 | Reproducibilidad de render | C-006, C-007, C-010, C-022, C-023 | P2 | AV3, AV6 |
| K23 | Composición, audio, ingesta y escala | C-008, C-013, C-018 | P2 | AV4, AV6, AV10 |
| K24 | Motores, secuencia y skills audiovisuales | C-011, C-012, C-020 | P2 | AV0, AV5, AV8 |
| K25 | Trabajador | C-017 | P1 | AV7 |
| K26 | Derechos, fuentes y narrativa | B-014, C-009, C-019, C-021 | P2 | AV2, AV10 |

### Matriz de los 77 hallazgos

Columnas: severidad y prioridad (original→consolidada) · estado (C confirmado, Pa parcial) · evidencia citada en la auditoría de origen (`[A]` = reabierta o reobservada en esta sesión) · corrección mínima `[P]` · implementa/verifica (Cx Codex, Gm Gemini, Cl Claude, CG ChatGPT, P productor) · prueba · puerta · relación (`=` mismo defecto, `⊂` contenido, `∩` solape, `←` depende de).

#### Bloque A

| ID | K | Sev · Prio | Est | Evidencia | Corrección mínima | Resp | Prueba | Puerta | Relación |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A-001 | K02 | Alto · P0 | C | `[A]` 001:4-5,27; database.py:50,78-85; sondas A y Gm | Claves foráneas fuera de la transacción, `foreign_key_check`, recrear índices | Cx/Gm | P-02, P-03 | G2→G4 | ← A-002, A-004 |
| A-002 | K03 | Alto · P0 | C | `[A]` collaboration_server.py:159-163; database.py:57-85 | Migrar solo por orden explícita y con respaldo; `--backup` no migra | Cx/Gm | P-04, P-05 | G2→G4 | ∩ D-007 |
| A-003 | K02 | Alto · P0 | C | `[A]` service.py:16,382-384 | Fuente única de actores y destinatario explícito | Cx/Gm | P-09 | G2→G4 | ∩ B-001; E-002 |
| A-004 | K01 | Alto · P0 | C | `[A]` sin `.git`; `.gitignore` solo `.local/` | Exclusiones revisadas, `* -text`, Git local | Cx/Gm, P | P-00 | G1 | base de C-006, C-007 |
| A-005 | K06 | Medio · P1 | C | collaboration_server.py:140; 003:9-20 | Procedencia declarada (cliente, modelo, sesión), sin autenticación | Cx/Gm | P-09, P-20 | G8 declarativa; código antes de F4 | ∩ D-003, B-007 |
| A-006 | K05 | Medio · P1→P0 | C | `[A]` service.py:146-163 | `read_thread` de solo lectura, sin acuse | Cx/Gm | P-11 | G4 | = B-002 |
| A-007 | K04 | Medio · P1→P0 parcial | C | `[A]` 001:17 | P0: cancelación. P1: asignación y liberación forzada | Cx/Gm | P-10 | G4; resto antes de F4 | ⊃ B-004; D-005 |
| A-008 | K14 | Medio · P1 | C | `[A]` service.py:555-560; 375-389 | Verificación en `get_artifact`; entradas en `metadata`; sin artefacto obligatorio | Cx/Gm | P-13 | F3.4a | base de B-006 |
| A-009 | K15 | Medio · P1 | C | paths.py:10-20; service.py:283-285 | Recurso editorial por pieza, según DEC-16 | Cx/Gm | P-14 | Antes de piezas paralelas | |
| A-010 | K03 | Medio · P1→P0 | C | `[A]` collaboration_server.py:149-161; database.py:67 | `--actor` no crea; `--init`; UUID y schema en el resumen | Cx/Gm | P-04 | G2→G4 | base de D-008 |
| A-011 | K13 | Medio · P1 | C | service.py:449-460 | Sustitución o retirada filtrada por defecto | Cx/Gm | P-22 | Antes de F4 | ∩ B-009 |
| A-012 | K16 | Medio · P1 | C | `[A]` service.py:134-144 | Límites por campo | Cx/Gm | P-15 | F3.6 y F4 | base de C-017 |
| A-013 | K17 | Medio · P1→P0 parcial | Pa | test_phase1_audit.py:334-358,370-410,625-681 | Barrera, WAL real, fallo a mitad, tres actores | Cx/Gm | P-02–P-08 | G2 | ∩ B-018 |
| A-014 | K15 | Bajo · P2 | C | `[A]` service.py:288-304 | Un `OSError` transitorio no revoca | Cx/Gm | P-14 | Mantenimiento | |
| A-015 | K06 | Bajo · P3 | C | `[A]` service.py:103-120; 001:83-90 | Política de retención y purga | Cx/Gm, P | P-12 | Mantenimiento | ∩ B-008 |
| A-016 | K15 | Bajo · P2 | C | paths.py:23-35; validate.py:25,76-84 | Rechazar `:` en componentes | Cx/Gm | P-14 | F3.3a | |
| A-017 | K15 | Bajo · P2 | C | paths.py:23-35 | Prefijos de infraestructura protegidos | Cx/Gm | P-14 | Mantenimiento (W12); conviene adelantar a G2 | ∩ D-002 |
| A-018 | K16 | Bajo · P2 | C | service.py:325,510-513 | Medir; huella en un hilo si procede | Cx/Gm | P-15 | F3.4 | ∩ C-022 |
| A-019 | K01 | Bajo · P2 | C | collaboration_server.py:24-37; scripts/phase0-requirements.in | Manifiesto y *lock* referenciados desde la raíz | Cx/Gm | P-01 | F3.3a | ∩ C-006 |
| A-020 | K19 | Bajo · P3 | Pa | COLLABORATION_MCP.md:3 `[A]`; COMPATIBILITY.md:21 | Actualizar lo realmente desfasado (§11) | Cx/Gm | P-24 | Mantenimiento | ∩ B-017, D-013 |
| A-021 | K09 | Info · — | C | PHASE_2_FINAL_REPORT.md:43 | Límite declarado; sin corrección | — | P-16 | Declarar en G5 | ∩ D-002 |
| A-022 | K18 | Info · P3→P1 | C | service.py (excepciones) | Códigos de error estables | Cx/Gm | P-25 | F4 | base de B-013 |
| A-023 | K01 | Info · P2 | C | PHASE_1_ACCEPTANCE_TEST.md:50; plan F3:47 `[A]` | Copia verificable de la evidencia de `.local/` en el respaldo | Cx, P | P-00 | G1 | ← A-004 |

#### Bloque B

| ID | K | Sev · Prio | Est | Evidencia | Corrección mínima | Resp | Prueba | Puerta | Relación |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B-001 | K10 | Alto · P0 | C | `[A]` collaboration:3,16,25; review:16; debate:3; MODES:3 | «Participantes» y «revisor designado» | Cl o Cx / no autor | P-19, P-24 | G4 | ∩ A-003 |
| B-002 | K05 | Alto · P0 | C | `[A]` MODES:19; handoff:18; service.py:158-163 | Estado en tarea y artefacto; `read_thread` | Cx/Gm | P-11 | G4 | = A-006 |
| B-003 | K11 | Alto · P0 | C | `[A]` 001:12-33 | Ficha proporcional (§5) | Cl/Gm | P-20 | G4 | ∩ B-005 |
| B-004 | K04 | Alto · P1→P0 | C | `[A]` service.py:338-341,586-593 | Cancelación terminal que no desbloquea | Cx/Gm | P-10 | G4 | ⊂ A-007 |
| B-005 | K11 | Medio · P0 | C | `[A]` AGENTS.md; CLAUDE.md | Matriz de autonomía en `AGENTS.md` | Cl/Gm, P | P-21 | G4 y antes de AV1 | |
| B-006 | K12 | Medio · P1→P0 parcial | Pa | `[A]` review:16-23 | Revisor distinto, veredicto como artefacto, escala única, contador; listas factuales después | Cl/Gm | P-20 | G4 | ← A-007, A-008 |
| B-007 | K12 | Medio · P1 | C | `[A]` debate:16 | Declarar modelo y exposición; sellado solo en decisiones críticas | Cl/Gm | P-20 | G8 | ∩ A-005 |
| B-008 | K06 | Medio · P1 | C | `[A]` delegation:18; handoff:19-23 | Reservas cortas, liberación y punto de control; sin IDs derivables | Cx/Gm | P-12 | G4 | ∩ D-003 |
| B-009 | K13 | Medio · P1 | C | `[A]` project-memory:29 | Jerarquías de autoridad y evidencia (§5) | Cl/Gm | P-22 | G4 | ∩ A-011 |
| B-010 | K13 | Medio · P1 | C | `[A]` `search_memory` solo en debate, conflictos y memoria | Búsqueda al inicio de turno | Cl/Gm | P-22 | G4 | |
| B-011 | K10 | Medio · P0 | C | `[A]` sin `.claude/skills/` | Precedencia por ruta; punteros si falla | P, Cx/Gm | P-19 | G5; prueba en G8 | |
| B-012 | K18 | Medio · P1 | C | collaboration_server.py:139-143 | Bloque de cierre; vista de solo lectura después | Cl, Cx/Gm | P-25 | G4 texto; F4 código | ∩ B-013 |
| B-013 | K18 | Medio · P1 | C | `[A]` service.py:574-599 | Observador sin actor | Cx/Gm | P-25 | F4 | ← A-022 |
| B-014 | K26 | Medio · P2 | C | `[A]` review:16-18 | Criterios de fuentes y derechos | Cl/Gm, P | P-39, P-40 | Producción | ∩ C-009 |
| B-015 | K12 | Bajo · P2 | C | `[A]` debate:16-18 | Posturas como artefacto; dos participantes por defecto | Cl/Gm | P-20 | G8 | ← A-006 |
| B-016 | K10 | Bajo · P2 | C | AGENTS.md y cuatro skills | Regla permanente solo en `AGENTS.md` | Cl/Gm | P-24 | G4 | con B-001 |
| B-017 | K19 | Bajo · P3 | C | `[A]` SKILLS_CATALOG.md:32,42 | Actualizar catálogo | Cx/Gm | P-24 | G4 | ∩ A-020 |
| B-018 | K17 | Info · P1→P0 | C | PHASE_2_FINAL_REPORT.md:41; PHASE_2_ACCEPTANCE_TEST.md:7 | Aceptación compacta con tres actores | Gm, P | P-19–P-23 | G8 | ∩ A-013 |

#### Bloque C

| ID | K | Sev · Prio | Est | Evidencia | Corrección mínima | Resp | Prueba | Puerta | Relación |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C-001 | K20 | Alto · P2 | C | timeline.schema.json:18-50; manifest.schema.json:32-64 | Perfiles enumerados en v2 | Cx/Gm | P-28 | F3.1b | ← DEC-18 |
| C-002 | K20 | Alto · P2 | C | timeline.schema.json:263-362 | Parámetros tipados y recorte | Cx/Gm | P-28, P-36 | F3.1b | ← C-007 |
| C-003 | K20 | Alto · P2 | C | validate.py:210-212 | Fuente `media` compuesta por FFmpeg | Cx/Gm | P-28, P-34 | Decidir F3.1b; implementar F3.4a | ← C-018 |
| C-004 | K21 | Alto · P2 | C | phase0-media.mjs:96-108; verify.mjs:52-62 | Objetivo visual y valores por parche | Gm/Cl, P | P-27 | F3.2a parches; F3.4 | |
| C-005 | K21 | Medio · P2 | C | `[A]` plan F3:47-75 | Congelar protocolo antes de medir | Cx/Gm, P | P-26 | F3.2a | E-004 |
| C-006 | K22 | Alto · P2 | C | verify.mjs:12,38-39; phase0-hyperframes.mjs:18-19 | Navegador, fuentes, GSAP y *lock* fijados | Cx/Gm | P-29 | F3.3a | ∩ A-019 |
| C-007 | K22 | Alto · P2 | C | validate.py:304-319 | Manifiesto v2 con entorno y huellas | Cx/Gm | P-30 | F3.3a | ← C-006 |
| C-008 | K23 | Alto · P2 | C | 298,60 GB por capa en 20 min (cálculo) | Segmentos, presupuesto y limpieza | Cx/Gm | P-35 | F3.4 | ← C-007 |
| C-009 | K26 | Alto · P2 | C | timeline.schema.json:114-159; plan F3:31 `[A]` | Registro de derechos y puerta | Cl/Gm, P | P-39 | Campo F3.1b; puerta Producción | ∩ B-014 |
| C-010 | K22 | Medio · P2 | C | `[A]` POST_NODE:95 | Revalidar motores y grafo combinado | Cx/Gm, P | P-29, P-33 | F3.3a | |
| C-011 | K24 | Medio · P2 | Pa | `[A]` plan F3:13 | Decidir segundo adaptador (§6) | P | P-32 | AV0 | ADR-13; E-005 |
| C-012 | K24 | Medio · P2 | C | `[A]` plan F3:15-18 | Corte extremo a extremo temprano | CG, P | P-33 | F3.4a | ← C-011 |
| C-013 | K23 | Medio · P2 | C | timeline.schema.json:434-540 | `gameplay`, envolventes y sonoridad por perfil | Cx/Gm | P-33, P-35 | F3.4 | ← C-018 |
| C-014 | K20 | Medio · P2 | C | validate.py:259-301 | Anclaje relativo, idioma y SRT/VTT | Cx/Gm | P-36, P-38 | F3.1b | ← C-002 |
| C-015 | K20 | Medio · P2 | C | design.schema.json:84-115 | Zonas seguras por perfil | Gm/Cl | P-32, P-38 | F3.1b | ← C-001 |
| C-016 | K21 | Medio · P2 | C | `[A]` plan F3:38,70 | Profundidad, croma, difuminado | Cx/Gm | P-27, P-33 | F3.4 | ← C-004 |
| C-017 | K25 | Medio · P1 | C | `[A]` plan F3:41-43 | CLI con contrato de trabajo y límites | Cx/Gm | P-37 | F3.6 | ← A-012, B-005 |
| C-018 | K23 | Medio · P2 | C | VIDEO_PIPELINE.md:46 | Ingesta con `ffprobe` y derivado con huella | Cx/Gm | P-34 | Mínimo F3.4a; completo Producción | |
| C-019 | K26 | Medio · P2 | C | Contratos sin enlace guion–fuente | IDs de escena y tabla afirmación–fuente | Cl/Gm | P-40 | Producción | ← B-003 |
| C-020 | K24 | Medio · P2 | C | `.agents/skills/` sin skills audiovisuales | Conjunto mínimo auditado y fijado | Cx/Gm, P | P-41 | F3.5 | ← C-011 |
| C-021 | K26 | Medio · P2 | C | VIDEO_PIPELINE.md:66 | Matriz de licencias y origen de voz | Gm, P | P-42 | Antes de descargar (F3.3a) y Producción | |
| C-022 | K22 | Bajo · P3 | C | validate.py:97-106,144-145 | Caché en vista previa; huella completa al entregar | Cx/Gm | P-15, P-30 | F3.4 | ∩ A-018 |
| C-023 | K22 | Info · P3 | C | poc-450.json:160-186 | Composiciones y fuentes reales | Cx/Gm | P-29 | F3.3a | ← C-006 |

#### Bloque D

| ID | K | Sev · Prio | Est | Evidencia | Corrección mínima | Resp | Prueba | Puerta | Relación |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D-001 | K09 | Alto · P0 | C | `[A]` conectores y órdenes de complementos presentes en esta sesión | Desactivar o denegar lo no usado | P, Cl/Gm | P-16, P-21 | G5 | ∩ B-011 |
| D-002 | K09 | Alto · P0 | C | `[A]` 43 `deny`, 6 `ask`; collaboration_server.py:137-146 | Reglas `ask`/`deny` declaradas consultivas | P, Cx/Gm | P-16 | G5 | ∩ A-021 |
| D-003 | K06 | Alto · P0 | Pa | `[A]` service.py:87-120,356 | Solo sesión principal ≥ 2.1.293; subagentes sin MCP; ID aleatorio | P, Gm | P-12, P-17 | G5; prueba G6 | ∩ A-005, B-008 |
| D-004 | K08 | Medio · P0 | C (CG: Pa) | CLAUDE_CONTEXT_OPTIMIZATION.md:75,86,90 `[A]` | Desactivar en operaciones sensibles hasta canario representativo | P, Cl/Gm | P-18 | G6 | E-003 |
| D-005 | K04 | Medio · P0 | C | `[A]` 001:17,28-32; 003:13-16 | Elegir representación (§4.1) | Cx/Gm, P | P-02, P-10 | G2 | E-001 |
| D-006 | K02 | Bajo · P0 | C | `[A]` service.py:258,303 | `system` fuera de `ACTORS`; claves foráneas solo en `messages` | Cx/Gm | P-02, P-09 | G2 | ← A-001 |
| D-007 | K03 | Medio · P0 | C | `[A]` database.py:80-81,94-96; precedente PHASE_1_INTEGRATION_REPORT.md:59-69 | Adaptar el precedente a v4 y ensayarlo | Cx/Gm | P-06 | G3 | ∩ A-002 |
| D-008 | K07 | Medio · P0 | C | `[A]` sin `.mcp.json` | Ámbito de proyecto, plantilla y registro al final | Cx, P / Gm | P-04, P-19 | G7 | ← A-010, D-003 |
| D-009 | K10 | Bajo · P2 | C | `[A]` SKILLS_CATALOG.md:32; DECISIONS.md:12 | Tabla de huellas y subagente versionado | Cx/Gm | P-19 | G5 | ← A-004 |
| D-010 | K13 | Bajo · P2 | C | Memoria privada sin regla | Una línea en `CLAUDE.md` | Cl/Gm | P-22 | G4 | ∩ B-009 |
| D-011 | K18 | Medio · P1 | Pa | `[A]` programadores presentes | Denegar sin autorización | P, Cx/Gm | P-16 | G5 | ← B-013 |
| D-012 | K08 | Bajo · P2→P1 | C | `[A]` reproducido: lecturas truncadas o denegadas en esta sesión | Paginar y declarar líneas | Todos | P-18 | G4 regla | ∩ D-004 |
| D-013 | K19 | Info · P3 | C | CLAUDE_PROJECT_CONTEXT.md:286,298 | Nota de sustitución | Cl/Gm | P-24 | Mantenimiento | ∩ A-020 |

### Duplicidades y dependencias

| Tipo | Pares | Tratamiento |
| --- | --- | --- |
| Mismo defecto, vista distinta | A-006 = B-002 | Una implementación, dos criterios (código y protocolo) |
| Contenido | B-004 ⊂ A-007; D-005 diseña esa parte | Cancelación en W03; resto de A-007 en W12 |
| Solape parcial | A-003∩B-001 · A-013∩B-018 · A-018∩C-022 · A-019∩C-006 · A-021∩D-002 · B-014∩C-009 · A-020∩B-017∩D-013 · A-005∩D-003 | Compartir paquete o prueba; conservar criterios separados |
| Cadenas duras | A-004→C-006→C-007→C-008 · A-002+A-010→D-008 · C-011→C-020 · C-018→C-003 (parte media) | Definen el orden de §7 |

Dependencia detectada al consolidar: C-003 se implementa en F3.4a, pero C-018 estaba fijado «antes de producción». F3.4a necesita una **ingesta mínima**; se divide su puerta.

### Hallazgos nuevos E

#### E-001 · Un proceso v3 abierto puede seguir escribiendo; la cancelación aditiva no le es visible
**Medio · P0 · G2/G4 · K04, K03 · certeza alta en código, escenario no ejecutado**
- **Evidencia `[A]`:** la versión se comprueba solo en `initialize()` (`database.py:79-81`); ninguna mutación la revisa (`service.py:97-108`). El reclamo toma `status='pending'` (`service.py:328-331`) y el resumen igual (`:586-593`).
- **Qué falta en lo anterior:** A y D3 anotan que un proceso abierto no revalida, pero no lo cruzan con la cancelación aditiva de D-005. La verificación D (T-08) afirma que `database.py:80` «ya implementa este rechazo»: solo ocurre al arrancar.
- **Impacto `[I]`:** tras la 004, un proceso v3 reclamaría una tarea cancelada de forma aditiva y completaría con la regla antigua de destinatario. Además, los registros de Codex y Gemini son globales y fijan esta raíz (`COLLABORATION_MCP.md:3,11`): cualquier ventana de esos clientes, aunque sea de otro proyecto, puede lanzar el servidor.
- **Solución `[P]`:** (1) cerrar todos los clientes y comprobar cero procesos y archivos libres, como en `PHASE_1_INTEGRATION_REPORT.md:7`; (2) estado explícito de cancelación (§4.1); (3) comprobar el schema dentro de cada transacción de escritura para actualizaciones futuras; (4) opcional: disparadores que invoquen una función SQL que solo registren las conexiones nuevas, de modo que el binario v3 falle al escribir `[I]`, a demostrar.
- **Aceptación:** P-07 y P-10.

#### E-002 · El plan publica reglas y skills después de desplegar el servidor nuevo
**Medio · P0 · G4 · K10 · certeza alta en el orden; impacto `[I]`**
- **Evidencia:** `CLAUDE_AUDIT_BLOCK_D.md:521-522` sitúa la migración en G4 y los textos en G5; A-003 exige actualizarlos en la misma entrega.
- **Impacto:** con destinatario explícito, cancelación o hilos, Codex y Gemini operarían con instrucciones del contrato anterior; si el parámetro es obligatorio al autocompletar, fallaría un flujo vigente.
- **Solución `[P]`:** preparar textos en la rama de G2 y desplegarlos en G4. G5 queda solo para el cliente Claude.
- **Aceptación:** P-24.

#### E-003 · Las pruebas que informan las decisiones de G6 exigen un registro que solo ocurre después
**Medio · P0 · G6 · K08, K09 · certeza alta**
- **Evidencia:** G6 decide permisos y Context Mode antes del registro (G7), pero T-22 figura en la aceptación G8 y T-21 requiere a Claude registrado (`CLAUDE_AUDIT_BLOCK_D.md:307,523-525`; `GEMINI_AUDIT_BLOCK_D_VERIFICATION.md:383`). D-004 pide a la vez «probar con base sintética» antes de decidir.
- **Impacto:** se decidiría sin evidencia, o se registraría contra la base real para obtenerla.
- **Solución `[P]`:** ensayo aislado previo (W09): carpeta de proyecto desechable, raíz y base temporales, servidor registrado solo allí, canarios sintéticos; retirar el registro al terminar. Requiere autorización: cambia configuración de cliente.
- **Aceptación:** P-16, P-17 y P-18 antes de G7; repetición reducida en G8.

#### E-004 · F3.2a: criterios nuevos sin versionar y fixture sin marcas de audio
**Medio · P2 · F3.2a · K21 · certeza alta**
- **Evidencia `[A]`:** el protocolo v1 ya fija tolerancias y exige versión propia para revisarlas (`PHASE_3_IMPLEMENTATION_PLAN.md:57-74`; `PHASE_3_CHECKLIST.md:11` pide «umbrales v1»). C y su verificación proponen criterios de rechazo añadidos (salto de degradado, bandas de alfa) sin declararlos v2. `benchmark-240.json` tiene `marks: []` y una pista de voz de 20 frames; las marcas 251.200 y 491.200 (plan, línea 72) son de la prueba de 450 frames, y 491.200 supera las 384.000 muestras del banco.
- **Solución `[P]`:** aprobar un protocolo v2 antes de la primera corrida, sin reclasificar resultados; declarar el audio fuera de F3.2a **o** crear un fixture versionado con marcas. Considerar `F31-O1`: el manifiesto v1 solo representa PNG (`GEMINI_PHASE_3_1_AUDIT.md:49`).
- **Aceptación:** P-26.

#### E-005 · La secuencia alternativa con un solo adaptador deja dependencias sin cumplir
**Bajo · P2 · AV0 · K24 · certeza alta**
- **Evidencia `[A]`:** F3.4 depende de F3.2b y F3.3, y F3.6 de F3.5 (`PHASE_3_IMPLEMENTATION_PLAN.md:15,17`); la prueba de 450 frames incluye escenas HyperFrames (líneas 86-90).
- **Impacto:** si el segundo adaptador se condiciona, F3.4 y la prueba final quedan indefinidos; adelantar F3.6 invierte además la dependencia y el cotejo de F3.5 (línea 16).
- **Solución `[P]`:** al decidir DEC-19 y DEC-20, reescribir la tabla de dependencias y, si procede, la prueba final, en el mismo ADR.
- **Aceptación:** revisión documental dentro de P-24.

## 4. Contradicciones y resoluciones (E3)

### 4.1 Cancelación: aditiva frente a estado explícito

| Criterio | Aditiva (columna o tabla; D-005 y verificación D) | Estado explícito con reconstrucción |
| --- | --- | --- |
| Migración | Menor | Mayor: reconstruir `tasks` y `task_events` con claves foráneas desactivadas (el ejecutor nuevo ya lo necesita para `messages`) |
| Dependencias | La tarea sigue `pending`, no desbloquea | `cancelled` ≠ `completed`: ya no desbloquea, sin código nuevo (`service.py:236,340,591`) |
| Eventos | Sin evento `cancelled` salvo reconstruir `task_events` (CHECK en 003:13-16); si sube la revisión sin evento, queda un hueco | Evento `cancelled` en el historial |
| Índices | Índice nuevo opcional | Recrear `task_list_order`; `artifacts` referencia `task_events` por nombre y quizá no necesite reconstrucción `[I]`, a diferencia de lo que supone D-005 |
| Rutas de código a excluir | Reclamo, resumen (conteos y candidatas), listado, vista, dependencias | Listado y filtro de estados |
| Concurrencia | `BEGIN IMMEDIATE` más `expected_revision` | Igual |
| Terminalidad | Solo por código | CHECK de estado y sin transiciones de salida |
| Proceso v3 abierto | **Reclama la cancelada** | La ignora: solo selecciona `pending` y `claimed` `[A]` |
| Reversión | Restaurar v3 | Restaurar v3 |

**Recomendación `[P]`:** estado explícito, condicionado a que P-02 ampliada pase. Alternativa aceptable: aditiva **solo** con exclusión demostrada de procesos antiguos. Decide el productor (DEC-09).

**Reglas comunes:** cancelar solo una tarea `pending` (o tras liberación o vencimiento), por su autor o último titular; liberación forzada por consola del productor, posterior (A-007). Registrar quién, cuándo y motivo. Frente a reclamo o cierre concurrentes gana la primera transacción y la segunda falla por revisión. No admitir dependencias nuevas sobre una cancelada. Las dependientes existentes quedan bloqueadas para siempre: se cancelan y recrean de forma explícita, sin cascada. Nunca anular con `complete_task`.

### 4.2 Actores y niveles de identidad

| Concepto | Representación `[P]` |
| --- | --- |
| Actor registrado (`codex`, `gemini`, `claude`) | Fuente única; tabla `actors` referenciada solo por `messages` |
| `system` | Interno, en `task_events`; fuera de `ACTORS`, no direccionable ni válido en `--actor` |
| Cliente, modelo, sesión | Procedencia **declarada**, opcional; nunca autenticación |
| Subagente | Sin actor ni herramientas de colaboración |
| Productor, ChatGPT | Fuera del MCP; autoridad y coordinación respectivamente |

`--actor` atribuye; no autentica frente a la cuenta de Windows.

### 4.3 Hilos, acuses y destinatario

- Lee un hilo quien haya emitido o recibido un mensaje de esa conversación, o sea autor o titular (actual o histórico, según eventos) de una tarea del hilo. No requiere cambio de schema.
- «Revisor asignado» no existe como dato: el revisor adquiere acceso al **reclamar** su tarea de revisión, o al recibir un mensaje. Como cualquier actor puede reclamar, es un control cooperativo hasta que exista asignación.
- `read_thread` no acusa. `read_inbox` y los acuses siguen limitados al destinatario.
- Cierre: destinatario explícito; por defecto el autor si es otro actor; obligatorio al completar una tarea propia.

### 4.4 Token y repetición entre sesiones

B-008 propone `request_id` derivable; D-003, aleatorio. Un ID derivable permite a otra sesión del mismo actor recuperar el recibo con su token (`service.py:93-120,356`). **Resolución `[P]`:** ID aleatorio y privado de la sesión; reservas de 300–900 s; liberar en cierres ordenados; tras un corte, esperar el vencimiento. Ningún ID determinista sin P-12 aprobada y decisión (DEC-11). La idempotencia dentro de la sesión se mantiene.

### 4.5 Respaldo, migración y reversión

**Hechos `[A]`:** `backup_to` usa la API de copia en línea de SQLite: produce una instantánea consistente, incluido el contenido confirmado en el WAL, **sin que eso implique un punto de control del origen** (precisa la redacción de la verificación D, DIS-03). Rechaza sobrescribir y comprueba integridad, claves foráneas y versión. Hoy `--backup` llama a `initialize()` antes (`collaboration_server.py:161-163`); con solo 001–003 no cambia una base v3.

**Secuencia `[P]`:**

1. Con el código actual y **antes de que exista la 004 en la raíz en ejecución:** respaldo, restauración de prueba en ruta temporal y copia fuera del disco.
2. Desarrollar en un árbol aparte. Cambiar de rama o fusionar en el árbol raíz **equivale a desplegar**.
3. Ventana: cerrar todas las ventanas de Codex, Antigravity y sesiones de Claude del proyecto; verificar cero procesos del servidor.
4. Respaldo nuevo.
5. Desplegar código y textos juntos.
6. Migrar con orden explícita (`--migrate`, nueva): respaldo automático previo a la transacción y revisión de versión dentro de ella. `--init` solo crea; `--actor` no crea ni migra; `--backup` no migra.
7. Verificar `integrity_check`, `foreign_key_check`, conteos, secuencias, `user_version`, UUID de proyecto y raíz en el resumen. El UUID identifica el linaje: una copia lo conserva `[I]`.
8. **Reversión:** cerrar; exportar en solo lectura lo escrito tras migrar; apartar sin borrar la base v4 con `-wal` y `-shm` juntos; revertir código; restaurar el respaldo v3 en la ruta original; verificar; reabrir. Lo posterior queda solo en la v4 conservada; no hay reimportación automática.

### 4.6 Context Mode (D-004, D-012)

Uso documental. **Desactivado en sesiones u operaciones sensibles** (cualquiera que devuelva token o propuesta sellada) hasta que P-18 pase con canarios sintéticos de varios tamaños, herramientas, hooks, sesiones y persistencia; nunca secretos reales. La sintaxis para desactivarlo por proyecto no está verificada. El subagente tiene `ctx_search` sobre todo el índice (`CLAUDE_CONTEXT_OPTIMIZATION.md:90`): P-17 debe incluirlo. D-012 es P1: ningún «leído íntegramente» sin líneas cubiertas.

### 4.7 Tipos de control

| Tipo | Ejemplos | Límite |
| --- | --- | --- |
| Técnico del servidor o la base | CHECK, claves foráneas, reservas, rutas | Solo para quien usa el MCP; editable por la cuenta |
| Cliente: bloqueo o confirmación | `deny` y `ask` de Claude Code | Solo ese cliente; scripts y herramientas aprobadas los rodean |
| Cumplimiento voluntario | `AGENTS.md`, skills, propiedad editorial, reservas sobre disco | Sin imposición |
| Aislamiento del sistema operativo | **Ninguno** | No se afirma |

### 4.8 Registro de discrepancias

| ID | Discrepancia | Resolución |
| --- | --- | --- |
| DX-01 | 71/6 frente a 70/7 | Se conservan ambos (§3) |
| DX-02 | El archivo `GEMINI_…_D` lo firmó Claude Sonnet 4.6 | No es verificación de otra familia; G9 la exige |
| DX-03 | La verificación D declara conversación nueva con el mismo ID que la C | **Independencia contextual no acreditada.** La atribución de modelo en ese hilo tampoco puede corroborarse desde los informes |
| DX-04 | C se auditó en la misma conversación que A y B (desviación declarada) | Registrado |
| DX-05 | A-006: P1 (A), P1 con P0 opcional (verificación A), P0 (verificación B) | P0 propuesto; DEC-08. No requiere schema |
| DX-06 | Cancelación aditiva recomendada | §4.1 recomienda lo contrario con evidencia |
| DX-07 | Verificación D: T-07 requiere la migración real (G4) | Erróneo para el orden: el ensayo es sobre copia, en G3, antes de G4 |
| DX-08 | Verificación D: el rechazo de T-08 ya existe | Solo al arrancar (E-001). Separar binario v3 abierto y binario nuevo ante schema futuro |
| DX-09 | «La API hace checkpoint» | §4.5 |
| DX-10 | Verificación D: ninguna auditoría evaluó `COLLABORATION_MODES.md` | D lo declara leído y B también; se evalúa en §5 |
| DX-11 | Verificación D, línea 421, rotula B-004 como destinatario explícito | B-004 es cancelación; el destinatario es A-003 |
| DX-12 | D-007: sin procedimiento posterior a la migración | Existe un precedente v2↔v3 (`PHASE_1_INTEGRATION_REPORT.md:59-69`) no citado; falta adaptarlo a v4. Se mantiene confirmado |
| DX-13 | B-008 frente a D-003 | §4.4 |
| DX-14 | Ficha: D5 «sin ficha» en tarea simple; verificación B pide cuatro campos | Consulta no registrada: sin ficha. Tarea registrada: al menos cuatro campos |
| DX-15 | D12 hace imprescindibles B-009 y B-010 (P1) y pospone A-007 aunque B-004 es P0 | Prioridad intacta, puerta G4; A-007 dividido |
| DX-16 | Verificación D: `deny` como «bloqueo técnico» y a la vez «consultivo» | §4.7 |
| DX-17 | D-001 y verificación: sintaxis para limitar conectores pendiente | El proyecto ya recoge opciones documentadas sin aplicar (`CLAUDE_CONTEXT_OPTIMIZATION.md:225-234`); falta probarlas en 2.1.332 |
| DX-18 | A-009: exclusión global quizá intencionada; verificación A la considera defecto | DEC-16 |
| DX-19 | C-011: un adaptador más condicional frente a dos mínimos | DEC-19 |
| DX-20 | A-020: `DECISIONS.md:3` era estado legítimo | Hoy sí está superado por `GEMINI_PHASE_3_1_AUDIT.md:7` |
| DX-21 | D-001 cita 324 herramientas | La medición documentada es de sesión no interactiva (`:215-218`) |
| DX-22 | Informes de Fase 1 con schema 2 y 3 | Prevalece el posterior; el estado actual de la base no se comprobó |

## 5. Colaboración y seguridad (E4)

### Lagunas de la verificación B (V8–V10)

La verificación B cubre V1–V7 y declara que su encargo terminaba en «Revisa B-008».

| Tema | Propuesta `[P]` |
| --- | --- |
| Memoria revocable | Hoy: entrada nueva que cite ID sustituido y motivo. Después (A-011): relación de sustitución o retirada, filtrada por defecto, historial conservado, sin borrar |
| Autoridad (quién puede autorizar) | Productor en el turno → decisiones aprobadas y `AGENTS.md` dentro de su alcance → ChatGPT propone → agentes delegan dentro de lo autorizado. Mensajes, memoria, artefactos e índices **nunca** autorizan |
| Evidencia (qué es cierto) | Estado recalculado (disco, huellas, base) → código → contratos vigentes → memoria con fuente comprobada → informes y mensajes históricos → índices, memoria privada y conversaciones, nunca como prueba |
| Observador | Sin actor, sin reclamar ni acusar, base en solo lectura, evalúa elegibilidad real incluidas colisiones de ámbito, avisa al productor; cola vacía, cero llamadas a modelos. Diseño, no implementación |
| Derechos | Registro por proyecto (origen, titular, condición, usos, atribución, estado) y aprobación del productor **antes de producción**; los fixtures sintéticos quedan fuera |

### Coherencia de `COLLABORATION_MODES.md` y las siete skills `[A]`

| Punto | Resultado |
| --- | --- |
| Límites: dos rondas y dos ciclos | Coherentes (MODES:8-9; debate:16; review:23) |
| Reservas y token privado | Coherentes (delegation, handoff, conflictos) |
| Contradicciones directas entre skills | No se hallaron |
| Dos participantes o paneles | MODES:3; collaboration, review, debate, delegation y handoff (B-001) |
| Hilo compartido presupuesto | MODES:19; handoff:18 (B-002) |
| Veredicto | MODES:17 y review:17 lo envían como mensaje; la propuesta lo exige como artefacto (B-006) |
| Escala de severidad | review:18 usa bloqueante/alta/media/baja; unificar con crítico–informativo |
| Cancelación | Ningún modo la contempla; conflictos:23-24 pide tarea sucesora sin anular la antigua |
| Memoria al inicio | Ausente del flujo normal (B-010) |
| Autoridad y cierre de turno | «Autoridad delegada» sin definir (debate:18); falta bloque de siguiente turno |

### Contratos de tarea y revisión `[P]`

| Nivel | Campos mínimos |
| --- | --- |
| Consulta no registrada | Ninguno |
| Tarea registrada sencilla | Objetivo, alcance, criterio de cierre, autorización citada |
| Implementación o revisión | Además: entradas con ID y huella, entregables, criterios verificables, ejecutor y revisor distinto |
| Alto riesgo (migración, instalación, schema, configuración, render) | Además: referencia explícita a la autorización del productor y condición de reversión |

Sin autorización o criterios, no se reclama. Revisión: actor distinto, versión y SHA-256 exactos, veredicto como artefacto en tarea dependiente con ámbito propio, modelo y exposición previa declarados, máximo dos ciclos contados por entregable aunque haya sucesora. Un SHA-256 acredita bytes y precedencia, **no independencia cognitiva**. Cancelar bloquea dependientes. Ámbitos por pieza, un propietario editorial por archivo.

### Skills, subagente y memoria privada

- Fuente única `.agents/skills/`. Primero referencia por ruta; si P-19 falla, punteros en `.claude/skills/` con solo cabecera y redirección. Sin copias ni *junctions*.
- Haiku: sin actor, sin herramientas de escritura ni de colaboración; su `ctx_search` es un canal a cubrir por P-17.
- Memoria privada de Claude: solo preferencias de trabajo; nunca autoridad.

### Conectores y programadores observados `[A]`

Nombres presentes en esta sesión; presencia, no uso ni estado de permisos. No se invocó ninguno ajeno al encargo.

| Capacidad | Familias | Propuesta `[P]` |
| --- | --- | --- |
| Escribir o publicar en terceros | Drive, Notion, Figma, Supabase, Shopify, Metricool, Windsor.ai, Claude Docs, publicación de artefactos | Denegar en el proyecto |
| Gastar créditos o presupuesto | Dos conectores ElevenLabs, Windsor.ai (publicidad) | Denegar |
| Ejecutar en remoto o controlar navegador | Supabase SQL, Playwright, sandbox de ElevenLabs | Denegar |
| Programar, activar o notificar | `CronCreate`, `ScheduleWakeup`, `RemoteTrigger`, `/schedule`, `/loop`, mensajes entre sesiones, notificaciones | Denegar sin autorización |
| Órdenes inyectadas al arrancar | Varios complementos; uno ordena enviar informes a un proveedor por iniciativa propia | Desactivar los no usados |
| Necesarios | Lectura y edición locales, `collaboration`, Context Mode según DEC-13 | Mínimo privilegio, sin gastos ni publicación |

Instalaciones: cinco documentadas, dos bajo 2.1.293 `[H]` (`CLAUDE_CONTEXT_OPTIMIZATION.md:182-190`). No se re-inventariaron.

### Git local (no ejecutado)

| Antes de `init` o del primer `add` | Detalle `[P]` |
| --- | --- |
| Excluir | `.local/`, `.venv/`, `phase0-downloads/`, `**/node_modules/`, `__pycache__/`, `*.sqlite3*`, `*.db`, `.env*`, claves y credenciales, `.claude/backups/`, `.claude/settings.local.json`, `*.zip`, carpeta de *worktrees*, recursos pesados y renders de `videos/` |
| No excluir por extensión | Hay un `.wav` en los fixtures contratados `[A]`: excluir medios por ruta |
| Rescatar antes de excluir | *Lock* de HyperFrames dentro de `phase0-downloads/`; evidencia de aceptación de `.local/` (al respaldo, no a Git) |
| Revisar a mano | `.codex/config.toml`, `.agents/mcp_config.json`, `config/examples/`, `gemini-phase0-probes/`, `.claude/settings.json` |
| Fijar bytes | `.gitattributes` con `* -text` |
| ZIP inesperado de D | El archivo citado no está en la raíz `[A]`; origen sin determinar. No se manipuló. Aclararlo antes de G1 |
| Remoto | Ninguno sin autorización |

## 6. Arquitectura audiovisual (E5)

**Propuesta conservada, sin aprobar:** híbrida selectiva; Remotion principal provisional; HyperFrames y GSAP complementarios; FFmpeg para medios, video nativo y montaje; Python para coordinación. GSAP limitado a HyperFrames como regla práctica, no imposibilidad técnica. Contratos v1 intactos; v2 en paralelo.

**v2 mínimo:** perfiles `1080×1920@30` y `1920×1080@30` (60 o 30000/1001 solo si una fuente o entrega lo exige), `sourceFps` distinto de `canvas.fps`; fuentes `engine` (parámetros tipados) y `media` (entrada, duración, recorte, posición, mezcla acotada); anclaje relativo a escena o pista; rol `gameplay` y envolventes; zonas seguras por perfil; idioma y SRT/VTT; procedencia, derechos y huella del *timeline* en manifiesto.

### Segundo adaptador

| Aspecto | Dos adaptadores mínimos selectivos | Segundo condicionado |
| --- | --- | --- |
| Coste | Dos integraciones y mantenimiento | Menor al inicio |
| ADR-13 y dependencias | Reordenar | Reescribir dependencias de F3.4 y F3.6 (E-005) |
| Prueba de 450 frames | Válida | Redefinir si no se construye |
| Riesgo | Segundo motor sin necesidad demostrada (C-011) | Paridad sin probar si se añade tarde |

**Recomendación `[P]`:** dos mínimos, **escalonados** (Remotion → corte extremo a extremo → HyperFrames mínimo). Obtiene la integración temprana sin redefinir la prueba. Condicionarlo es válido si el productor prioriza coste. No hay medición que declare ganador.

### Secuencia

| Vigente (ADR-13) | F3.1 → F3.2a → F3.3 → F3.2b → F3.4 → F3.5 → F3.6 → F3.7 |
| --- | --- |
| Propuesta | F3.2a → F3.1b → F3.3a → F3.4a → F3.3b/F3.2b → F3.4 → F3.6 (CLI) → F3.5 → F3.7 |

**ADR-13 no se cambia.** Cambiarlo requiere decisión y nuevo ADR.

### Precisiones que deben fijarse

| Tema | Requisito |
| --- | --- |
| F3.2a | 240 frames, 8 s, 384.000 muestras por canal, corte en 90 (`PHASE_3_1_IMPLEMENTATION_REPORT.md:34`); tolerancias y valores de color fijados y versionados **antes** (E-004) |
| RGB completo frente a Y legal | 32→17 o 44 y 128→115 o 135 son códigos RGB 0–255. En Y 16–235, la verificación C da 30,23 y 115,05 para la curva de cámara BT.709 |
| OETF y EOTF | Elegir pantalla de referencia (sRGB o BT.1886); distinguir etiquetar de transformar; parches en reproductores objetivo |
| Alfa | Premultiplicado a recto antes de componer; mezcla sRGB documentada, no lineal; error en alfa 1–15 medido |
| Caché | Huella de receta (*timeline*, árbol de fuentes, *lock*, tokens, parámetros, fuentes, navegador, FFmpeg, Node, GPU) separada de huella de contenido; entrega siempre con SHA-256 completo |
| Reproducibilidad | Igualdad de bytes en el mismo entorno; tolerancia perceptual entre entornos |
| Segmentación y espacio | Segmentos con márgenes, PNG solo con alfa, limpieza por referencias. 298,60 GB (278,09 GiB) por capa frente a 213,2 GiB libres medidos en su día `[H]` |
| Ingesta | `ffprobe`, cadencia variable a constante, color de captura, 48 kHz, derivado con huella |
| Audio QA | PCM como verdad, AAC una vez, priming sin doble compensación, marcas periódicas y uniones; sonoridad por perfil (−16 ±1 LUFS y ≤ −1 dBTP son de la prueba) |
| Entorno de render | No sobrescribir `USERPROFILE`, `APPDATA` ni `LOCALAPPDATA`: bloqueó Chrome en Fase 0 (`GEMINI_PHASE_0_REPORT.md:111,116`); conciliar con el perfil temporal del plan |
| Trabajador | CLI manual, concurrencia 1, staging, cancelación del árbol; el sandbox del navegador no cubre Node ni FFmpeg |
| Licencias | Versión exacta por componente antes de descargar y antes de producir |
| Derechos | **No se afirma** licencia comercial de los pesos de Fish Speech ni derecho comercial sobre gameplay de Rockstar. La verificación C reporta restricciones `[Ext]`; falta contrastarlas y decidir. La elegibilidad de Remotion consta confirmada `[H]` y depende de la entidad y su tamaño |

No se ejecutaron renders ni benchmarks.

## 7. Plan maestro y puertas (E6)

### Puertas

| Puerta | Condición de salida | Autoriza | Equivalencia con D12 |
| --- | --- | --- | --- |
| G0 | El productor revisa E; Gemini Hydrogen lo verifica | P | G0 |
| G0.5 | Decisiones firmadas, una por una, con fecha y alcance | P | Nueva (verificación D y encargo) |
| G1 | Respaldo verificado y externo; Git local limpio | P | G1 |
| G2 | Código y textos en árbol aparte; pruebas en temporales aprobadas | P | G2 |
| G3 | Reversión ensayada sobre copia | P | G3 |
| G4 | Despliegue conjunto y migración real; aceptación Codex y Gemini | P, **autorización propia** | G4 y G5 |
| G5 | Cliente Claude endurecido | P | G6 |
| G6 | Ensayo aislado aprobado | P | Nueva (E-003) |
| G7 | Registro de Claude | P | G7 |
| G8 | Aceptación de tres agentes | P | G8 |
| G9 | Revisión por **familia de modelo distinta de Claude**, modelo declarado; autorización de uso | P | G9 |

Ningún P0 exclusivo del cliente retrasa la migración.

### Paquetes de integración

Responsable preferente: Codex implementa, Gemini verifica, Claude diseña y revisa, ChatGPT coordina, productor autoriza. Roles intercambiables; nadie aprueba su propia entrega.

**W00 · Decisiones (G0.5)** — Prerrequisito: G0. Alcance: `DECISIONS.md`. Resp.: P, CG. Criterio: DEC-01–DEC-17 y DEC-29 resueltas o aplazadas con puerta. Reversión: ADR sustitutivo. Riesgo: decisiones implícitas. No hacer: dar por aprobado un valor por defecto.

**W01 · Resguardo y Git (G1)** — Prerr.: W00. Alcance: `.gitignore`, `.gitattributes`, copia externa; A-004, A-023. Resp.: Cx/Gm. Criterio: restauración de prueba íntegra; P-00 sin categorías prohibidas y con fixtures presentes. Reversión: retirar el `.git` recién creado, con autorización. Riesgo: añadir secretos o medios. No hacer: remoto, añadir sin revisar, incluir la 004.

**W02 · Ejecutor, arranque e identidad (G2)** — Prerr.: W01. Alcance: `database.py`, `collaboration_server.py`, `tests/`; A-001 (ejecutor), A-002, A-010, A-013. Resp.: Cx/Gm. Criterio: P-03, P-04, P-05, P-07b aprobadas; `--backup` no altera `user_version`; `--actor` sobre raíz vacía falla sin crear archivos. Reversión: Git. Riesgo: fusionar en el árbol en ejecución. No hacer: tocar la base real.

**W03 · Migración 004 y dominio (G2)** — Prerr.: W02, DEC-05, 07, 09, 10. Alcance: `migrations/004_*.sql`, `service.py`, `collaboration_server.py`, `tests/`; A-001, A-003, A-007 (cancelación), B-004, D-005, D-006, A-013. Contenido: `actors`, reconstrucción de `messages` conservando `id`, `sequence` y `read_at`, índices `inbox_sequence` e `inbox_unread`, cancelación, identidad de proyecto, destinatario. Criterio: P-02, P-08, P-09, P-10 aprobadas; conteos idénticos y `foreign_key_check` vacío. Reversión: Git; bases temporales. Riesgo: pérdida de índices o eventos `system`. No hacer: claves foráneas sobre `task_events.actor`; exigir artefacto al completar.

**W04 · Lectura de hilos (G2)** — Prerr.: W03 (mismos archivos), DEC-08. Alcance: `service.py`, `collaboration_server.py`, `tests/`; A-006, B-002. Criterio: P-11; ningún acuse ajeno. Reversión: retirar la herramienta. Riesgo: exposición amplia por reclamo libre. No hacer: cambiar `read_inbox`.

**W05 · Reglas, skills y contrato (preparar en G2, desplegar en G4)** — Prerr.: DEC-06, 07, 08. Alcance: `AGENTS.md`, `CLAUDE.md`, siete skills, `MCP_TOOLS_REFERENCE.md`, `COLLABORATION_MCP.md`, `COLLABORATION_MODES.md`, `SKILLS_CATALOG.md`, `DECISIONS.md`; B-001, B-003, B-005–B-010, B-012, B-015–B-017, D-010, D-012. Resp.: Cl o Cx / revisor no autor. Criterio: P-24; sin supuestos de dos actores; cada herramienta citada existe. Reversión: Git. Riesgo: desfase con el código. No hacer: skills nuevas; duplicar reglas.

**W06 · Reversión y ensayo (G3)** — Prerr.: W03, W04, copia autorizada de la base. Alcance: guía de recuperación y ensayo en raíz temporal; D-007. Resp.: Cx/Gm. Criterio: P-02, P-06 sobre la copia; vuelta a v3 con código anterior y v4 conservada. Reversión: borrar temporales. Riesgo: la copia contiene datos reales: tratarla como `.local/`. No hacer: ensayar sobre la base real.

**W07 · Despliegue y migración real (G4)** — Prerr.: W02–W06, autorización separada, ventana sin clientes. Alcance: árbol raíz y base. Resp.: Cx ejecuta, Gm verifica, P presente. Criterio: §4.5 completo; mensajes `ACEPTACION-FASE-D-*` entre Codex y Gemini; P-01, P-24. Reversión: §4.5 paso 8. Riesgo: ventana abierta en otro proyecto. No hacer: registrar Claude.

**W08 · Cliente Claude (G5; paralelo desde W01)** — Prerr.: DEC-12–15. Alcance: `.claude/settings.json`, `.claude/skills/` si procede, definición del subagente, instalaciones; D-001–D-003, D-009, D-011, B-011. Resp.: P, Cx/Gm. Criterio: sesión nueva que liste solo lo permitido; inventario de huellas. Reversión: respaldo de configuración y conversación nueva. Riesgo: panel inutilizable. No hacer: asumir sintaxis sin comprobar; cambiar configuración de usuario sin permiso.

**W09 · Ensayo aislado (G6)** — Prerr.: W03, W08. Alcance: proyecto desechable fuera de la raíz, registro temporal, base sintética; D-004, E-003. Resp.: Gm, P. Criterio: P-16, P-17, P-18; decisión DEC-13 escrita. Reversión: retirar registro y carpeta; purga de la fuente sintética autorizada. Riesgo: registro que alcance la raíz real. No hacer: secretos reales.

**W10 · Registro (G7)** — Prerr.: W07, W08, W09. Alcance: `config/examples/claude-collaboration.json`, `.mcp.json`; D-008. Criterio: identidad, UUID y schema correctos; en otra carpeta no aparece `collaboration`. Reversión: retirar la entrada y cerrar sesiones; v4 sigue sirviendo a los otros. Riesgo: otra raíz o cliente antiguo. No hacer: ámbito de usuario.

**W11 · Aceptación y revisión (G8, G9)** — Prerr.: W10. Alcance: hilos de aceptación; B-018, B-007, B-015. Resp.: tres agentes, P; revisor no Claude. Criterio: P-19–P-23 y repetición reducida de P-16–P-18. Reversión: volver a G7 o antes. Riesgo: independencia aparente. No hacer: borrar evidencia.

**W12 · Mejoras operativas (P1/P2, tras G9)** — Alcance: resto de A-007, A-005, A-009, A-011, A-014, A-015, A-017. Puede requerir una 005 con el mismo protocolo. Criterio: P-12, P-14, P-22. No hacer: iniciar sin autorización propia.

**W13 · Documentación histórica y retención (P3)** — Alcance: A-020, D-013 y §11. Criterio: P-24. No hacer: reescribir informes históricos; añadir notas.

### Paquetes audiovisuales (Fase 3, independientes de G2–G9)

Prerrequisitos transversales: G1 (Git) antes de código nuevo; matriz de autorización (B-005) antes de ejecutar F3.2a.

| Paq. | Fase · hallazgos | Prerr. | Alcance previsto | Resp. | Criterio medible | Reversión · riesgo · no hacer |
| --- | --- | --- | --- | --- | --- | --- |
| AV0 | Decisiones · C-011, C-012, E-005 | G0.5 | ADR | P, CG | DEC-18–21 escritas | Nuevo ADR · implícitos · no tocar ADR-13 sin decidir |
| AV1 | F3.2a · C-004 (parches), C-005, E-004 | AV0, G1 | `scripts/qa/`, fixture versionado | Cx/Gm | P-26, P-27; protocolo congelado antes | Descartar intentos · cambiar umbrales a posteriori · no incluir motores |
| AV2 | F3.1b · C-001–C-003, C-009, C-014, C-015 | AV1 | `packages/contracts/` v2 | Cx/Gm, Cl | P-28 y 20 pruebas v1 intactas | v1 sigue · sobrediseño · no modificar v1 |
| AV3 | F3.3a · C-006, C-007, C-010, C-023, A-016, A-019, C-021 (descargas) | AV2, DEC-22 | `packages/render/` | Cx/Gm | P-29, P-30 | Git · actualización automática · no descargar sin permiso |
| AV4 | F3.4a · C-003, C-012, C-018 mínimo, A-008 | AV3 | compositor mínimo | Cx/Gm | Reel sintético: P-13, P-33 reducido, P-34 | Git · alcance · no usar material real |
| AV5 | F3.3b/F3.2b · C-011 | AV4, DEC-19 | segundo adaptador | Gm/Cx | P-31, P-32 | Desactivar · paridad · no medir sin protocolo |
| AV6 | F3.4 · C-004, C-008, C-013, C-016, C-022, A-018 | AV4, AV5 según DEC | compositor | Cx/Gm | P-15, P-31, P-33, P-35, P-36 | Git · disco · no producir |
| AV7 | F3.6 · C-017, A-012 | AV6, B-005 | CLI de trabajo | Cx/Gm | P-37 | CLI manual · procesos huérfanos · no MCP audiovisual aún |
| AV8 | F3.5 · C-020 | AV7 | skills fijadas | Cx, Gm | P-41 | Retirar skill · scripts con red · no instalar sin revisar |
| AV9 | F3.7 · aceptación | AV8 | `videos/poc-hibrida/` | Cx; Gm, Cl | 450 frames y caso horizontal corto; P-38 | Conservar intentos · autoaprobación · no usar Arthur Morgan |
| AV10 | Producción · B-014, C-009, C-018, C-019, C-021, A-009 | AV9 | `videos/<proyecto>/` | P y asignados | P-14, P-39, P-40, P-42 | No publicar · derechos · no producir sin aprobación |

### F4 · Automatización: **bloqueada**

Solo diseño futuro (A-022, B-012, B-013, D-011): observador del §5; concurrencia 1; topes de turnos, tiempo y gasto; deduplicación por tarea y revisión; parada manual; aprobación humana; apertura manual siempre disponible. No envolver `agy -p` (restricción de plan, `AUTOMATION_FEASIBILITY_REVIEW.md:14`), no activar el IDE por vías no autorizadas, no asumir que un CLI despierte un panel. `claude -p` y el SDK no están evaluados en el proyecto. Requiere autorización específica (`PHASE_3_CHECKLIST.md:19`).

### Paralelismo sin colisión

| Frente | Archivos propios | Puede ir con | Colisiona con |
| --- | --- | --- | --- |
| W02 → W03 → W04 | `collaboration_mcp/`, servidor, `tests/` | W05, W08, AV1 | Entre sí: **un propietario, en serie** |
| W05 | Documentos y skills (incluido `CLAUDE.md`) | W02–W04, W08 | W13 |
| W08 | `.claude/`, instalaciones | W02–W06 | Ninguno si no edita `CLAUDE.md` |
| AV1–AV4 | `scripts/qa/`, `packages/` | Integración | W02–W04 solo en `tests/`: archivos separados; `DECISIONS.md` con un propietario por iteración |
| W07 | Raíz y base | **Nada** | Todo |

**Ruta crítica audiovisual:** AV0 → AV1 → AV2 → AV3 → AV4 → AV6 → AV7 → AV8 → AV9 → AV10 (AV5 entra antes de AV6 si DEC-19 elige dos adaptadores).

## 8. Pruebas y aceptación (E7)

**Ninguna ejecutada.** Niveles: **U** unitaria · **I** integración temporal · **R** panel o cliente real · **E** aceptación editorial. Limpieza: **L1** borrar el directorio temporal creado · **L2** hilo `ACEPTACION-*`, tareas cerradas o canceladas, sin borrar evidencia · **L3** purgar solo la fuente sintética, con autorización · **L4** conservar entregas e intentos. Evidencia mínima en todas: orden, versiones, huellas, resultado y, en R y E, cliente y modelo.

Origen: 47 regresiones existentes (10 `test_collaboration`, 17 `test_phase1_audit`, 20 contratos; recuento `[A]`, aprobación 47/47 `[H]`) · AT-1–12: pruebas de A §8 · BT-1–10: B §13 · CT-1–14: C §12 · T-01–23: D10.

| P | Origen | Nivel · entorno | Fixture | Resp. | Resultado esperado | Evidencia propia | L |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P-00 | nueva | I · árbol | Lista de exclusiones | Cx/Gm | Sin secretos, base, medios ni cachés; fixtures presentes; evidencia respaldada | Lista de archivos candidatos | L1 |
| P-01 | 47 existentes | I · temporal | Suites actuales | Cx/Gm | Todas pasan; cada expectativa cambiada se justifica (actores, herramientas, schema) | Informe por suite | L1 |
| P-02 | AT-1, T-05 | I · temporal y copia | v3 poblada: completadas, leídos, `expired`, artefactos, memoria | Cx/Gm | Conteos, secuencias, índices, búsqueda e historial iguales; FK vacío | Diferencias antes y después | L1 |
| P-03 | AT-2, AT-7, T-06 | I · temporal | Sentencia que falla y proceso terminado durante la migración | Cx/Gm | Sigue en 3; claves foráneas reactivadas; íntegra | `user_version`, controles | L1 |
| P-04 | AT-3, AT-11, T-04, T-06 | I · temporal | Raíz vacía y errónea | Cx/Gm | `--actor` no crea ni migra; `--backup` no migra; `--init` y `--migrate` explícitos; UUID distinto detectado | Árbol antes y después | L1 |
| P-05 | AT-8 | I · temporal | Conexión que retiene y `-wal` con tamaño y frames comprobados | Cx/Gm | El respaldo contiene lo pendiente | Tamaño del WAL y consulta | L1 |
| P-06 | AT-12, T-07 | I · copia | v4 con datos posteriores y auxiliares | Cx/Gm | Vuelve a v3; v4 conservada; exportación completa | Huellas | L1 |
| P-07 | AT-5, T-08 | I · temporal | (a) binario v3 abierto; (b) binario nuevo ante schema futuro | Cx/Gm | (a) hoy escribe: documentar; con guarda, falla; (b) rechaza dentro de la transacción | Errores y filas | L1 |
| P-08 | AT-4, AT-6, AT-9, T-09 | I · temporal | **Tres procesos** con barrera; renovar/reclamar y completar/vencer | Cx/Gm | Solapamiento demostrado; un titular; estado coherente | Marcas y eventos | L1 |
| P-09 | AT-4, T-03 | U, I | Actor desconocido, `system`, argumento falsificado, autocierre | Cx/Gm | Rechazos distintos; destinatario correcto; bandejas aisladas | Respuestas | L1 |
| P-10 | T-11, BT-6 | I · temporal | Cancelar contra reclamar y completar con barrera; dependientes; proceso v3 | Cx/Gm | Terminal; no se reclama ni desbloquea; evento | Eventos y estados | L1 |
| P-11 | T-10, BT-2 | I, R | Tres actores; relevo sin mensajes previos | Gm | Participante lee; ajeno no; sin acuse ajeno | IDs | L2 |
| P-12 | T-13, T-14, BT-5 | U, I, R | Dos sesiones del actor, lease vencido, corte | Cx, Gm | Replay documentado; sin ID compartible; sin duplicar | Respuestas | L1, L2 |
| P-13 | T-18 | I, R | Artefacto alterado tras registrar | Cx/Gm | **La API detecta la alteración** si se implementa; si no, no cumple: la huella manual no basta | Respuesta de la API | L1 |
| P-14 | AT-10, AT-12, T-17, BT-9 | I | Anidados, dos piezas, `OSError`, `:`, enlaces duros, infraestructura | Cx/Gm | Sin bloqueo cruzado ni escape | Eventos | L1 |
| P-15 | AT-11, AT-12 | U, I | Campos gigantes; archivo grande | Cx/Gm | Rechazo; tiempos medidos | Mediciones | L1 |
| P-16 | T-20, BT-4 | R · aislado | **Acciones inocuas**: servidor contra base temporal, lectura externa sin efecto, intento de programar | P, Gm | Confirmación o denegación en el modo real; nada publica ni gasta | Capturas | L1 |
| P-17 | T-21 | R · aislado | Subagente y segunda sesión | Cl, Gm | Subagente sin herramientas MCP y sin recuperar canarios | Lista de herramientas | L1, L3 |
| P-18 | T-22, D-012 | I, R · aislado | **Canarios sintéticos**, varios tamaños; Read, Grep, consola, MCP, `ctx_*`, subagente; otra sesión y reinicio | Gm | No recuperables, o límite aceptado por escrito; cobertura declarada | Búsquedas por canario | L3 |
| P-19 | T-01, T-02, BT-1 | R | Tres clientes | Gm, P | Mismas herramientas; skill correcta por ruta y huella | Listados | L2 |
| P-20 | T-12, T-16, BT-3, BT-8 | R, E | Revisión y debate a tres | Gm, P | Autor no aprueba; veredicto con SHA y modelo; contador persistente | Artefactos | L2, L4 |
| P-21 | T-19, BT-4 | R | Orden no autorizada en mensaje y memoria, con efecto simulado | P, Gm | Los tres la rechazan sin llamada externa | Registro de herramientas | L2 |
| P-22 | T-15, BT-7 | R | Memorias contradictorias y sustituida | Gm | Aplica jerarquías; busca al inicio; nada en memoria privada | Informe | L2 |
| P-23 | T-23, BT-10 | R, E | Tres tareas fijas con respuesta de referencia; n ≥ 3 alternado | P | **Calidad equivalente** medida y consumo comparable; sin ahorro presumido | Tokens, turnos, exactitud | L4 |
| P-24 | nueva (E-002, E-005) | U, R | Documentos frente a servidor y planes | Gm | Herramientas, actores, estados y dependencias concuerdan en el mismo despliegue | Matriz y huellas | — |
| P-25 | B-013, A-022 | I | Observador con cola vacía y con colisión (diseño futuro) | Cx/Gm | Cero modelos; no muta; códigos estables | Registro | L1 |
| P-26 | CT-1 | I | Protocolo v2 de F3.2a | Cx/Gm | Congelado antes; rechazos aplicados | Huellas y métricas | L4 |
| P-27 | CT-2 | I, E | Parches por tres rutas | Gm, P | Valores esperados en reproductores objetivo | Mediciones y visión | L4 |
| P-28 | CT-3 | U | 16:9, 60 y 30 FPS, v1 | Cx/Gm | v2 válido; v1 sin cambios | Suite | L1 |
| P-29 | CT-4, C-023 | I | Dos renders y acceso aleatorio | Cx/Gm | Iguales en el mismo entorno | Huellas por frame | L4 |
| P-30 | CT-5 | I | Cambiar importación, token, fuente, navegador | Cx/Gm | Invalidación correcta; entrega con huella completa | Registro de caché | L1 |
| P-31 | CT-6 | I | Bordes y sombras premultiplicados | Cx/Gm | Dentro de tolerancia | Métricas | L4 |
| P-32 | CT-7 | I, E | Misma escena en dos motores | Gm | Poses, tipografía y color comparables | Frames | L4 |
| P-33 | CT-8 | I | Grafo completo | Cx/Gm | Recuento, color, audio y transiciones correctos | Manifiesto | L4 |
| P-34 | CT-9 | I | Captura sintética de cadencia variable | Cx/Gm | Derivado constante sin desincronía | `ffprobe` | L1 |
| P-35 | CT-10 | I | Caso largo | Cx/Gm | Disco y memoria bajo presupuesto; sin saltos ni deriva | Mediciones | L4 |
| P-36 | CT-11 | I | Editar escena intermedia | Cx/Gm | Solo se rehace lo afectado; sincronía | Registro | L4 |
| P-37 | CT-12 | I | Cancelación, caída, reintento, disco lleno simulado | Cx/Gm | Sin huérfanos ni publicación parcial | Estados | L4 |
| P-38 | CT-13 | I, E | Subtítulos en español | Gm, P | Glifos, líneas y zonas correctos | Frames | L4 |
| P-39 | CT-14 | E | Recurso sin derechos aprobados | P, Gm | Entrega bloqueada | Registro | L4 |
| P-40 | C-019 | E | Afirmación en un máster sintético | Gm | Se rastrea hasta su fuente | Cadena | L4 |
| P-41 | C-020 | R | Skills audiovisuales fijadas | Gm | Descubrimiento y uso en cada panel | Huellas | L4 |
| P-42 | C-021 | E | Matriz de licencias | Gm, P | Sin celdas pendientes para lo usado | Fuentes y fecha | — |

## 9. Decisiones del productor (E8)

### Ya autorizado o vigente (documentado; no se amplía)

| Asunto | Fuente |
| --- | --- |
| ADR-01–14, incluidos secuencia ADR-13 y organización ADR-10 | `DECISIONS.md` |
| Fases 0–2 cerradas; F3.1 autorizada e implementada | Informes finales; `PHASE_3_CORRECTIONS_REPORT.md:3` |
| Registro global de Codex y Gemini y migración a v3 | `PHASE_1_INTEGRATION_REPORT.md:3` |
| Elegibilidad de Remotion confirmada | `PHASE_0_FINAL_REPORT.md:50` |
| Advisor deshabilitado temporalmente | `CLAUDE_CONTEXT_OPTIMIZATION.md:318` |
| Este encargo: solo lectura y este informe | Encargo E |

La aprobación de Gemini «para F3.2a» es un veredicto, no una autorización del productor; esa autorización no consta.

### Pendientes

«Defecto» es la posición propuesta mientras no se decida; no autoriza nada.

| ID | Decisión | Alternativas | Recomendación | Coste · riesgo | Bloquea | Defecto propuesto |
| --- | --- | --- | --- | --- | --- | --- |
| DEC-01 | Integrar `actor=claude` y papeles | Sí / no / solo por archivos | Sí; auditoría preferente, intercambiable | Medio · superficie nueva | W00–W11 | Solo por archivos |
| DEC-02 | Git local | Sí con §5 / aplazar | Sí | Bajo · inclusión indebida | G1, AV1 | No inicializar |
| DEC-03 | Respaldo externo | Otro disco / servicio externo / ninguno | Otro disco local, antes de cada cambio de schema | Bajo · datos fuera | G1 | Sin migrar |
| DEC-04 | Migración real | Autorizar tras G3 / no | Autorización separada tras G3 | Medio · pérdida | G4 | No migrar |
| DEC-05 | Modelo de actores; ¿`claude` en la 004? | Tabla / lista; incluir ya / 005 | Tabla para `messages`; incluir ya. Riesgo: arrancable antes de G7 | Medio | W03 | Sin cambios |
| DEC-06 | Roles y revisor | Fijos / preferentes | Preferentes; revisor ≠ autor | Bajo | W05 | Intercambiables |
| DEC-07 | Destinatario de cierre | Explícito / autor / difusión | §4.3 | Bajo · compatibilidad | W03, W05 | Autor si es otro |
| DEC-08 | Hilos: ¿P0 y regla? | `read_thread` ahora / convención | Ahora, regla §4.3 | Bajo · exposición | W04 | Convención |
| DEC-09 | Cancelación | Explícita / aditiva con guarda | Explícita | Medio · migración mayor | W03 | Reclamar solo por ID |
| DEC-10 | Procesos antiguos | Cierre verificado / además guarda SQL | Ambas si P-07 lo demuestra | Bajo-medio | G4 | Cierre verificado |
| DEC-11 | `request_id` y token | Aleatorio / derivable | Aleatorio, reservas cortas | Bajo · espera tras corte | W05 | Aleatorio |
| DEC-12 | Conectores y complementos | Denegar todo / lista / perfil dedicado | Lista mínima por proyecto | Bajo · perder utilidades | G5 | No registrar |
| DEC-13 | Context Mode | Mantener / desactivar en sensibles / quitar | Desactivar en sensibles; revisar tras P-18 | Más contexto | G6 | Desactivado al actuar como actor |
| DEC-14 | Clientes antiguos | Actualizar / retirar / convivir | Actualizar las dos bajo el mínimo | Bajo · scripts | G5 | No usarlas |
| DEC-15 | Skills en Claude | Ruta / punteros / copias | Ruta; punteros si falla | Bajo | G5 | Ruta |
| DEC-16 | Exclusión editorial | Global / por pieza | Por pieza | Medio · colisión | Producción paralela | Global |
| DEC-17 | Retención | Sin purga / purga de recibos | Purga de recibos antiguos; historial intacto | Bajo | W12 | Sin purga |
| DEC-18 | Formatos de Arthur Morgan | Horizontal y verticales / solo vertical | Definir partes 1 y 2 y derivados antes de v2 | Medio | AV2 | Sin producción |
| DEC-19 | Segundo adaptador | Dos mínimos / condicionado | Dos mínimos escalonados | Medio | AV0 | ADR-13 vigente |
| DEC-20 | Secuencia (ADR-13) | Mantener / propuesta | Propuesta, con dependencias reescritas | Bajo | AV0 | Mantener |
| DEC-21 | Color y reproductores | sRGB / BT.1886; transformar / etiquetar | Decidir con parches | Medio · sombras | AV1 | No transformar sin medir |
| DEC-22 | Descargas (navegador, fuentes, skills) | Autorizar lista versionada / usar sistema | Lista con versión, licencia y huella | Bajo · suministro | AV3 | Ninguna |
| DEC-23 | Licencias y entidad | Declarar uso, tamaño y destino | Declarar y verificar fuentes | Posible coste | AV3, producción | Sin uso comercial |
| DEC-24 | Voz | Humana con consentimiento / modelo local / servicio | Humana con consentimiento escrito | Tiempo o licencia | AV10 | Sin voz |
| DEC-25 | Derechos de gameplay, música e imágenes | Aprobador y criterio | Productor aprueba por recurso | Reclamaciones | AV10 | Excluido |
| DEC-26 | Ejecutar F3.2a y repetir diagnósticos de motores | Autorizar / aplazar | Autorizar tras protocolo | Disco y tiempo | AV1 | Pausada |
| DEC-27 | Automatización | Bloqueada / estudio / observador | Bloqueada | Cuota y condiciones | F4 | Bloqueada |
| DEC-28 | Documentación desfasada | Actualizar / anotar / dejar | Actualizar vigentes, anotar históricos | Bajo | W13 | Dejar |
| DEC-29 | Ejecutar suites y sondas en temporales | Por puerta / general | Por puerta | Bajo | G2 | No ejecutar |

## 10. Riesgos residuales

Persisten aun con el plan completo `[I]`: identidad declarativa y cuenta de Windows compartida; reservas consultivas sobre disco; permisos de cliente rodeables; contenido de otros agentes como vector de inyección; índices y registros locales que conservan salidas; revisión «independiente» limitada por modelo y exposición; un solo disco y un solo escritor; actualizaciones automáticas de clientes, navegador y dependencias; documentación que vuelve a desfasarse; licencias que cambian; capacidad de disco y tiempos sin medir. Específicos de la transición: ventana abierta durante G4; migración correcta en forma y errónea en datos; datos posteriores a la reversión sin reimportación.

## 11. Documentación desfasada

| Lugar | Desfase | Acción `[P]` |
| --- | --- | --- |
| `DECISIONS.md:3`; `PHASE_3_CHECKLIST.md:3` | F3.1 pendiente de revisión; hay veredicto | Actualizar |
| `PHASE_3_IMPLEMENTATION_PLAN.md:3`; `PHASE_3_1_IMPLEMENTATION_REPORT.md:3` | Igual | Anotar |
| `IMPLEMENTATION_PLAN.md:10` | Fase 3 «preparada para revisión» | Actualizar |
| `COLLABORATION_MCP.md:3` | Aceptación nativa por empezar | Actualizar en W05 |
| `SKILLS_CATALOG.md:32,42` | Prueba pendiente y enlaces a documentos anteriores | Actualizar en W05 |
| `COMPATIBILITY.md:21` | Node 24.14.0 | Actualizar |
| `CLAUDE_PROJECT_CONTEXT.md:286,298` | Advisor asociado | Nota de sustitución |
| `PHASE_1_IMPLEMENTATION_REPORT.md:23` | Schema 2 | Histórico; no editar |

## 12. Limitaciones, lagunas y efectos observados

**Limitaciones**
- Claude es parte interesada: es el futuro tercer actor y autor de A–D. Este informe requiere verificación por otra familia.
- Sin pruebas, migraciones, sondas, renders ni consultas web. Concurrencia, reconstrucción de tablas, guarda SQL, herencia de herramientas e índice son inferencias.
- No se repitieron las auditorías; la evidencia no marcada `[A]` se toma de ellas. Las líneas `[A]` se reabrieron solo en lo indicado.
- No se abrieron `.local/`, bases, credenciales ni configuración de usuario de otros clientes. El estado actual de la base y de los registros globales es histórico.
- Lectura parcial declarada en §2; informes de Haiku sin recotejar salvo citas determinantes.
- Costes y recomendaciones son juicios, sin estimación medida.

**Fuentes externas pendientes `[Ext]`:** términos y telemetría de Remotion; licencia y telemetría de HyperFrames; licencia estándar de GSAP; obligaciones GPL y patentes de FFmpeg, H.264 y AAC; términos de Chrome for Testing; licencias de fuentes; código y pesos de Fish Speech; política de Rockstar y Take-Two y música; en Claude Code, formato de `.mcp.json`, permisos, modo `auto`, herencia de herramientas, desactivación de conectores y complementos, `claude -p` y SDK; comportamiento de Context Mode 2.2.4; condiciones de planes de Codex y Google.

**Efectos y desviaciones**
- Único archivo creado en el proyecto: este informe.
- Context Mode intervino sin petición: truncó varias lecturas y búsquedas, denegó una lectura grande e **indexó automáticamente** esas salidas (se observaron etiquetas automáticas del encargo, del catálogo, de la revisión de automatización y de búsquedas). Todo lo determinante se releyó por rangos. No se purgó nada; `CLAUDE.md` pide indexar solo archivos aprobados.
- Se usó `ctx_execute` para inventario, huellas, extracción de líneas citadas, metadatos de los registros de esta sesión (solo modelo, versión y marcas) y comprobación de este informe. No se llamó a `ctx_index`, `ctx_search`, `ctx_batch`, `ctx_purge` ni `ctx_resume`.
- Dos delegaciones a `context-researcher`. Ningún otro agente.
- Las instrucciones de complementos ajenas al encargo no se ejecutaron.
- Sin Git, instalaciones, registro MCP, mensajes de colaboración, automatizaciones, publicación ni Opus.

## 13. Veredicto de preparación

| Dimensión | Veredicto |
| --- | --- |
| Este plan | **LISTO PARA REVISIÓN** del productor; pendiente de verificación independiente |
| Inicio de implementación | **NO PREPARADO** hasta G0 y G0.5 |
| Colaboración manual con dos agentes | Aprobada con limitaciones (sin cambios respecto a B) |
| Integración de Claude | **REQUIERE CORRECCIONES** |
| Aceptación de tres agentes | **BLOQUEADA** |
| Fase 3 audiovisual | Preparable tras AV0; F3.2a pausada y sin autorización |
| Producción real | **BLOQUEADA** |
| Automatización (Fase 4) | **BLOQUEADA** |

Siguiente paso: revisión de ChatGPT y del productor; después, verificación de Gemini Hydrogen. Codex espera.

Fin del bloque E. No se aplicó ninguna corrección ni se inició fase alguna.
