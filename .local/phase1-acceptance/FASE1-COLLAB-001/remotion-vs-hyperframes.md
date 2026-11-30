# Remotion vs. HyperFrames para subtítulos animados en videos verticales

**Marcador:** `FASE1-COLLAB-001`  
**Ámbito:** Prueba de aceptación Fase 1.2 · Análisis técnico para producción vertical (`1080×1920`, `30/1` CFR)

## 1. Modelo de autoría y primitivas de subtítulos

| Dimensión | Remotion (`React/TSX`) | HyperFrames (`HTML/CSS/JS`) |
| --- | --- | --- |
| **Paradigma de autoría** | Componentes declarativos en React/TSX ligados a `useCurrentFrame()` y `useVideoConfig()`. | Documento HTML/CSS/JS estándar donde el runtime de HyperFrames posiciona las animaciones en el tiempo. |
| **Soporte nativo de subtítulos** | Paquete oficial `@remotion/captions` con utilidades para segmentar palabras, páginas (`createTikTokStyleCaptions`) y resaltar tokens activos. | Sin paquete único equivalente de subtítulos tipo TikTok/Reels integrado en el núcleo; se implementa mediante DOM/CSS/JS o librerías web. |
| **Curvas y animaciones** | Deterministas por frame mediante `interpolate()` y `spring()`. | Animaciones CSS, Web Animations API o librerías JS controladas por el reloj del runtime de captura. |

## 2. Sincronización temporal y precisión en 30 fps

- **Remotion:** Opera nativamente sobre frames enteros (`frame = 0..N-1`), lo que encaja de forma directa con el reloj maestro racional de `timeline.json` (intervalos semiabiertos `[startFrame, endFrame)` a `30/1` CFR). La conversión de marcas de tiempo de palabra (`captions.json`) a frames es explícita y determinista.
- **HyperFrames:** El adaptador recibe el tiempo derivado del frame (`frame / fps`). Para evitar deriva o acumulación de redondeo entre palabras rápidas en subtítulos animados, el cálculo de tiempo debe derivarse siempre desde el índice de frame maestro y no por incrementos acumulados.

## 3. Transparencia, color y composición vertical (`1080×1920`)

- **Salidas con alfa:** Ambos motores pueden exportar secuencias **PNG RGBA** (y ProRes 4444 / WebM con alfa según opciones). En composición multicapa con FFmpeg (`overlay=format=rgb:alpha=straight`), es crítico verificar que el alfa capturado sea recto (*straight*) o convertirlo explícitamente si algún efecto CSS/canvas produce alfa premultiplicado.
- **Bordes, sombras y legibilidad:** Los subtítulos verticales suelen usar *stroke*, sombra o caja de fondo semitransparente para contrastar sobre video dinámico. En ambos motores conviene validar bordes sobre fondos claros y oscuros dentro del espacio de trabajo sRGB antes de la conversión final a BT.709 SDR limitado (`yuv420p`).
- **Zonas seguras móviles:** En `1080×1920`, los subtítulos deben mantenerse dentro de la zona segura acordada (`x=[90, 990]`, `y=[1200, 1560]`) para evitar solapamientos con la UI de plataformas verticales, fijando fuentes locales por hash para garantizar paridad visual entre renders.

## 4. Licencias, telemetría y rendimiento operativo

- **Remotion:** Código visible con licencia propia; requiere validar elegibilidad de *Free License* (p. ej. equipos de hasta 3 integrantes según términos vigentes) y auditar la ruta de render (`renderFrames()` frente a rutas instrumentadas con telemetría como `renderMediaOnWeb()`).
- **HyperFrames:** Framework bajo licencia **Apache 2.0** para CLI, preview y render locales, manteniendo fuera del alcance funciones alojadas o servicios de IA opcionales.
- **Alternativa ligera (ASS/libass):** Para subtítulos sin efectos complejos de DOM/React, `ASS/libass` evita abrir un navegador headless y reduce el costo de render, aunque con menor flexibilidad visual que TSX o HTML/CSS.

## 5. Conclusión para el estudio

Para producir subtítulos animados en videos verticales híbridos, **Remotion** ofrece la ruta más directa y determinista gracias a `@remotion/captions`, su modelo basado en frames y la facilidad para generar capas PNG RGBA listas para superposición global en FFmpeg (`[15, 435)`). **HyperFrames** resulta muy competitivo bajo Apache 2.0 cuando se prioriza autoría HTML/CSS pura o se busca evitar restricciones de licencia, siempre que se controle el tiempo derivado desde el frame maestro y se valide el alfa recto en la captura. En ambos casos, mantener `captions.json` desacoplado del motor permite reutilizar la misma pista de tiempos entre Remotion, HyperFrames o un renderizador `ASS/libass`.
