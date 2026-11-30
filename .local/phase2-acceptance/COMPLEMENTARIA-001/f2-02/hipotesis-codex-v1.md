# Hipótesis de integración a comprobar · C3

Estas observaciones se derivan de la propuesta de Codex `2c0e10a487674e119fbe2ed7722d5b91`. Se conservan en un documento distinto del archivo comprometido. Son hipótesis para una futura integración autorizada de Remotion y HyperFrames.

| Hipótesis | Comprobación futura | Resultado que la cuestionaría |
| --- | --- | --- |
| Una secuencia de imágenes y un manifiesto explícito conservan el orden y permiten aislar un fallo por frame. | Cotejar los 240 índices a 30 FPS y 1080×1920 en ambos sentidos entre motores. Marcar cada índice de forma distinta y comparar recuento, extremos, cadencia y diagnóstico. | Omisiones, duplicaciones, desfases o fallos que el manifiesto no permite localizar. |
| El contrato de alfa y color se interpreta de manera coherente en las dos rutas de decodificación. | Comparar las muestras RGBA con la referencia, incluidos alfa 0, parcial y 1, bordes semitransparentes y composición sobre fondos claros y oscuros. Registrar los perfiles y binarios efectivos y fijar antes las tolerancias. | Una discrepancia reproducible de valores, color o composición fuera de tolerancia. |
| Un intermedio único sin pérdida puede reducir el costo de transferencia si conserva los mismos invariantes. | Comparar espacio, número de archivos, tiempo de escritura, transferencia y decodificación, y facilidad de inspección en la estación Windows. Usar el mismo material y las mismas comprobaciones de alfa, color y frames. | La ruta efectiva altera los valores o el orden, no está disponible en ambos motores, o no aporta una mejora operacional medible. |

La elección del formato dependerá de esas mediciones. C3 documenta las hipótesis y la evidencia de compromiso.
