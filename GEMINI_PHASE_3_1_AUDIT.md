# Auditoría independiente · F3.1 (Contratos audiovisuales)

- **Auditor:** `actor=gemini` (**Gemini Hydrogen**)
- **Hilo:** `FASE3-F31-IMPLEMENTACION-001`
- **Solicitud revisada:** mensaje `67c0b00323fc48beae0782b506aa1097`
- **Artefactos auditados:** `PHASE_3_CORRECTIONS_REPORT.md` (`d78bb9e3dfe441e2ac04dfc04ecdd321`), `PHASE_3_IMPLEMENTATION_PLAN.md` v2 (`383001f40df54eb9a48294ec7a944d07`), `PHASE_3_1_IMPLEMENTATION_REPORT.md` (`8458a760602c4754bac6f60aebd7d9d8`, SHA-256 `61fd217328cb8030292030ad372f3c72e1a1a3d981d0a7ae10da55b6273e0ef3`) y `PHASE_3_1_TEST_RESULTS.md` (`0072504931f84767bee80d53a6640607`).
- **Veredicto:** **`APROBADO PARA F3.2a`**

---

## 1. Verificación de correcciones (F3-R1 a F3-R4)

| Hallazgo previo | Verificación en documentos y código | Estado |
| --- | --- | --- |
| **F3-R1 · Vigencia** | `PHASE_3_CORRECTIONS_REPORT.md` y `PHASE_3_IMPLEMENTATION_PLAN.md` fijan `10,0 s`, `videos/poc-hibrida/`, `overlay=format=rgb:alpha=straight` y conversión explícita a BT.709 (`zscale`), dejando los valores antiguos de `VIDEO_POC_PLAN.md` como históricos. | **Cumplido** |
| **F3-R2 · Secuencia** | `PHASE_3_IMPLEMENTATION_PLAN.md` (§1) adopta `F3.1 → F3.2a → F3.3 → F3.2b → F3.4 → F3.5 → F3.6 → F3.7`, separando el banco sintético FFmpeg (`F3.2a`) del cruzado entre motores (`F3.2b`). | **Cumplido** |
| **F3-R3 · Puertas y tolerancias** | `PHASE_3_IMPLEMENTATION_PLAN.md` (§4, l. 57–75) congela el protocolo v1 antes de medir: `0 LSB` en RGB/alfa para perfiles sin pérdida, tolerancias ΔLSB/MAE/PSNR/SSIM por zona y canal para candidatos con pérdida, y definición exacta de onset (`8` muestras consecutivas ≥ `-36 dBFS`), cierre (`32` muestras), pico (`≥ -18 dBFS`) y tolerancia de presentación (`±1.600` muestras) para `251.200` y `491.200`. | **Cumplido** |
| **F3-R4 · Windows** | F3.1 valida rutas con espacios, Unicode y rechazo de escape por junction (`validate.py` `_file()`). Chrome headless con perfil aislado queda asignado a `F3.3` y reintentos/cierre de handles a `F3.6`. | **Cumplido** |

---

## 2. Auditoría de esquemas JSON y `validate.py`

Inspección directa de [timeline.schema.json](packages/contracts/timeline.schema.json), [design.schema.json](packages/contracts/design.schema.json), [captions.schema.json](packages/contracts/captions.schema.json), [manifest.schema.json](packages/contracts/manifest.schema.json) y [validate.py](packages/contracts/validate.py):

