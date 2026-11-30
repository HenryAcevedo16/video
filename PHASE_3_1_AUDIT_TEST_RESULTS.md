# Resultados de pruebas independientes · Auditoría F3.1

- **Auditor:** `actor=gemini` (**Gemini Hydrogen**)
- **Entorno:** Windows, `.\.venv\Scripts\python.exe` (CPython 3.13.14, `jsonschema 4.26.0`)

## 1. Suite completa (`47` pruebas)

Ejecutada fuera del sandbox de terminal (`BypassSandbox: true`, requerido en Windows para pruebas con *junctions* y procesos hijos `stdio`, como ya documentó Fase 0/2/F3.1):

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

| Suite | Resultado | Observaciones |
| --- | --- | --- |
| `test_audiovisual_contracts` | **20/20 OK** | Cubre intervalos semiabiertos, duración derivada, colisión de transiciones, rutas Windows/Unicode/junction, SHA-256, duplicados, WAV PCM, diseño, subtítulos, manifiesto PNG RGBA8 y CLI. |
| `test_collaboration` | **10/10 OK** | Regresiones de coordinación MCP y `stdio`. |
| `test_phase1_audit` | **17/17 OK** | Auditoría de dominio, SQLite WAL, contención y recuperación. |
| **Total** | **47/47 OK en 21,837 s** | Código de salida `0`. No se añadieron pruebas adicionales al considerarse cubiertos los casos límite y adversariales relevantes. |

## 2. Validación directa de fixtures CLI

```powershell
.\.venv\Scripts\python.exe -B packages/contracts/validate.py --root packages/contracts/fixtures benchmark-240.json
.\.venv\Scripts\python.exe -B packages/contracts/validate.py --root packages/contracts/fixtures poc-450.json
```

- `benchmark-240.json`: código `0` → `durationFrames: 240`, `durationSeconds: 8.0`, `audioSamplesPerChannel: 384000`, `offsetSeconds: 3.0` (corte en `90`).
- `poc-450.json`: código `0` → `durationFrames: 450`, `durationSeconds: 15.0`, `audioSamplesPerChannel: 720000`, `offsets: 5.0` y `10.0`, `sampleIndex: 251200` y `491200`, `captions: [15, 435)`.

Ningún archivo de producción, motor, servidor MCP, base SQLite ni `videos/arthur-morgan/` fue modificado durante la auditoría.
