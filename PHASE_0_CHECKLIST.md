# Fase 0 · Lista de aprobación

**Estado · Aprobada y cerrada el 28 de noviembre de 2026.** El productor aceptó los resultados de ambos paneles y autorizó el inicio de la Fase 1. Los resultados de Python, SQLite, Remotion, HyperFrames y MCP constan en el [informe final](PHASE_0_FINAL_REPORT.md).

| # | Comprobación | Estado | Evidencia o condición de cierre |
| --- | --- | --- | --- |
| 1 | Python real | **Verificado** | `.venv` creada con uv y CPython 3.13.14. La versión de Python y las dependencias de FastMCP están fijadas. |
| 2 | SQLite de Python | **Verificado** | SQLite 3.53.1 integrado en el intérprete de uv. Se conserva la copia embebida anterior como referencia. |
| 3 | WAL, FTS5 y concurrencia | **Verificado** | Pasó el control WAL-reset, FTS5, snapshot de lectura, carrera de dos escritores y estrés de 4 procesos por 80 trabajos. El informe distingue WAL-reset de las correcciones posteriores a la versión fijada. |
| 4 | Node.js y npm | **Verificado** | Node 24.14.0 y npm 11.11.0 ejecutados. |
| 5 | FFmpeg y ffprobe | **Verificado** | Gyan full 9.0.2 ejecutado. |
| 6 | Encoders, decoders y filtros | **Verificado** | Inventario y pruebas sintéticas de PNG, overlay RGB, FFV1, ProRes, `xfade`, `zscale`, H.264 y AAC. Validar integración real de los motores y medir ProRes/FFV1 en contenido representativo en fases posteriores. |
| 7 | Git | **Verificado** | 2.56.0.windows.4. La carpeta no tiene repositorio inicializado. Las pruebas de confianza o *worktrees* requieren su configuración cuando corresponda. |
| 8 | Espacio en disco | **Verificado** | NTFS, aproximadamente 213,2 GiB libres en `E:` en la captura. |
| 9 | CPU, RAM y GPU | **Verificado** | Ryzen 5 9600X con 12 lógicos, 31,2 GiB de RAM visibles, Radeon integrada y RX 9060 XT. La enumeración no certifica aceleración del render. |
| 10 | Codex en Antigravity IDE | **Verificado en el panel** | Llamada nativa a `phase0_echo` con `actor=codex` y `áñ€🎬`. |
| 11 | Configuraciones MCP efectivas | **Verificadas en ambos paneles** | El productor confirmó el eco nativo de `phase0_echo` con `actor=codex` y `actor=gemini` y el mismo Unicode. |
| 12 | Skills compartidas | **Verificadas en ambos paneles** | Ambos paneles descubrieron `phase0-test` y devolvieron `FASE0-CLIP-7294`. |
| 13 | Remotion sin coste y telemetría | **Verificado** | Elegibilidad confirmada por el productor. MP4 de 3 s y 90 frames a 30 FPS, 1080×1920 BT.709 limitado. Secuencia de 90 PNG RGBA, con alfa 0 y 128 en las muestras. El CLI local se ejecutó sin clave de licencia y el log no reportó un evento enviado. |
| 14 | HyperFrames | **Verificado fuera del sandbox de consola** | CLI `0.9.104`, GSAP 3.15.0 local, PNG con alfa y MP4 de 90 frames con BT.709 limitado, sin desactivar protecciones del navegador. |

## Aprobación

- Los dos paneles confirmaron la skill local y el eco `áñ€🎬` con sus actores independientes mediante el servidor de `.venv`.
- El productor registró la aprobación explícita y abrió la Fase 1 el 28 de noviembre de 2026. [Referencia V2.1](ARCHITECTURE_V2.1.md)
