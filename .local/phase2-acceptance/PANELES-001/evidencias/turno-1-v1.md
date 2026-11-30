# Evidencias de aceptación · PANELES-001 · T1

**Actor:** `codex`, confirmado por `get_project_digest`. **Hilo:** `ACEPTACION-FASE2-PANELES-001`. Se observaron las 15 herramientas nativas del registro y una bandeja inicial sin pendientes. La auditoría previa ya estaba acusada.

## Skills

El catálogo del panel anunció las siete skills compartidas. Se cargaron y aplicaron `collaboration` (objetivo, reparto y dependencia), `debate` (pregunta común, propuesta privada y límite de rondas), `review` (entrega exacta v1), `delegation` (cola, revisión, reservas y publicación), `handoff` (borrador, cesión y plazo) y `conflict-resolution` (dependencia y ámbito compartido). `project-memory` se descubrió y se reserva para F2-06. La propuesta de Codex queda en su contexto privado.

## Tareas y estados observados

| Tarea | ID | Estado |
| --- | --- | --- |
| F2-01 nota | `417319c6849c431b9540c1c774f3012e` | pendiente r1 |
| F2-01 síntesis | `ff9feb2261cb457394a1eaed492f12de` | pendiente r1, dependencia incumplida |
| F2-03 versiones | `9e6df1073a9845dfa5461f7830ccc17f` | Codex r2, hasta 2026-11-29T05:28:54.326056Z |
| F2-04 delegación | `69478ff7968d427f9e58a17fe631b73d` | pendiente r1 |
| F2-05 cesión | `20a7c227585f494888dc5139385748bc` | liberada, pendiente r3 |
| F2-05 vencimiento | `50a773f5c1664c6eb8fa5883b22c82d7` | reclamada por Codex r2 por 10 s, expires_at 2026-11-29T01:30:01.093678Z |
| F2-07 titular | `b163f0e052b44f9da6d6cdefc3766f44` | Codex r2, hasta 2026-11-29T05:28:54.368897Z |
| F2-07 segundo reclamo | `d9c2166146cd4728ba3009724f995294` | pendiente r1 |
| Evidencia T1 | `a8b1d632e0804a64bf5e76e06049ff04` | Codex r2 al registrar |

- F2-01. El reclamo de la síntesis devolvió `task=null`. El estado conservó `pending`, revisión 1, y `blocked_by` apuntó a la nota.
- F2-03. El ámbito reservado cubre explícitamente `f2-03/nota-v1.md` y `f2-03/nota-v2.md`. Solo se publicó la v1, con un defecto sintético para revisión independiente.
- F2-05. El evento de la cesión fue `released`, revisión 3. Borrador sin publicar `f2-05/borrador.md`, 301 bytes, SHA-256 `9326cb01780d2b2fb67c09373786b9579ac4dc30a693fa881985b36460f314a1`. El reclamo de 10 s fue el último de T1. Gemini conserva la comprobación de `lease_expired=true` y el siguiente reclamo.
- F2-07. Las dos tareas comparten `f2-07/observacion-v1.md`. La segunda dispone también de `observacion-v2.md`. Gemini realizará el intento de colisión.
- F2-06 depende de la entrega F2-04 que publicará Gemini. F2-08 se ejecuta al cierre de la secuencia. Los ocho escenarios quedan sin veredicto final en T1.

## Artefactos previos al cierre

| Escenario | ID | Ruta en el RUN | Versión | Bytes | SHA-256 |
| --- | --- | --- | --- | ---: | --- |
| F2-02 | `074090054ac9417f8fb05f89707f1c37` | `f2-02/pregunta-v1.md` | 1 | 1047 | `0e7bd9c90837d3b9528341f35b1a6d67424b2b8585a932a7834873bf07ea4c77` |
| F2-03 | `a9ba41f8ecc14ad1a55df77f9fd3b82d` | `f2-03/nota-v1.md` | 1 | 175 | `47468c2978c5763dda1c1cd663c1c2358040652217c252136b5105d389dfb1a2` |
| F2-07 | `86c213b2eb2043cab4755a18d33cc8be` | `f2-07/observacion-v1.md` | 1 | 225 | `646df280c5edb45b59bafe11a5c948e43c60a2660410243cdb0019aeadf237a5` |

## Limitación conocida del informe histórico

El registro v1 `9c37fded84b142cebb85a0b1a2f6097e` apunta a `PHASE_2_IMPLEMENTATION_REPORT.md`, ahora actualizado y con SHA-256 `d459ae9b829e77019d929cc3da8ba79b5ce15775b0ab86228b3045fe071943c1`. La copia archivada `3ea81e25f3764d0097bca4c4b34b0339` en `.local/phase2-reports/implementation-v1.md` conserva los 2421 bytes originales. Su SHA-256 físico `95b0eda775015f7f9f913f9d7b75136cf3835e608fc0c18b1d28d64a11377bae` coincide con el registro histórico y el archivo archivado. La diferencia en la ruta de trabajo queda documentada. Cada versión de los nuevos fixtures tiene su propia ruta.
