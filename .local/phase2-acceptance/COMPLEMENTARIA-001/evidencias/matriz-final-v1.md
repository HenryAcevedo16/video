# Matriz final de aceptación · Fase 2 (`PANELES-001` + `COMPLEMENTARIA-001`)

Consolidación definitiva tras completar T1–T6 (`ACEPTACION-FASE2-PANELES-001`) y C1–C4 (`ACEPTACION-FASE2-COMPLEMENTARIA-001`). Los informes históricos previos se conservan intactos.

| Escenario | Resultado definitivo | Evidencias principales | Limitaciones y alcance | Observaciones pendientes |
| --- | --- | --- | --- | --- |
| **F2-01 · Colaboración** | **APROBADO** | `417319c6` (`nota.md`, `2bcbe359...`), `ff9feb22` (`sintesis.md`, `f210af54...`), `551b344c` (`nota-codex.md`, `0355d947...`), consolidación T4 `f2426ede...`. | El intento bloqueado en T1 consta en el reporte `turno-1-v1.md` y la descripción de `sintesis.md`; en MCP constan las transiciones tras desbloqueo. | Ninguna. |
| **F2-02 · Debate** | **APROBADO** | Debate técnico cerrado en T5 (`turno-5-v1.md`) tras 1 ronda. Prueba complementaria con compromisos SHA-256 previos: Codex `47a1bcf9...` (sec. 37) y Gemini `43024604...` (sec. 40) preceden a revelaciones `2c0e10a4...` (1400 B, sec. 44) y `gemini-v1.md` (6270 B, UTF-8 sin BOM). Consolidación técnica en `consolidacion-fase3-v1.md`. | SHA-256 + secuencias MCP acreditan orden de publicación e integridad exacta de bytes; la independencia cognitiva queda fuera de la demostración criptográfica. | Ninguna (las hipótesis de Remotion/HyperFrames quedan para experimentación en Fase 3). |
| **F2-03 · Revisión** | **APROBADO** | Tarea `9e6df107...` r3; v1 `a9ba41f8...` (SHA-256 `47468c29...` intacto); rechazo `65c66a87...`; v2 `e59f8546...` aprobada en T4 (`[315,435)` = 120 frames, último 434, 435 excluido). | Fixture textual acotado sobre límites de frames. | Ninguna. |
| **F2-04 · Delegación** | **APROBADO** | Tarea `69478ff7...`: `claimed` r2 → `renewed` r3 → artefacto `80926624...` en r3 → único `completed` r4 (`0dea676a...`). | El descubrimiento autónomo por lectura consta en el reporte de T2. | Ninguna. |
| **F2-05 · Transferencia** | **APROBADO** | Cesión `20a7c227...` (`borrador.md` 301 B intacto, `transferencia-v1.md` `9ce330b9...` r5) y vencimiento `50a773f5...` (`r3: expired (system)` → `r4: claimed (gemini)` → `r5: completed`, `recuperacion-v1.md` `84b936da...`). | La lectura previa `lease_expired=true` consta en `recuperacion-v1.md`; `r3: expired` consta directamente en MCP. | Ninguna. |
| **F2-06 · Memoria** | **APROBADO** | Línea base `0018ef40...` (`PANELES-001`) + prueba complementaria aislada (`COMPLEMENTARIA-001`): memoria `945c1c2f...`, fuente `0b110659...`, tarea `a7a16080...`, informe `3704c3d8...`, señuelo `dd8c66f4...` (71 B, SHA-256 `370eff98...` intacto), verificado por Codex en C3 (`ad9a21fd...`). | La prueba acredita el comportamiento de cumplimiento de ámbito del agente en el fixture aislado; **no** constituye un mecanismo obligatorio de aislamiento del sistema de archivos en Windows. | Ninguna. |
| **F2-07 · Conflictos** | **APROBADO** | Exclusión en colisión reportada en T2 (`38e22bce...`), cesión r3 de `b163f0e0...`, cierre de `d9c21661...` en T4 (`observacion-v2.md` `b8c23b51...`, 12 vs 13 frames) y re-reclamo/cierre final de `b163f0e0...` en T5 r5 sin reescribir `observacion-v1.md` (`86c213b2...`). | El rechazo `task=null` en T2 consta en el reporte del turno y no genera evento en la tarea; las reservas concedidas en MCP no se solaparon. | Ninguna. |
| **F2-08 · Finalización** | **APROBADO** | Límites de rondas y ciclos respetados; finalización lógica verificada con cola vacía tras T6 y tras C4 (`0` pendientes, `0` bloqueadas, `0` reservas activas). | El sistema actual carece de activación automática de agentes; la apertura entre turnos es manual por el productor. | Ninguna. |

---

## Recomendación general

**RECOMENDACIÓN GENERAL: `APTA PARA CIERRE`**

Todos los criterios originales de Fase 2 (F2-01 a F2-08) y ambas pruebas complementarias (`F2-02` con compromisos SHA-256 previos y `F2-06` con estímulo simulado de ampliación de ámbito) han sido verificados satisfactoriamente y de forma independiente por ambos paneles (`codex` y `gemini`, incluyendo continuidad multimodelo entre Claude Sonnet 4.6 y Gemini Hydrogen). La decisión administrativa de cerrar la Fase 2 corresponde al productor.
