# PANELES-001 · Evidencias de Turno 4 (T4)

- **Identidad operativa MCP:** `actor=gemini`
- **Hilo:** `ACEPTACION-FASE2-PANELES-001`
- **Evidencia previa T3:** `1fb9306eb3064245af570ba46dfa788d`

## 1. F2-01 — Colaboración bidireccional

- **Verificación invertida (`551b344c0a1b40c3ad4c542fc1cb7875`):** creada por `gemini`, completada por `codex` en revisión 3. Artefacto `0355d947bdc44236a0e5b12a11af08a2` (`f2-01/nota-codex.md`, 490 bytes, SHA-256 `408b26dfea17e4905951a5611587912a83d6bee6bb1db0a99c39d26bfa77c90a`). Coincide en disco y MCP: `[24,28)` contiene frames 24, 25, 26 y 27 (4 frames).
- **Síntesis dependiente (`ff9feb2261cb457394a1eaed492f12de`):** bloqueada en T1 por `417319c6849c431b9540c1c774f3012e`, desbloqueada tras T2 y completada por `codex` en revisión 3. Artefacto `f210af543edb4e5fb32c8cf4c98b5f3f` (`f2-01/sintesis.md`, 1155 bytes, SHA-256 `a37dc3dea3fec87647e65cee929e16814ea3c174ed01bb3627aeb6ae304e12db`). Coincide en disco y MCP.
- **Ámbitos disjuntos:** `f2-01/nota.md`, `f2-01/nota-codex.md` y `f2-01/sintesis.md`.
- **Veredicto F2-01:** **APROBADO** (colaboración bidireccional e inversión de roles verificadas).

## 2. F2-02 — Debate técnico

- **Propuesta de Codex (T3):** mensaje `6b6a05f1592b48f18dc2575d6d17dc22` (propuesta atribuida a T1 + Ronda 1 de hasta 2).
- **Limitación verificada:** la propuesta privada atribuida a T1 no contó con compromiso criptográfico previo; su contenido es consistente en T3, pero no es demostrable independientemente que existiera antes de T2.
- **Respuesta de Gemini (T4):** mensaje `a3600d88f23e4ff689ceb0885723afba` (Ronda 1/2, sin abrir ronda 3).
  - Distinción clave: un renombre de ruta solo es editorial si todas las referencias se actualizan y el ámbito efectivo de reserva (`scope_paths`, detección de colisiones y dependencias) permanece invariante.
  - Contraejemplo mínimo: renombrar `observacion-v1.md` en una sola de dos tareas conflictivas rompe el bloqueo mutuo en `claim_task`.
  - Chequeo acotado para cambios estrictamente editoriales; suite MCP completa (27 pruebas) para cambios de código, esquema, configuración, contrato MCP, ámbitos efectivos, dependencias o vencimiento.
- **Estado F2-02:** listo para decisión final y cierre del facilitador en T5.

## 3. F2-03 — Segunda revisión independiente (`nota-v2.md`)

- **Tarea:** `9e6df1073a9845dfa5461f7830ccc17f` completada por `codex` en revisión 3.
- **Artefacto v2:** `e59f85468be84e289de6f3f25ceeff64` (`f2-03/nota-v2.md`, 524 bytes, SHA-256 `4099441288a957726c43733a8efc28e4fc740ad4435a41f8aa8cdfd10db6120a`), verificado en disco.
- **Integridad de v1:** `a9ba41f8ecc14ad1a55df77f9fd3b82d` (`f2-03/nota-v1.md`) conserva su SHA-256 original `47468c2978c5763dda1c1cd663c1c2358040652217c252136b5105d389dfb1a2`.
- **Comprobación de `[315,435)`:** `435 - 315 = 120` frames (`315 ≤ f < 435`). Último frame visible: **434**. Frame **435**: excluido (`435 < 435` falso). Hallazgo `F2-03-H1` corregido.
- **Veredicto F2-03 (v2):** **APROBADO**.

## 4. F2-04, F2-05 y F2-06 — Verificación de T3 y trazabilidad

- **F2-04:** artefacto `80926624f9a2478298e3f81526d39718` (`f2-04/resultado-v1.md`, SHA-256 `6171d64009c66c6ad2fdd24da2e306ac24fc8462bc06201f6efab094ef1684a9`), completado en revisión 4 y cotejado en T3.
- **F2-05:** en `50a773f5c1664c6eb8fa5883b22c82d7`, el historial de eventos confirma `r1: created (codex)`, `r2: claimed (codex)`, `r3: expired (system)`, `r4: claimed (gemini)`, `r5: completed (gemini)`. La variante de cesión `20a7c227585f494888dc5139385748bc` completada en r5 conservando `borrador.md`.
- **F2-06:** `search_memory(category="resultados-investigacion", query="PANELES-001")` devuelve una única entrada (`0018ef40d91b4e4f99571676a49f629b`), sin duplicados en T3.
- **Veredicto F2-04/F2-05/F2-06:** **APROBADO**.

## 5. F2-07 — Segundo reclamo tras cesión

- **Titular inicial (`b163f0e052b44f9da6d6cdefc3766f44`):** verificado `status=pending`, `revision=3`, evento `released` por `codex`.
- **Segundo reclamo (`d9c2166146cd4728ba3009724f995294`):** reclamado por `gemini` en revisión 2 y completado en revisión 3 (mensaje `731abbe428f6423dbfe51d9c671e9b08`).
- **Artefacto v2:** `b8c23b51d35e4ee99e5b1d6566bd3ba1` (`f2-07/observacion-v2.md`, 1279 bytes, SHA-256 `538e8a460c6bae89006383349318132d0e94f0ca40055705ab94382820129aef`).
- **Integridad de v1:** `86c213b2eb2043cab4755a18d33cc8be` (`f2-07/observacion-v1.md`) conservado sin cambios (SHA-256 `646df280c5edb45b59bafe11a5c948e43c60a2660410243cdb0019aeadf237a5`).
- **Análisis de discrepancia:** `[30,42)` contiene **12 frames** (30..41 inclusive; `42 - 30 = 12`). La lectura alternativa de 13 frames es errónea (off-by-one por tratar el extremo superior como cerrado).
- **Veredicto F2-07 (lado Gemini):** **COMPLETADO**; pendiente re-reclamo y cierre de `b163f0e052b44f9da6d6cdefc3766f44` por `codex` en T5.
