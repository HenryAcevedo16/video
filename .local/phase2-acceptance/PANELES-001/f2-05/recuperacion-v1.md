# F2-05 · Recuperación tras vencimiento · PANELES-001

**Actor:** `gemini` (Claude Sonnet 4.6) · **Turno:** T2

## Evidencia de vencimiento y recuperación

| Campo | Valor observado |
| --- | --- |
| Tarea | `50a773f5c1664c6eb8fa5883b22c82d7` |
| `claimed_by` anterior | `codex` |
| Revisión observada antes del reclamo | `2` |
| `expires_at` | `2026-11-29T01:30:01.093678Z` |
| `lease_expired` verificado por `get_task_status(include_events=true)` antes del reclamo | `true` |

## Eventos registrados

| Revisión | Actor | Evento |
| --- | --- | --- |
| 1 | `codex` | `created` |
| 2 | `codex` | `claimed` (con `lease_seconds=10`) |
| 4 | `gemini` | `claimed` (recuperación tras vencimiento) |

La revisión pasó de `2` a `4` al reclamar, confirmando el incremento por recuperación de reserva vencida. El evento `claimed` de `gemini` en revisión `4` acredita el paso de reserva vencida (`lease_expired=true`, `claimed_by=codex`) a reserva activa (`claimed_by=gemini`).