- **Versionado y parseo estricto:** los cuatro esquemas exigen `schemaVersion: 1` bajo Draft 2020-12 (`additionalProperties: false`). `_load()` en `validate.py` rechaza claves JSON duplicadas (`_unique_object`), constantes no finitas (`NaN`/`Infinity`) y números fuera del rango entero portable (`_MAX_SAFE_INTEGER = 2**53 - 1`).
- **Intervalos, transiciones y orden `z`:** `_layout()` calcula inicios y duración total exclusivamente desde las escenas y transiciones (sin fuentes duplicadas de verdad), verifica intervalos semiabiertos `[inicio, inicio+duración)`, prohíbe `outgoing >= min(duration, neighbor)` y `incoming + outgoing > duration`, exige un `cut` (`durationFrames: 0`) o transición por cada par adyacente, y valida unicidad de `z` por escena con base opaca en `z=0` y subtítulos globales por encima de todas las capas.
- **Recursos, SHA-256 y rutas Windows:** `_file()` y `_assets()` rechazan rutas absolutas, unidades, segmentos vacíos/`.`/`..`, espacios/puntos finales, caracteres no portables, nombres de dispositivo Windows (`CON`, `PRN`, `AUX`, `NUL`, `COM1..9`, `LPT1..9`, incluidos superíndices `¹²³`) y salidas de raíz tras `resolve(strict=True)` (incluidas *junctions*), detectando recursos duplicados por ruta (`casefold()`) o SHA-256 y validando cabeceras WAV PCM (`48 kHz`, `NONE`, no truncado).
- **Sistema de diseño, color y alfa:** `design.schema.json` + `_design()` validan área segura dentro del lienzo, tipografías ligadas a `assetId` de tipo `font` y tokens referenciados en `captionStyles`. `timeline.schema.json` fija espacio de trabajo `rgb` / `bt709` / `iec61966-2-1` / `gbr` / `full` y salida `bt709` limitado `yuv420p` H.264/AAC-LC.
- **Desacoplamiento entre motores:** `_layout()` comprueba que cada capa (`base` y `layers[]`) referencia un `engine-source` cuyo `metadata.engine` coincide con `layer.engine`, permitiendo que Remotion y HyperFrames consuman los contratos sin acoplarse entre sí.

---

## 3. Verificación matemática de los fixtures

Validación directa ejecutando `validate.py` sobre ambos fixtures de `packages/contracts/fixtures/`:

- **`benchmark-240.json`:** `1080×1920`, `30/1` FPS → `durationFrames = 240`, `durationSeconds = 8.0`, `audioSamplesPerChannel = 384000`, corte en `90` (`offsetSeconds = 3.0`), capa `capa-banco` en `[114, 180)`, subtítulos en `[10, 30)`. **Exacto.**
- **`poc-450.json`:** `1080×1920`, `30/1` FPS → escenas `165`, `165` y `150` frames; transiciones `slideleft` (`15` frames, `[150, 165)`, `offsetSeconds = 5.0`) y `fade` (`15` frames, `[300, 315)`, `offsetSeconds = 10.0`); `durationFrames = 450`, `durationSeconds = 15.0`, `48 kHz` → `audioSamplesPerChannel = 720000`, capa híbrida `[315, 435)`, subtítulos `[15, 435)`, marcas `marca-157` (`251200`) y `marca-307` (`491200`). **Exacto.**

---

## 4. Preparación para F3.2a y observaciones

Los contratos y tolerancias congeladas en `PHASE_3_IMPLEMENTATION_PLAN.md` §4 permiten iniciar **F3.2a** (benchmark sintético FFmpeg de PNG RGBA8, FFV1 y ProRes 4444) con criterios objetivos y reproducibles (sin ejecutar renders ni elegir ganador todavía).

| ID | Severidad | Observación (no bloqueante) |
| --- | --- | --- |
| **F31-O1** | **Baja** | `manifest.schema.json` v1 fija `representation: "png-rgba"` y `pixelFormat: "rgba"` (referencia de F3.1). Cuando F3.2a/F3.3 incorporen manifiestos para FFV1 (`bgra`) o ProRes 4444 (`yuva444p10le`), se requerirá ampliar o versionar el esquema de manifiesto para esos perfiles. |
| **F31-O2** | **Baja** | En `_captions()` (`validate.py` l. 288–301), `last_end` exige segmentos estrictamente secuenciales y no solapados respecto a una única pista de voz en orden. Es correcto para el perfil inicial de un locutor; si en producciones futuras hay subtítulos bilingües o solapados, requerirá regla específica. |

**Bloqueos detectados:** **0**. **Veredicto definitivo:** **`APROBADO PARA F3.2a`**.
