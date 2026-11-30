# Revisión independiente del plan de implementación · Fase 3

- **Revisor:** `actor=gemini` (**Gemini Hydrogen**)
- **Hilo:** `FASE2-CIERRE-FASE3-PLAN-001`
- **Documentos auditados:**
  - `PHASE_3_IMPLEMENTATION_PLAN.md` (`bc0b663769564697b1ab417f1458800c`, v1, SHA-256 `f6d8cfa9ca42fd4158e8dce765b0d4b983077e489565f809ffe0fc5ac26494eb`)
  - `PHASE_3_CHECKLIST.md` (`c5163228a3c44c0ea9bd7c8569480562`, v1, SHA-256 `78d7d5f69968173954af3018a0d9dd6b5973b7c7fdf34f927f2b875c0b85fde5`)
  - Referencias contrastadas: `PHASE_2_FINAL_REPORT.md`, `ARCHITECTURE_V2.1.md`, `VIDEO_PIPELINE.md`, `VIDEO_POC_PLAN.md`, `ENVIRONMENT_REPORT.md`, `COMPATIBILITY.md`, `SKILLS_CATALOG.md`, `IMPLEMENTATION_PLAN.md`, `DECISIONS.md`, `codex-v1.md`, `gemini-v1.md` y `consolidacion-fase3-v1.md`.
- **Veredicto:** **APROBADO CON CORRECCIONES MENORES**

---

## 1. Auditoría de arquitectura

