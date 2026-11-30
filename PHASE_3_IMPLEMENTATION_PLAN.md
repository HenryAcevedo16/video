# Plan de implementación · Fase 3

**Estado al 29-nov-2026:** F3.1 verificada por Gemini; ADR-15 vigente ([Secuencia vigente](#secuencia-vigente-adr-15)). Lo que sigue es la revisión anterior, conservada como histórico. **Revisión del 28 de noviembre de 2026.** La Fase 2 está cerrada. Gemini Hydrogen aprobó el plan con correcciones menores y el productor autorizó su incorporación y F3.1. F3.1 queda implementado y en revisión. Los bloques siguientes, los renders y la selección de intermedio requieren autorización posterior. Este documento concentra en Fase 3 los contratos y adaptadores que figuraban como Fase 2 audiovisual en el plan histórico y la PoC vertical de 15 s que fija V2.1. [Arquitectura V2.1](ARCHITECTURE_V2.1.md) · [Plan general](IMPLEMENTATION_PLAN.md) · [Lista de verificación](PHASE_3_CHECKLIST.md)

## 1. Punto de partida y desglose

La Fase 0 aprobó renders locales aislados con Remotion 4.0.547, HyperFrames 0.9.104, Chrome 158.0.8127.37 y FFmpeg/ffprobe 9.0.2. Las pruebas sintéticas previas verificaron alfa en ambos motores, ida y vuelta PNG/FFV1 BGRA, una diferencia de un nivel de alfa en ProRes y un caso de priming AAC. El grafo sintético de transiciones de V2.1 alcanzó 450 frames. Falta medir interoperabilidad, color efectivo y carga en el fixture híbrido. El timeout de captura de HyperFrames en el inventario inicial es histórico. Después se aprobó la captura fuera del sandbox de consola manteniendo el sandbox de Chrome. Registrar binarios, versiones y flags efectivos antes de cada banco. [Cierre de Fase 0](PHASE_0_FINAL_REPORT.md) · [Inventario](ENVIRONMENT_REPORT.md) · [Compatibilidad](COMPATIBILITY.md)

**Superadas por ADR-15 (histórico, conservadas):** la secuencia y la tabla de dependencias siguientes. Rige la [Secuencia vigente](#secuencia-vigente-adr-15).

| Bloque | Dependencia directa | Criterio de aceptación |
| --- | --- | --- |
| F3.1 · Contratos audiovisuales | Autorización del productor | Esquemas v1 para timeline, tokens, subtítulos y manifiesto, validación estructural y semántica, fixtures de 240 y 450 frames y regresiones MCP. |
| F3.2a · Benchmark sintético FFmpeg | F3.1 | Fuente sintética y referencia RGBA fija. Comparar codificación y decodificación local de PNG RGBA, FFV1 y ProRes 4444 según las puertas del §4. Separar resultados sintéticos de interoperabilidad. **Nota:** ver Secuencia vigente (ADR-15). |
| F3.3 · Adaptadores independientes | F3.1 y F3.2a | Dos adaptadores, dos variantes transparentes, manifiestos, preview y compatibilidad Chrome/Windows verificada en lanzamiento aislado, manteniendo el sandbox del navegador. **Nota:** ver Secuencia vigente (ADR-15). |
| F3.2b · Benchmark cruzado | F3.3 y F3.2a | Medir la ruta efectiva en ambos sentidos con las mismas entradas y tolerancias. Registrar ruta nativa o adaptada, fallos y costo extremo a extremo. |
| F3.4 · Compositor híbrido | F3.2b y F3.3 | FFmpeg compone RGB y alfa recto, encadena los offsets correctos, transforma color explícitamente, mezcla PCM, produce proxy y máster validados. |
| F3.5 · Skills audiovisuales | F3.4 y F3.3 | Skills nativas inventariadas y revisadas. Las tres skills propias se prueban desde ambos paneles con contratos y muestras ya verificadas, con ejecución manual. Su interfaz se cotejará después con el trabajador. **Corregido por ADR-15:** F3.5 va tras F3.6; queda superada la frase anterior, que supone que el trabajador llega después. |
| F3.6 · Trabajador audiovisual | F3.5 y F3.4 | Integración con el trabajador local, concurrencia 1, un staging por intento, reanudación y promoción idempotentes, MCP disponible durante trabajos. |
| F3.7 · PoC y aceptación | F3.6 y todos los bloques anteriores | PoC aislada de 450 frames, MP4, proxy, audio, subtítulos, manifiesto, evidencias y revisión cruzada. El productor decide el perfil con resultados medidos. |

Antes de aprovisionar futuros paquetes, registrar el release, la elegibilidad y la ruta de licencia efectiva de Remotion. Inventariar las funciones y flags de telemetría, incluido `HYPERFRAMES_NO_TELEMETRY` cuando corresponda y el comportamiento de la ruta de render de Remotion. Mantener fuera flujos remotos y paquetes sin revisión. En F3.1 se verifican esquemas y rutas. En F3.3 se ensaya el lanzador aislado de cada adaptador. En F3.6 se repite el lanzamiento integrado: conservar el conjunto mínimo de `USERPROFILE`, `APPDATA`, `LOCALAPPDATA`, `TEMP` y `TMP` necesarios; registrar su presencia sin publicar valores privados. Probar rutas de ejecutable, proyecto y salida con espacios y Unicode mediante argumentos estructurados. Usar un perfil temporal nuevo por intento, sin tocar el perfil de usuario, y documentar el entorno autorizado de Windows en que funciona Chrome headless. Mantener activo el sandbox del navegador aunque la consola requiera autorización para ejecutar fuera de su propio sandbox. En F3.6, cerrar el árbol de procesos y sus handles antes de promover archivos. Ante `EPERM` o `EBUSY` transitorios, prever hasta tres reintentos tras 100, 250 y 500 ms. Al agotarlos, conservar el intento y comunicar el fallo.

Propuesta de estructura futura: `packages/contracts/` para esquemas y validación, `packages/render/src/{remotion,hyperframes,ffmpeg}/` para adaptadores y composición, `scripts/qa/` para comprobaciones reproducibles, `videos/poc-hibrida/` para `PROJECT.md`, `recursos/` y la pieza aislada bajo `videos-largos/`. Ubicar fixtures reutilizables del banco en esa área aislada. En `.local/staging/<job-id>/<attempt-id>/` quedan intentos, y en un área local de objetos inmutables quedan resultados aprobados. `videos/arthur-morgan/` se conserva como producción independiente. Referenciar activos por ID y rutas relativas a su biblioteca. Mantener originales en solo lectura durante el montaje.

En turnos manuales, Codex puede asumir contrato y adaptador Remotion. Gemini puede asumir HyperFrames y diseño. Separar los ámbitos y acordar un propietario de `timeline.json` y otro de `design/tokens.json` por iteración. Asignar FFmpeg y QA con ámbitos explícitos y revisión cruzada, y acordar propietario de `PROJECT.md` cuando cambie. Las asignaciones se confirman al autorizar la implementación. [Convenciones](AGENTS.md)

## Secuencia vigente (ADR-15)

Vigente desde el 29-nov-2026 y sustituye a ADR-13. Esta sección no autoriza ejecutar: cada puerta exige autorización expresa del productor. [ADR-15](DECISIONS.md) · [V2 §7](CLAUDE_AUDIT_BLOCK_E_V2.md)

F3.1 → F3.2a → F3.1b → F3.3a → F3.4a → F3.3b/F3.2b → F3.4 → F3.6 → F3.5 → F3.7

V2 §7 agrupa F3.3b y F3.2b en AV5. ADR-15 conserva el orden interno F3.3b → F3.2b: los dos adaptadores se verifican antes del benchmark cruzado.

| Bloque | Paquete V2 | Depende de |
| --- | --- | --- |
| F3.2a | AV1 | AV0 (ADR-15), W01, RT1 |
| F3.1b | AV2 | F3.2a |
| F3.3a | AV3 | F3.1b, W12a |
| F3.4a | AV4 | F3.3a, W12b |
| F3.3b | AV5 | F3.4a |
| F3.2b | AV5 | F3.3b y F3.4a |
| F3.4 | AV6 | F3.4a, W12c y F3.3b/F3.2b |
| F3.6 | AV7 | F3.4, W12d |
| F3.5 | AV8 | F3.6 |
| F3.7 | AV9 | F3.5 |

F3.2a exige autorización propia del productor, con DEC-29 y DEC-26: solo con protocolo v2 congelado y audio fuera de F3.2a. El protocolo v1 del §4 se conserva sin cambios. F3.3a exige DEC-22 y DEC-23 (reservadas; defectos: «ninguna descarga» y «sin uso comercial») y comprobación oficial de licencias.

### Bloques nuevos

Las pruebas `P-nn` son las de [V2 §8](CLAUDE_AUDIT_BLOCK_E_V2.md). AV5 define criterio, reversión y límites en conjunto para F3.3b y F3.2b.

| Bloque · paquete y hallazgos | Prerrequisitos | Alcance previsto | Responsables | Criterio medible | Reversión · riesgo · no hacer |
| --- | --- | --- | --- | --- | --- |
| F3.1b · AV2 · C-001–C-003, C-009, C-014, C-015 | AV1 | `packages/contracts/` v2 | Codex o Gemini; Claude | P-28 y 20 pruebas v1 intactas | v1 sigue · sobrediseño · no modificar v1 |
| F3.3a · AV3 · C-006, C-007, C-010, C-023, A-019, C-021 (descargas) | AV2, W12a; DEC-22, DEC-23; comprobación oficial | `packages/render/` | Codex o Gemini | P-29, P-30, P-31 | Git · actualización automática · no descargar sin permiso ni cambiar el servidor MCP |
| F3.4a · AV4 · C-003, C-012, C-018 mínimo | AV3, W12b | Compositor mínimo | Codex o Gemini | Reel sintético: P-33 reducido, P-34 | Git · alcance · no usar material real |
| F3.3b · AV5 · C-011 | AV4; DEC-19 con dos | Segundo adaptador mínimo | Gemini o Codex | P-31, P-32 | Desactivar · paridad · no medir sin protocolo |

### Entregas W12

W12a–W12d dependen de W07 (migración real; DEC-04, defecto: no migrar). Excepción de V2 §7: con autorización GM propia pueden salir antes de G4 como entrega aislada sobre la línea base v3. **Esa entrega aislada nunca se mezcla con la rama de la 004 ni se hace durante W07.** La elección entre ambas vías queda pendiente del productor antes de F3.3a.

## 2. Contratos compartidos

- `timeline.json` v1 declara proyecto, revisión, lienzo, `fps={num,den}`, perfil, escenas, transiciones, recursos, audio, subtítulos y salida. Cada escena declara duración entera y motor, una base derivada opaca de extensión completa y capas con intervalos locales, `engine`, `sourceAssetId`, `entry`, `z`, alfa y dependencias. El máster, los inicios y la duración de la base se derivan. Subtítulos y audio se posicionan en el máster. El perfil fija 1080×1920 y 30/1 CFR. [Contrato de F3.1](PHASE_3_1_IMPLEMENTATION_REPORT.md)
- `transitions[]` con IDs de escenas vecinas, tipo y duración. Rechazar pares duplicados, solapamientos que igualen o superen cualquiera de las escenas, superposición simultánea de las dos transiciones de una escena y datos redundantes que contradigan el cálculo. Un corte usa solapamiento cero. Los frames y las muestras se derivan desde origen con aritmética racional.
- `design/tokens.json` versiona paleta, tipografía, pesos, espaciado, zonas seguras, curvas y duraciones. Fijar fuentes locales por hash. Adaptar tokens a tipos React y variables CSS. Cotejar poses en frames de referencia. Una curva o resorte específico del motor exige validación antes de asumir equivalencia visual.
- Registro de recursos con `assetId`, ruta portable, hash, procedencia, derechos y derivados. Resolver dependencias transitivas a una instantánea inmutable que fije herramientas, navegador, fuentes, semillas, parámetros y recursos locales. Rechazar rutas fuera de raíz, referencias inexistentes y duplicadas, metadatos incompatibles e intervalos fuera de límites.
- Cada adaptador recibe entradas validadas y devuelve un manifiesto con resolución, cadencia, timebase, cantidad, orden e integridad de frames, alpha y espacio/transferencia/matriz/rango efectivos, fuente de la medición y versiones. Verificar decodificación completa, PTS e índices, medios obligatorios y huellas antes de componer o publicar. Mantener perfiles separados para proxy y máster. [Pipeline existente](VIDEO_PIPELINE.md)

## 3. Motores, composición y trabajos

- **Remotion.** Las escenas React/TSX se renderizan por el adaptador oficial con reloj local de frames. Usar la ruta nativa de previsualización y aprovechar `@remotion/captions` para la capa global.
- **HyperFrames.** Las escenas HTML/CSS/GSAP usan su CLI y captura local. El tiempo de cada frame se calcula como `frame × den / num` desde el origen. Verificar precisión de serialización y descartar acumulación de redondeo. Cada motor entrega sus capas por separado. El adaptador de intercambio puede materializar PNG a partir de un contenedor para una ruta receptora que requiera imágenes. Registrar compatibilidad nativa y compatibilidad por conversión con sus costos.
- **FFmpeg.** Identificar sRGB y rango de la captura mediante parches, convertir alfa premultiplicado si corresponde y componer en espacio RGB común con alfa recto. Aplicar `overlay=format=rgb:alpha=straight`, ventanas PTS, `eof_action=pass` y `repeatlast=0`. Componer capas locales, concatenar o encadenar transiciones, y superponer subtítulos globales. Después aplicar la conversión explícita de transferencia, primarias, matriz y rango a BT.709 SDR limitado (evaluar `zscale`) y convertir una vez a `yuv420p`. Comprobar muestras de color y etiquetas.
- **Audio y subtítulos.** `captions.json` mantiene tiempos globales por palabra con referencia a pista fuente. Usar capa transparente de subtítulos animados y comparar ASS/libass para estilos equivalentes. Los motores de imagen entregan capas sin audio implícito. Preparar PCM estéreo a 48 kHz, alinear voz, música y efectos por índice, aplicar ducking a la música y multiplexar H.264/AAC-LC una sola vez. Conservar PCM previo, medir priming/PTS y verificar sincronía del decodificado. [Arquitectura de color y audio](ARCHITECTURE_V2.1.md) · [Pipeline](VIDEO_PIPELINE.md)

**Flujo operativo.** Los agentes reservan tareas editoriales y entregan solicitudes tipadas de `preview`, `render`, `compose`, `export` y `qa`. El operador inicia un trabajador determinista separado del IDE y de MCP. Valida una instantánea, ejecuta procesos con argumentos estructurados y comienza con una sola ejecución concurrente. Devuelve IDs, manifiestos y logs compactos. El servidor MCP conserva tareas, mensajes, memoria, reservas y metadatos. Los medios viven en disco. Las llamadas MCP se mantienen breves aunque haya renders en curso. El cierre y registro se realizan por las herramientas existentes desde un actor con reserva vigente y alcance válido.

**Recuperación y caché.** Usar staging por intento, verificar hashes y manifiestos y promover objetos inmutables en el mismo volumen. Separar hash de receta del hash de bytes. Incluir en la receta dependencias y versiones relevantes. Mover una capa global que conserve su reloj local invalida montaje, mientras que un cambio de token o activo invalida las dependencias afectadas. Conservar el material aprobado y recuperar huérfanos sin sobrescribir entregas. Verificar cancelación del árbol de procesos, caída del trabajador a mitad de salida y cierre del IDE, con reanudación idempotente y MCP disponible. [Servidor colaborativo](COLLABORATION_MCP.md) · [Contrato MCP](MCP_TOOLS_REFERENCE.md)

## 4. Banco comparativo de intermedios

La base es el fixture común de 240 frames, 8 s, SDR, 1080×1920, 30/1 CFR, marca única por índice, parches alfa 0, parcial y 1 y bordes sobre fondos claros y oscuros. PNG RGBA es la referencia diagnóstica inicial. Las propuestas no son mediciones. [Propuesta Codex](.local/phase2-acceptance/COMPLEMENTARIA-001/f2-02/revelaciones/codex-v1.md) · [Propuesta Gemini](.local/phase2-acceptance/COMPLEMENTARIA-001/f2-02/revelaciones/gemini-v1.md) · [Consolidación C4](.local/phase2-acceptance/COMPLEMENTARIA-001/f2-02/consolidacion-fase3-v1.md) · [Hipótesis C3](.local/phase2-acceptance/COMPLEMENTARIA-001/f2-02/hipotesis-codex-v1.md)

| Candidato | Configuración y riesgo a medir |
| --- | --- |
| PNG RGBA | Secuencias indexadas y hashes por frame. Comparar precisión RGBA y costo de E/S y metadatos por archivo. |
| FFV1 en MKV | Priorizar `bgra` para ida y vuelta exacta en RGB. Medir cualquier variante YUV 4:4:4 como perfil distinto, con sus conversiones y posibles redondeos. |
| ProRes 4444 en MOV | Probar `prores_ks` y `yuva444p10le` o el formato efectivo acreditado. Medir tolerancias RGB y alfa. El color codificado admite pérdida y se evalúa como candidato perceptual. |
| RGBA sin compresión | Control opcional de E/S y CPU. La carga teórica de 8 bits para 240 frames es 1.990.656.000 bytes antes de cabeceras. Usarlo si permite distinguir costo de códec de costo de disco. |
| UtVideo o VP9 con alfa | Incorporar solo con una pregunta específica y soporte real del build y de su ruta receptora. VP9 queda fuera del perfil inicial hasta demostrar alfa efectivo, decodificación y color en Windows. |

### Tolerancias de imagen y sonido fijadas en F3.1

Protocolo de medición v1. Congelar coordenadas de parches, máscaras, patrones de audio, comandos y criterios antes de la primera corrida. Evaluar valores RGBA rectos en RGB sRGB de rango completo y convertir cada canal a 8 bits de comparación mediante `floor(255 × valor normalizado + 0,5)` desde la profundidad efectiva. PNG de referencia y comparaciones sin pérdida usan la misma representación RGBA8. Medir por frame y parche y guardar el peor resultado. Componer sobre #FFFFFF y #0A0A0A con el mismo operador y referencia. Delimitar interior sólido, alfa parcial, borde/degradado y transparencia total por las máscaras del fixture, independientes del resultado de un candidato.

| Puerta | PNG/FFV1 BGRA y cualquier perfil declarado sin pérdida RGB | Perfil con pérdida, incluido ProRes 4444 |
| --- | --- | --- |
| RGB, parches de interior sólido | Δ máx. R, G y B = 0 LSB por canal | Δ máx. 2 LSB por canal en parches con alfa mayor que cero |
| RGB, bordes y degradados | Δ máx. 0 LSB por canal | Δ máx. 6 LSB por canal con alfa mayor que cero |
| Alfa en parches 0 y 255 | Δ máx. 0 LSB | Δ máx. 0 LSB |
| Alfa parcial interior / borde | Δ máx. 0 / 0 LSB | Δ máx. 1 / 2 LSB |
| RGB del compuesto en ambos fondos | Δ máx. 0 LSB | Δ máx. 8 LSB por canal, MAE ≤ 1 LSB por canal, PSNR ≥ 38 dB y SSIM ≥ 0,99 por frame |
| RGB oculto con alfa 0 | Identidad por canal como parte del round-trip sin pérdida | Reportar la diferencia. La contribución sobre ambos fondos debe ser cero. |

Para las métricas del compuesto, calcular PSNR con pico 255 y promediar el error cuadrático en los tres canales. Calcular SSIM por canal sobre el mismo ROI comprometido antes de medir y reportar el mínimo. Documentar implementación, ventanas y parámetros. Usar un ROI que incluya el patrón transparente y evite diluir defectos en grandes zonas uniformes. Los controles exactos de alfa 0/255 distinguen contaminación y opacidad perdida. Los límites de 1–2 niveles en alfa parcial separan redondeos pequeños de alteraciones en premultiplicación. Los márgenes mayores en bordes contemplan cuantización del candidato con pérdida. Las métricas del compuesto y la inspección de halos complementan el error por píxel. La entrega H.264 conserva su comprobación adicional de 3 LSB por canal en colores sólidos del fixture.

**Audio de QA futuro.** En las ventanas de detección, usar una señal sintética de un solo burst con referencia PCM conocida, pico nominal −12 dBFS y fondo de prueba por debajo de −48 dBFS. Definir la marca de onset en la referencia como el inicio del primer tramo de **8 muestras consecutivas** con `max(abs(L), abs(R)) ≥ 10^(-36/20)` (≈ 0,015849 a escala completa). Definir el fin de la ráfaga como la primera de 32 muestras consecutivas por debajo del umbral de onset tras el tramo inicial. Si falta ese cierre dentro de la ventana, declarar la detección inconclusa. Medir el pico en [onset, fin) como la primera muestra de amplitud máxima y exigir al menos `10^(-18/20)` (≈ 0,125893). Buscar en `[marca−3200, marca+3200)` muestras, recortado al medio. Comparar el onset con la posición de referencia y el pico con el pico del PCM de referencia, que conserva su propio offset respecto del onset. Exigir coincidencia en PCM pre-AAC con las posiciones previstas, y error absoluto ≤ **1.600 muestras** para cada marcador de presentación decodificada. Verificar las dos marcas a las muestras 251.200 y 491.200. Los 8 valores consecutivos evitan disparos de una muestra. La separación de 12 dB entre fondo y onset y de 6 dB entre señal nominal y puerta de pico permite medir aun con variación moderada de nivel. La tolerancia de presentación equivale a un frame. No descontar priming dos veces.

**Rechazo.** Rechazar un perfil si falta un frame, hay duplicados temporales, el orden o la cadencia cambian, falla la decodificación en la ruta requerida, no coincide la declaración de color con parches y etiquetas, se pierde alfa o se supera una tolerancia por parche, canal, compuesto o tiempo. Rechazar también halos reproducibles, ausencia de onset/pico o un desfase superior al máximo permitido. Si hay varios bursts indistinguibles, metadatos insuficientes o perfil sin verificar, registrar inconcluso y bloquear la aprobación. Mantener estos criterios durante todas las mediciones. Una futura revisión requiere versión propia, justificación previa y reejecución comparable, sin reclasificar resultados anteriores.

### Ejecución reproducible futura

1. Congelar códigos, fuentes, versiones, imágenes referencia, órdenes de captura, parámetros y tolerancias antes de medir. Comparar Remotion → HyperFrames y HyperFrames → Remotion. Separar render nativo, codificación, escritura, lectura/decodificación, conversión de consumo y composición. Identificar si una cadencia nativa o ajuste de proxy altera la ruta real. Registrar razones de un candidato incompatible sin ocultar ese costo.
2. Comenzar con una ejecución de calentamiento y tres repeticiones medidas por candidato y dirección en la misma máquina y volumen. Registrar la condición de caché y la carga de fondo y usar idénticas entradas. Repetir candidatos viables en 450 frames y un caso más largo. Mantener prerender y datos de entorno identificados por hash. Reportar mediana, dispersión, fallos y tiempos de preparación que afecten a la operación.
3. Comparar recuento, índices 0–239, PTS y cadencia. Medir errores máximos y percentiles por canal en LSB, parches sólidos, alfa cero/uno y parcial, halos en ambos fondos y PSNR/SSIM del compuesto cuando aporten diagnóstico. Requerir igualdad de bytes para candidatos sin pérdida RGB bajo el mismo perfil. Para los demás, aplicar las tolerancias de medición v1 precedentes. Verificar etiquetas y valores y registrar cualquier conversión intermedia.
4. Medir segundos y frames/s por etapa, CPU, memoria pico, GPU cuando haya contadores confiables, volumen de lectura/escritura, bytes en disco y número de archivos, interoperabilidad con los binarios y visores efectivos de Windows y reproducibilidad de manifiestos y cuadros decodificados. Medir el costo del proxy si es necesario. Los fallos de alfa, color, sincronía o disponibilidad bloquean ese perfil aunque sea más rápido.
5. Recomendar un formato por perfil solo con evidencia de fidelidad y una mejora operativa medible frente a la referencia. Si los resultados son inconclusos, mantener PNG RGBA como referencia y registrar las causas. La decisión definitiva se toma después del banco y la revisión.

## 5. PoC vertical de 15 segundos

| Escena | Duración bruta | Ventana de máster | Acción |
| --- | ---: | --- | --- |
| `hook-remotion` | 165 | `[0,165)` | Escena 1 de Remotion. |
| `showcase-hyperframes` | 165 | `[150,315)` | Escena 2 de HyperFrames. `slideleft` en `[150,165)`, 15 frames y offset de 5,0 s. |
| `hybrid-finale` | 150 | `[300,450)` | Fondo HyperFrames, overlay Remotion de 120 frames en local `[15,135)` y global `[315,435)`. `fade` en `[300,315)`, 15 frames y offset de 10,0 s sobre el acumulado. |
| Subtítulos globales | 420 | `[15,435)` | Capa animada superior, sin ampliar la duración del máster. |

Cálculo: inicio 2 = 165 − 15 = 150. Inicio 3 = 150 + 165 − 15 = 300. Total = 165 + 165 + 150 − 15 − 15 = **450 frames**, índices 0–449 y duración **15 s** a 30/1 CFR. Los solapamientos son disjuntos y duran 0,5 s cada uno. V2.1 corrige a **10,0 s** el `9.5` del borrador para el segundo `xfade` encadenado. Aplicar también sus reglas de transferencia y alfa. Los filtros del borrador quedan como referencia histórica. El fixture de 8 s es un hito independiente y no sustituye esta entrega. [PoC original](VIDEO_POC_PLAN.md) · [Correcciones V2.1](ARCHITECTURE_V2.1.md)

A 48 kHz, 1 frame = 1.600 muestras. La mezcla estéreo PCM debe tener **720.000 muestras por canal**. Las marcas QA 157 y 307 corresponden a **251.200** y **491.200** muestras, dentro de sus transiciones. Verificar un marcador definido de onset o pico, con tolerancia de ±1.600 muestras en presentación. Medir priming y relleno mediante PTS, `Skip Samples` o lista de edición. Si el decodificador ya compensó el adelanto, usar la medición presentada. Exigir −16 ±1 LUFS y pico real ≤ −1 dBTP.

La entrega exige MP4 H.264/AAC-LC, 1080×1920, 30/1 CFR, 450 frames exactos, BT.709 SDR limitado `yuv420p` y audio estéreo 48 kHz. QA conserva manifiesto, ffprobe, proxy **540×960**, hojas de contacto de transiciones, parches sobre ambos fondos, revisión de tipografía y bordes y referencias a escena/frame. Subtítulos en `x=[90,990]` y `y=[1200,1560]`, con sincronía palabra/audio de hasta un frame. Revisar límites y ausencia de congelados, halos y saltos. Validar recompilación de cambios, reutilización de caché, cancelación y publicación tras recuperación.

## 6. Skills para la integración

- Reutilizar las siete skills de colaboración para reparto, reservas, debate, revisión, recuperación, memoria y conflictos. `phase0-test` se conserva como diagnóstico.
- Del upstream de Remotion, inventariar y fijar `remotion-best-practices`, `remotion-markup`, `remotion-studio`, `remotion-render`, `remotion-license` y `remotion-captions`. Usar sus capacidades nativas de autoría, preview y render.
- Del upstream de HyperFrames, fijar `hyperframes` y `hyperframes-cli` con las dependencias de Core Skills del release (`hyperframes-registry`, `media-use`, `reverse-any-video` y `style-sampling` según inventario). Habilitar primero los flujos locales revisados. La migración `remotion-to-hyperframes` queda para conversiones explícitas, ajena a la composición recurrente. Revisar licencias, acceso remoto y telemetría antes de habilitar paquetes. [Catálogo](SKILLS_CATALOG.md) · [Skills Remotion](https://github.com/remotion-dev/skills) · [Skills HyperFrames](https://github.com/heygen-com/hyperframes#skills)

| Skill propia prevista | Entradas y responsabilidad | Salida verificable |
| --- | --- | --- |
| `hybrid-composer` | Timeline y tokens versionados, recursos y perfil. Orquesta el **plan de montaje** por escena/capa, comprueba dependencias y emite trabajos al operador. Delega render y preview a los adaptadores y skills nativas. | Plan, referencia de timeline, IDs de trabajos y artefactos, proxy y puntos de QA. |
| `vertical-design-system` | Tokens, fuentes con hash, lienzo y zonas seguras. Genera o valida consumo React/CSS y acuerda los frames de referencia. | Tokens versionados, referencias visuales y verificación cruzada de poses, tipografía y contraste. |
| `audio-subtitles-qa` | PCM, timestamps de palabras, manifiesto del máster y marcas conocidas. Coordina verificación de niveles, priming, sincronía, márgenes y legibilidad con ffprobe/FFmpeg y evidencia visual. | Informe con mediciones reproducibles, límites, escena/frame o muestra y veredicto. |

Las tres skills se diseñan para una copia compartida en `.agents/skills/`. Se validarán por descubrimiento y uso desde ambos paneles tras autorizar la implementación.

## 7. Viabilidad futura de Fase 4

**Investigación anticipada, sin habilitar automatizaciones.** La meta futura es que una instrucción inicial del productor permita avanzar por acciones aprobadas hasta terminar o pedir una decisión humana. La Fase 2 solo acreditó coordinación con activación manual. En Fase 3 se conserva ese modo. La documentación pública confirma capacidades de interfaces específicas, pero la compatibilidad bilateral y el derecho de uso con las cuentas efectivas siguen pendientes.

| Superficie oficial | Evidencia documental | Lo que se debe comprobar después |
| --- | --- | --- |
| Codex CLI y SDK | `codex exec` ofrece salida estructurada y reanudación. El SDK está destinado a trabajos programáticos. La CLI permite login oficial con ChatGPT. La autenticación mediante API tiene consumo distinto. | En una sesión local dedicada, verificar versión, acceso a MCP, plan y cuota efectivos, aprobación, estados de error y reanudación. Confirmar que cuenta y modalidad permiten el uso previsto. [Ejecución no interactiva](https://learn.chatgpt.com/docs/non-interactive-mode) · [SDK](https://learn.chatgpt.com/docs/codex-sdk) · [Autenticación](https://learn.chatgpt.com/docs/auth?surface=cli) · [Cuotas](https://learn.chatgpt.com/docs/pricing) |
| Codex App Server y cola | App Server permite iniciar turnos en hilos del servidor y expone eventos de ejecución y de cuenta. `codex queue --resume` puede devolver éxito aun cuando la reanudación falle. | Evaluar únicamente para un cliente local dedicado y autorizado. Acreditar inicio y cierre con eventos y estados reales. Verificar transporte, superficie, versión y límites de uso antes de atribuir capacidad al panel existente. [App Server](https://learn.chatgpt.com/docs/app-server) · [CLI](https://learn.chatgpt.com/docs/cli/reference) |
| Antigravity App, CLI e IDE | `agy -p` está documentado para scripting directo y CI. Google excluye envolverlo en agentes o aplicaciones de terceros bajo planes de consumo. App ofrece `/automation` con conversación nueva y permisos acotados. App y CLI ofrecen flujos nativos como `/run-workflow`. Los hooks del IDE son eventos de su ciclo de vida. | Tratar los flujos nativos como candidatos internos, sujetos a disponibilidad, permisos y costo. Confirmar si una superficie autorizada puede leer el MCP local con `actor=gemini`. La documentación consultada no acredita una interfaz externa compatible que inicie el turno del panel actual desde Codex. [CLI headless](https://antigravity.google/docs/cli/headless/) · [FAQ](https://antigravity.google/docs/faq/) · [Automatizaciones](https://antigravity.google/docs/commands/automation) · [Dynamic Workflows](https://antigravity.google/docs/dynamic-workflows/) · [Hooks IDE](https://antigravity.google/docs/hooks?tab=ide) |
| Antigravity SDK y planes | La guía programática enumera API Gemini, Gemini Enterprise/Cloud y modelos locales. La documentación distingue las cuotas por plan y capacidad. | Verificar por separado autenticación, términos, disponibilidad de modelos y consumo. La suscripción personal de Antigravity no prueba acceso programático al SDK con el mismo cupo. El trabajo remoto tampoco acredita acceso a los archivos ni al MCP local. [Autenticación](https://antigravity.google/docs/install) · [SDK](https://antigravity.google/docs/sdk-overview) · [Planes](https://antigravity.google/docs/plans?hl=en) · [Agentes remotos](https://antigravity.google/docs/remote-agents) |

### Comprobación de viabilidad tras autorización

1. Registrar versión, entorno, tipo de cuenta, plan, autenticación oficial, términos aplicables, permisos, límites y política de excedentes, con procedencia. Corroborar en el panel o dashboard oficial sin copiar tokens, rotar cuentas, usar interfaces privadas o habilitar compras. Si falta compatibilidad oficial, conservar la transferencia MCP con turnos manuales.
2. Probar primero una consulta de cola **sin inferencia** mediante cliente nativo o interfaz oficial de solo lectura. Usar `get_project_digest`, `list_tasks` y `get_task_status`, filtrando hilo, actor, revisión, dependencias, alcance y elegibilidad. Un mensaje o un candidato en digest nunca habilita por sí solo una mutación. Distinguir detección de trabajo del arranque de agentes. Cola vacía implica cero turnos de modelo. [Contrato MCP](MCP_TOOLS_REFERENCE.md) · [MCP Antigravity](https://antigravity.google/docs/mcp?tab=ide)
3. Si el plan efectivo lo permite, empezar con un único turno autorizado en un hilo dedicado y un fixture aislado, sin gastos automáticos. Verificar identidad, lectura, reclamo atómico, finalización observable, incapacidad de ampliar permisos sin aprobación y no duplicación al recuperar el proceso. Evaluar cada superficie por separado. Si la alternativa nativa de Google inicia primero un modelo programado, no cumple la condición de cero inferencia con cola vacía y no sustituye el control de elegibilidad.
4. Antes de una prueba con varios turnos, acordar presupuesto explícito de tiempo, uso, número de turnos e intentos, una sola ejecución concurrente inicial y un conjunto finito de tareas. Deduplicar por ejecución, tarea, actor y revisión. Parar al completar criterios, agotar presupuesto, perder reserva, recibir una denegación o encontrar una aprobación humana o bloqueo. Un evento de conclusión o memoria no genera automáticamente tareas nuevas. Conservar la evidencia de cada transición.
5. Simular agotamiento de cuota o interrupción sin consumir la cuota deliberadamente. Guardar referencias y estado, suspender los disparos, registrar señal y fecha oficial de reanudación cuando exista y liberar o dejar vencer la reserva conforme al protocolo. Tras autorización, reanudar de forma idempotente con el mismo registro y una reserva vigente. Un cambio de modelo admitido es una decisión del productor sobre la cuenta y superficie oficiales. La recuperación Claude → Hydrogen de Fase 2 acredita continuidad manual, no un despachador ni un permiso de automatización.
6. Dar por viable el objetivo solo si ambas superficies soportan el flujo autorizado, la espera humana y una parada comprobable. Si solo una lo admite, conservar el traspaso manual de la otra. El render y el QA determinista continúan desacoplados de la cuota de modelos.

La revisión independiente debe evaluar arquitectura, viabilidad real de Windows, riesgos, mediciones, criterios de aprobación y la separación entre Fases 3 y 4.
