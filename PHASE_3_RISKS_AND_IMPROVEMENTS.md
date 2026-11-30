# Riesgos y mejoras · Plan de Fase 3

- **Revisor:** `actor=gemini` (**Gemini Hydrogen**)
- **Referencia:** [GEMINI_PHASE_3_REVIEW.md](GEMINI_PHASE_3_REVIEW.md)

## Clasificación de hallazgos

| ID | Severidad | Tipo | Descripción y evidencia | Acción recomendada (no bloqueante para autorizar Fase 3) |
| --- | --- | --- | --- | --- |
| **F3-R1** | **Media** | Corrección menor (coherencia documental) | `VIDEO_POC_PLAN.md` conserva 4 valores del borrador superados por `ARCHITECTURE_V2.1.md` y `PHASE_3_IMPLEMENTATION_PLAN.md`: `offset=9.5` (l. 42) en lugar de `10.0`; ruta `projects/poc-15s/` (l. 75–76) en lugar de `videos/poc-hibrida/`; `overlay=...:format=auto` (l. 61, 66) en lugar de `format=rgb`; y `scale=...` sin `zscale` explícito de transferencia (l. 67). | Añadir una nota de vigencia en `VIDEO_POC_PLAN.md` o actualizar esos 4 parámetros al iniciar F3.1 para evitar implementaciones con el offset o filtro obsoleto. |
| **F3-R2** | **Media** | Corrección menor (secuencia de bloques) | La secuencia `F3.1 → F3.2 → F3.3` coloca el benchmark cruzado antes de los adaptadores de renderizado, pero `Remotion → HyperFrames` y `HyperFrames → Remotion` requieren tener operativos los adaptadores (o wrappers mínimos) de ambos motores. | Dividir `F3.2` en `F3.2a` (benchmark sintético FFmpeg tras `F3.1`) y `F3.2b` (benchmark cruzado de motores tras `F3.3`), o ejecutar `F3.3` inmediatamente después de `F3.1`. |
| **F3-R3** | **Media** | Corrección menor (criterio de medición) | El benchmark y la PoC exigen fijar tolerancias por canal para candidatos con pérdida (ProRes 4444) y medir el onset/pico de los SFX en frames `157` y `307`, pero aún no está fijada la definición numérica exacta (p. ej. ΔLSB máximo aceptable por parche y umbral dBFS o muestra pico del whoosh). | Congelar esas tolerancias numéricas dentro de `F3.1` / `F3.2a` antes de ejecutar la primera medición. |
| **F3-R4** | **Media** | Riesgo técnico (Windows / HyperFrames) | En Fase 0 (`ENVIRONMENT_REPORT.md` l. 75), la captura de HyperFrames falló dentro del sandbox de consola y requirió ejecución fuera del sandbox con perfil aislado de Chrome. Además, `timeline.json` debe probar rutas con espacios/Unicode en Windows. | Validar explícitamente en `3A/3B` el lanzamiento de Chrome headless desde el trabajador local con rutas absolutas escapadas y sin dependencias del perfil de usuario. |
| **F3-R5** | **Baja** | Mejora opcional (nomenclatura) | `ARCHITECTURE_V2.1.md` (l. 62) aún menciona `colaboracion` y `revision` en lugar de los nombres reales instalados `collaboration` y `review`. | Alinear la referencia cuando se actualice el documento, sin impacto operativo. |
| **F3-R6** | **Baja** | Mejora opcional (licencias/telemetría) | `PHASE_3_IMPLEMENTATION_PLAN.md` exige revisar la elegibilidad de `free-license` de Remotion y la telemetría de `hyperframes-registry` / `remotion-to-hyperframes` antes de habilitarlos. | Registrar la verificación de licencia y flags (`HYPERFRAMES_NO_TELEMETRY`, `renderFrames()`) en el entregable `3A` antes de instalar paquetes en `node_modules`. |
| **F3-R7** | **Baja** | Mejora opcional (staging en Windows) | En NTFS, la limpieza de `.local/staging/` o la promoción atómica puede fallar transitoriamente si un subproceso FFmpeg/Chrome aún mantiene un handle abierto. | Verificar en `F3.6` el cierre completo del árbol de procesos antes de mover/promover resultados desde staging y tolerar reintentos acotados en `EPERM`/`EBUSY`. |

**Bloqueos reales detectados:** **0** (ninguno impide aprobar el plan para iniciar Fase 3 con las correcciones menores indicadas).