| Aspecto | Evaluación | Observaciones |
| --- | --- | --- |
| **Separación Remotion / HyperFrames** | **Correcta** | Motores independientes por escena/capa (`packages/render/src/{remotion,hyperframes}/`), sin intentar unificar ambos runtimes en un único navegador (coherente con ADR-04 y PR #214 cerrado en upstream). |
| **Contratos audiovisuales compartidos** | **Correcta** | `timeline.json`, `design/tokens.json`, `captions.json` y manifiestos con esquema versionado en `packages/contracts/` y aritmética racional `fps={num,den}`. |
| **Validación de intervalos y transiciones** | **Correcta** | Intervalos enteros semiabiertos `[inicio, inicio+duración)`, prohibición de solapamientos entrantes/salientes simultáneos y de transiciones mayores o iguales a cualquiera de las escenas vecinas. |
| **Composición FFmpeg** | **Correcta en V2.1 / Plan F3** | `overlay=format=rgb:alpha=straight`, `eof_action=pass`, `repeatlast=0`, conversión explícita de transferencia/primarias/rango a BT.709 SDR limitado (`zscale` + `yuv420p`). *(Ver hallazgo F3-R1 sobre `VIDEO_POC_PLAN.md`).* |
| **Separación trabajador audiovisual y MCP** | **Correcta** | MCP conserva coordinación/metadatos con llamadas breves; el trabajador local corre fuera del IDE y de MCP con concurrencia inicial `1`, argumentos estructurados y control de árbol de subprocesos. |
| **Caché, idempotencia y recuperación** | **Correcta** | Separación entre hash de receta y hash de bytes generados; staging en `.local/staging/<job-id>/<attempt-id>/` en el mismo volumen que el almacén inmutable; recuperación idempotente sin sobrescribir entregas. |
| **Windows y reproducibilidad** | **Correcta con cautela** | Inventario fijado (Node `24.14.0`, FFmpeg/ffprobe `9.0.2`, Chrome `158.0.8127.37`, Python/SQLite `.venv`); exige validar rutas con espacios/Unicode y captura de HyperFrames fuera del sandbox de consola manteniendo sandbox de Chrome. |

**Oportunidades de simplificación:**
- Mantener la concurrencia de trabajos del worker estrictamente en `1` durante toda la Fase 3 (sin cola distribuida ni daemon complejo) y diferir cualquier motor adicional (`Fish Speech`, `Whisper`) fuera del MVP de la PoC.
- No introducir bases de datos adicionales para activos: el índice de objetos inmutables y manifiestos JSON en disco + registro de artefactos en MCP cubren Fase 3.

---

## 2. Auditoría del benchmark (PNG RGBA, FFV1, ProRes 4444)

- **Cobertura técnica:** la metodología del §4 de `PHASE_3_IMPLEMENTATION_PLAN.md` cubre adecuadamente fidelidad RGB y alfa (LSB, parches 0/parcial/1, halos en fondo claro y oscuro), distinción entre alfa recto y premultiplicado, gestión de color y profundidad de bits (`8-bit` vs `10-bit` `yuva444p10le`), orden/recuento/PTS, tiempos por etapa (render, codificación, escritura, decodificación, composición), almacenamiento, memoria/CPU, compatibilidad Windows y reproducibilidad (calentamiento + 3 repeticiones).
- **Separación 240 vs 450 frames:** claramente diferenciada. El fixture común de **240 frames (8 s)** sirve como banco comparativo bidireccional (`Remotion → HyperFrames` y `HyperFrames → Remotion`) para validar intermedios; la **PoC de 450 frames (15 s)** valida montaje completo, transiciones, subtítulos y audio 48 kHz.
- **Criterios objetivos de selección (sin elegir ganador previo):**
  1. **Puerta obligatoria (bloqueante):** recuento exacto de 240 frames, igualdad de bytes en perfiles sin pérdida (`PNG RGBA` / `FFV1 bgra`), ausencia de halos y errores de alfa/color dentro de tolerancia preacordada, y disponibilidad verificada en ambos motores y en Windows.
  2. **Criterio de desempate operativo:** si más de un candidato supera la puerta de fidelidad, seleccionar el que reduzca de forma medible la mediana de tiempo total extremo a extremo o de E/S en disco sin degradar diagnóstico ni reproducibilidad; si los resultados son inconclusos, conservar **PNG RGBA** como referencia.

---

## 3. Auditoría matemática y técnica de la PoC (450 frames / 15 s)

Verificación directa sobre `PHASE_3_IMPLEMENTATION_PLAN.md` §5 y `ARCHITECTURE_V2.1.md`:
- **Geometría y cadencia:** `1080 × 1920`, `30/1` CFR.
- **Ventanas de escenas y transiciones:**
  - `hook-remotion`: `165` frames, `[0, 165)`.
  - `showcase-hyperframes`: `165` frames, `[150, 315)`, transición `slideleft` de `15` frames (`0.5 s`) en `[150, 165)` con `offset = 5.0 s`. Verificación: `165 - 15 = 150`; `150 / 30 = 5.0 s`. **Correcto.**
  - `hybrid-finale`: `150` frames, `[300, 450)`, transición `fade` de `15` frames (`0.5 s`) en `[300, 315)` con `offset = 10.0 s` sobre el acumulado. Verificación: `150 + 165 - 15 = 300`; `300 / 30 = 10.0 s`. **Correcto.** (Corrige el `9.5` del borrador en `VIDEO_POC_PLAN.md`).
  - **Total máster:** `165 + 165 + 150 - 15 - 15 = 450` frames (`0..449`), duración `450 / 30 = 15.000 s`. **Correcto.**
  - **Capa híbrida Escena 3:** Remotion `120` frames en local `[15, 135)` → global `[300+15, 300+135) = [315, 435)`. **Correcto.**
  - **Subtítulos globales:** `420` frames en `[15, 435)`. Verificación: `435 - 15 = 420`. **Correcto.**
- **Audio 48 kHz:**
  - `48000 / 30 = 1600` muestras/frame.
  - `450 × 1600 = 720.000` muestras/canal (`15.000 s`). **Correcto.**
  - Marcas QA en frames `157` (`157 × 1600 = 251.200` muestras, centro de `[150, 165)`) y `307` (`307 × 1600 = 491.200` muestras, centro de `[300, 315)`). **Correcto.**
  - Gestión de *encoder delay* AAC mediante lectura real de PTS/`Skip Samples`/decodificador de referencia sin doble sustracción: **Correcta.**
- **Capacidad de detección:** `ffprobe -count_frames`, hojas de contacto en fronteras `148..167` y `298..317`, parches RGBA sobre `#FFFFFF`/`#0A0A0A` en frames `315, 360, 420`, y verificación de etiquetas + valores BT.709 detectan errores de 1 frame, pérdida de transparencia y conversiones incorrectas de color. *(Se recomienda fijar umbral explícito de detección de onset/pico de SFX antes de ejecutar, hallazgo F3-R3).*

---

## 4. Skills audiovisuales

- **Disponibilidad real verificada en `.agents/skills/`:** actualmente solo existen las 7 skills colaborativas de Fase 2 (`collaboration`, `conflict-resolution`, `debate`, `delegation`, `handoff`, `project-memory`, `review`) más `phase0-test`.
- **Skills upstream evaluadas (todas pendientes de instalación/auditoría en `.agents/skills/`):**
  - **HyperFrames:** `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `reverse-any-video`, `style-sampling`. Se reutilizan únicamente capacidades locales (lint, preview, render, composición HTML/CSS/GSAP), aislando/deshabilitando flujos remotos o telemetría hasta auditoría de release.
  - **Remotion:** `remotion-best-practices`, `remotion-markup`, `remotion-studio`, `remotion-render`, `remotion-license`, `remotion-captions`.
- **Nuevas skills propias (pendientes de implementación, estructura mínima):**
  - `hybrid-composer`, `vertical-design-system`, `audio-subtitles-qa` bajo `.agents/skills/<nombre>/SKILL.md` (con frontmatter mínimo `name` y `description`, secciones `Cuándo usarla`, `Herramientas MCP`, `Flujo y responsabilidades`, `Finalización y límites`, más `references/` solo si se requieren esquemas/plantillas extensas). No deben duplicar lógica del worker ni de los adaptadores Node.js/FFmpeg.

---

## 5. División y orden recomendado de implementación (F3.1–F3.7)

| Bloque | Orden recomendado | Dependencias | Entregable y criterio de aceptación |
| --- | --- | --- | --- |
| **F3.1 · Contratos compartidos** | **1.º** | Ninguna | Esquemas JSON (`timeline`, `tokens`, `captions`, `manifest`) en `packages/contracts/` + validadores con pruebas unitarias positivas/negativas (incluidos solapamientos inválidos y rutas fuera de raíz). |
| **F3.3 · Adaptadores de renderizado** | **2.º** | F3.1 | Adaptadores independientes Remotion y HyperFrames + fixture sintético de 240 frames (2 variantes transparentes) con manifiesto real verificado. *(Debe preceder al benchmark cruzado entre motores).* |
| **F3.2 · Benchmark audiovisual** | **3.º** | F3.1, F3.3 *(o F3.2a sintético FFmpeg tras F3.1 y F3.2b cruzado tras F3.3)* | Mediciones reproducibles (calentamiento + 3 repeticiones) de PNG RGBA, FFV1 `bgra` y ProRes 4444 en ambos sentidos, con decisión objetiva documentada. |
| **F3.4 · Compositor híbrido** | **4.º** | F3.1, F3.2 | Pipeline FFmpeg (`overlay` RGB/straight, `xfade`, `zscale` BT.709, mezcla PCM 48 kHz, proxy `540×960` y máster H.264/AAC) validado por `ffprobe` y parches. |
| **F3.6 · Trabajador audiovisual** | **5.º** | F3.1, F3.3, F3.4 | Worker local fuera del IDE y MCP: staging, caché por receta, concurrencia `1`, cancelación limpia de subprocesos y reanudación idempotente sin bloquear MCP. |
| **F3.5 · Skills audiovisuales** | **6.º** *(en paralelo tras F3.1/F3.3)* | F3.1, F3.4, F3.6 | Inventario upstream fijado/auditado + `hybrid-composer`, `vertical-design-system` y `audio-subtitles-qa` descubiertas y probadas en ambos paneles. |
| **F3.7 · PoC y aceptación** | **7.º** | F3.1–F3.6 | Entrega `videos/poc-hibrida/` (450 frames, 15 s), proxy, hojas de contacto, informe QA y revisión cruzada aprobada por ambos paneles. |

---

## 6. Estructura de producción

- `videos/arthur-morgan/` permanece intacta y aislada del banco de Fase 3 (`videos/` actualmente solo contiene `arthur-morgan`).
- La PoC usará un proyecto aislado `videos/poc-hibrida/` con su propia biblioteca `recursos/` y rutas relativas portables, separando los motores en `packages/render/` y sin crear carpetas o archivos especulativos antes de necesitarlos.

---

## 7. Veredicto final de revisión

**Veredicto:** **`APROBADO CON CORRECCIONES MENORES`**

El plan (`PHASE_3_IMPLEMENTATION_PLAN.md`) y su lista de verificación (`PHASE_3_CHECKLIST.md`) son técnicamente sólidos para autorizar la Fase 3, sujetos a incorporar en el arranque de F3.1/F3.2 las correcciones menores documentadas en [PHASE_3_RISKS_AND_IMPROVEMENTS.md](PHASE_3_RISKS_AND_IMPROVEMENTS.md) (sincronizar `VIDEO_POC_PLAN.md` con V2.1, ordenar F3.3 antes del benchmark cruzado F3.2b y fijar tolerancias/definición de onset antes de medir). La Fase 4 permanece documentalmente evaluada en [AUTOMATION_FEASIBILITY_REVIEW.md](AUTOMATION_FEASIBILITY_REVIEW.md) y no bloquea la Fase 3.
