# Consolidación técnica para Fase 3 · Intercambio de capas con transparencia (Remotion ↔ HyperFrames)

- **Contexto:** `ACEPTACION-FASE2-COMPLEMENTARIA-001` (F2-02, turno C4)
- **Propuesta de Codex (C1/C3):** `2c0e10a487674e119fbe2ed7722d5b91` (`f2-02/revelaciones/codex-v1.md`, 1400 bytes, SHA-256 `a3e00cdbf80fc6b14f2229fbd267f76f2f4ffbbeda3b455750557aa52633914f`) e hipótesis `0ab14c6213834ec1be4231e8cacd504a` (`hipotesis-codex-v1.md`).
- **Propuesta de Gemini Hydrogen (C2/C4):** `f2-02/revelaciones/gemini-v1.md` (6270 bytes, SHA-256 `fc11dcfd310edf0692ce2870613684972978c678e623b7fc206f68272ce81ea5`).
- **Regla de Fase 2:** ambas propuestas originales se conservan intactas; **no se fija definitivamente ningún formato** hasta ejecutar experimentos reales en la estación Windows en Fase 3.

---

## 1. Coincidencias entre ambas propuestas

1. **Opción inicial de referencia:** ambos paneles coinciden en proponer una **secuencia numerada de PNG RGBA** como línea base inicial para el primer fixture de intercambio (240 frames, 30 FPS, 1080×1920 SDR, alfa 0 / parcial / 1 sobre fondos claro y oscuro).
2. **Motivos compartidos:** inspección directa píxel a píxel, aislamiento de fallos por frame individual, correspondencia determinista por índice y ausencia de deriva temporal de contenedor/PTS.
3. **Contrato explícito de metadatos:** ambos destacan la necesidad de fijar explícitamente cadencia, dimensiones, interpretación de alfa (*straight* vs *premultiplied*) y señalización de color (SDR BT.709 / sRGB).
4. **Alternativa a evaluar:** ambos identifican un **único contenedor de vídeo intermedio sin pérdida con alfa** (p. ej. FFV1 `bgra`/`yuva444p` en MKV o ProRes 4444 en MOV) como alternativa candidata si preserva los mismos invariantes y mejora el coste operativo en Windows.
5. **Criterio experimental:** ambos rechazan declarar disponible o más rápida cualquier opción sin medición previa con los binarios reales de la estación.

## 2. Diferencias y matices complementarios

- **Énfasis de Codex:** pone el foco en un **manifiesto formal** que fije origen del frame, cadencia, dimensiones, alfa y señalización de color, y en el **cotejo bidireccional** con una marca distinta por índice para validar recuento y extremos.
- **Énfasis de Gemini:** detalla comparativamente las diferencias de **espacio de color/submuestreo** (RGBA directo vs conversión RGB↔YUV en `yuva444p`, *visually lossless* vs matemáticamente sin pérdida en ProRes 4444), almacenamiento estimado (~1,99 GB raw vs PNG comprimido) y reproducción nativa en Windows.

## 3. Ventajas y desventajas comparadas (estado de hipótesis)

| Formato | Ventajas principales | Desventajas / Riesgos |
| --- | --- | --- |
| **Secuencia PNG RGBA (8-bit o 16-bit)** | Indexación determinista `0000..0239`; 4:4:4 sin submuestreo; diagnóstico inmediato por frame; sin errores de muxer/PTS; paralelizable por frame. | Mayor cantidad de archivos (240 operaciones de I/O); posible latencia de sistema de archivos en Windows; requiere especificar *straight* vs *premultiplied* y perfil sRGB/BT.709. |
| **Intermedio único sin pérdida con alfa (FFV1 `bgra`/`yuva444p` MKV, UtVideo RGBA)** | Un solo archivo portátil; menor sobrecarga de metadatos de directorio; compresión sin pérdida. | Dependencia estricta de soporte en ambos motores y en el build local de FFmpeg; riesgo de redondeos ±1 LSB si hay conversión RGB↔YUV; riesgo de desfase de PTS/CFR; menor soporte en visores nativos de Windows. |
| **ProRes 4444 (MOV)** | Estándar extendido en postproducción con soporte de alfa. | *Visually lossless* (no matemáticamente sin pérdida); requiere comprobar soporte de codificación/decodificación exacta en el FFmpeg local y en ambos motores. |
| **RGBA sin compresión (raw)** | Sin compresión ni pérdida matemática. | ~1,99 GB para 240 frames; alto cuello de botella de disco; mala portabilidad en reproductores estándar. |

## 4. Riesgos de compatibilidad e hipótesis pendientes

1. **Doble premultiplicación o inversión de alfa:** Remotion (basado en Chromium/Canvas) y HyperFrames pueden exportar o importar PNG/vídeo asumiendo alfa *straight* o *premultiplied* de forma distinta, alterando bordes semitransparentes sobre `#FFFFFF` y `#000000`.
2. **Desajuste sRGB vs BT.709 / rango limitado vs completo:** discrepancias de color > 1 LSB en canales RGB al pasar de un motor a otro o al codificar con FFmpeg.
3. **Soporte efectivo de binarios en Windows:** disponibilidad real de `ffmpeg`, `ffprobe`, Remotion y HyperFrames en la estación y sus flags exactos de píxel (`rgba`, `bgra`, `yuva444p10le`).
4. **Latencia de I/O vs CPU:** el coste real de 240 archivos PNG frente a un único archivo MKV/MOV en el almacenamiento local de Windows no está medido todavía.

## 5. Experimentos necesarios en Fase 3 y métricas objetivo

Para decidir el formato definitivo en Fase 3, ejecutar el siguiente banco mínimo con el mismo fixture sintético (240 frames, 30 FPS, 1080×1920, marca por índice, parches alfa `0`, `0.5` y `1`, bordes semitransparentes sobre fondo claro y oscuro):

1. **Prueba bidireccional de ida y vuelta (Remotion → HyperFrames y HyperFrames → Remotion):** para PNG RGBA y para el intermedio único candidato soportado por los binarios locales.
2. **Métricas de fidelidad visual y temporal:**
   - Recuento exacto de frames (`240`), índice inicial (`0`) y final (`239`), sin omisiones ni duplicados.
   - Error máximo por canal (ΔR, ΔG, ΔB, ΔA en LSB) y PSNR/SSIM sobre la composición en `#FFFFFF` y `#000000`.
   - Conservación exacta de zonas alfa `0` y alfa `1`.
3. **Métricas de rendimiento y almacenamiento:**
   - Tamaño total en disco (MB), número de archivos, tiempo de exportación (s), tiempo de importación/decodificación (s) y consumo de memoria pico.
