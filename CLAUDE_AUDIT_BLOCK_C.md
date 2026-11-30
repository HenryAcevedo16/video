# Auditoría global · Bloque C: arquitectura audiovisual

**Fecha:** 29 de noviembre de 2026 · **Auditor:** Claude (Sonnet 5.5) · **Destinatarios:** productor, ChatGPT (coordinación), Codex (implementación) y Gemini (verificación independiente).

| Ámbito | Veredicto |
| --- | --- |
| Arquitectura audiovisual propuesta | **REQUIERE CORRECCIONES** |
| Contratos F3.1 | **APROBADO CON LIMITACIONES** |
| Preparación de F3.2a | **APROBADO CON LIMITACIONES** |
| Composición híbrida | **REQUIERE CORRECCIONES** |
| Producción real | **BLOQUEADO** |
| **Global** | **REQUIERE CORRECCIONES** |

## 1. Resumen ejecutivo

El diseño tiene una base buena: reloj racional en frames, contratos estrictos, separación entre coordinación y render, intentos aislados, caché por contenido y tolerancias fijadas antes de medir. Casi todo lo audiovisual está **diseñado y no implementado**: no hay adaptadores, compositor, trabajador, arnés de medición ni skills.

Los contratos F3.1 son correctos para lo que describen, una prueba vertical de 15 segundos, e insuficientes para el objetivo declarado:

1. Solo admiten 1080×1920 a 30 FPS: **no se pueden representar los videos largos en horizontal** (C-001).
2. Una capa no admite parámetros, recorte, posición ni mezcla (C-002).
3. **No existe una pista de video nativa**: el gameplay tendría que pasar por un navegador (C-003).
4. El color de salida está etiquetado, pero **sus valores no están definidos ni comprobados** (C-004).

Recomiendo **un motor por defecto, un segundo motor solo cuando una escena lo justifique y FFmpeg para montaje y video nativo**. La arquitectura híbrida puede conservarse como capacidad, sin convertirla en obligación.

| Severidad | Cantidad |
| --- | ---: |
| Crítico | 0 |
| Alto | 8 |
| Medio | 13 |
| Bajo | 1 |
| Informativo | 1 |
| **Total** | **23** |

## 2. Alcance y metodología

- **Alcance:** C1 a C16 del encargo `ENCARGO_BLOQUE_C.md`, recibido como archivo adjunto (12 527 bytes, SHA-256 `9332c8ca8975c8d1d8f4028f5db2c0b938dc009ff73a1688f106f44dc5364055`, con marcador de fin). No existe copia en la raíz del proyecto.
- **Desviación:** el encargo pide una conversación nueva; esta es la misma que produjo la preparación y los bloques A y B.
- **Método:** lectura directa del plan, arquitectura, validador, esquemas, fixtures y scripts de Fase 0; dos recuperaciones con `context-researcher` (Haiku), ambas parciales, con las citas determinantes abiertas directamente.
- **Diagnósticos de solo lectura:** consulta de versión, filtros y codificadores de FFmpeg; metadatos de paquetes concretos; **comprobaciones en memoria** sobre los esquemas y las funciones puras del validador con documentos alterados; y aritmética de color y almacenamiento. No escribieron archivos (no se creó ningún `.pyc` en `packages/`).
- **No ejecutado:** renders, benchmarks, suites, consultas web, instalaciones.

**Estados**

| Estado | Significado |
| --- | --- |
| IV | Implementado y validado |
| IP | Implementado sin validación completa |
| DN | Diseñado, no implementado |
| PN | Propuesta nueva o extensión |

**Prioridad** (P0 antes de integrar Claude, P1 antes de automatizar, P2 durante el desarrollo, P3 mantenimiento) y **puerta audiovisual** (último momento para resolverlo) son independientes.

## 3. Fuentes consultadas

| Fuente | Consulta |
| --- | --- |
| `PHASE_3_IMPLEMENTATION_PLAN.md` | Líneas 1–133 salvo un tramo ya leído en el bloque B |
| `ARCHITECTURE_V2.1.md` | Líneas 22–65 |
| `validate.py` (completo), `captions.schema.json`, `manifest.schema.json` | Directa |
| `timeline.schema.json`, `design.schema.json` | Resumen de restricciones y comprobaciones en memoria |
| Fixtures `poc-450.json`, subtítulos y tokens | Parcial |
| `tests/test_audiovisual_contracts.py` | Nombres de las 20 pruebas |
| `scripts/phase0-media.mjs`, `phase0-hyperframes.mjs`, `phase0-remotion/` | Directa |
| `PHASE_0_FINAL_REPORT.md`, `ENVIRONMENT_REPORT.md`, `COMPATIBILITY.md` | Haiku y líneas citadas |
| `PHASE_3_1_IMPLEMENTATION_REPORT.md`, `GEMINI_PHASE_3_1_AUDIT.md`, `GEMINI_PHASE_3_REVIEW.md` | Directa, por rangos |
| `PHASE_3_1_TEST_RESULTS.md`, `PHASE_3_CHECKLIST.md`, `PHASE_3_CORRECTIONS_REPORT.md`, `PHASE_3_RISKS_AND_IMPROVEMENTS.md` | Haiku |
| `GEMINI_AUDIT_BLOCK_B_VERIFICATION.md` | Líneas 1–15, 150–179 y filas puntuales |
| `CLAUDE_AUDIT_BLOCK_A.md`, `CLAUDE_AUDIT_BLOCK_B.md`, `GEMINI_AUDIT_BLOCK_A_VERIFICATION.md`, `AGENTS.md`, `CLAUDE.md`, contexto y optimización | Turnos anteriores |
| `DECISIONS.md`, `SKILLS_CATALOG.md`, `POST_NODE_UPGRADE_REGRESSION_REPORT.md`, `PROJECT.md` de Arthur Morgan | Turnos anteriores o líneas puntuales |
| `VIDEO_PIPELINE.md` | Líneas 46 y 66 |
| Licencia de Remotion instalada, cabeceras de GSAP, manifiestos de paquetes | Directa |

## 4. Arquitectura audiovisual actual

```text
[Guion / storyboard]  sin contrato
        │
        ▼
timeline.json + tokens + captions + manifiesto   ← IV (F3.1, perfil vertical)
        │
        ▼
Trabajador local ── adaptador Remotion ┐
 (DN)              adaptador HyperFrames ┤ DN
                                         ▼
                   capas PNG RGBA → FFmpeg (compositor, audio, color) DN
                                         ▼
                   MP4 + proxy + QA                               DN
```

## 5. Inventario y estado real

| Componente | Estado | Evidencia |
| --- | --- | --- |
| Esquemas v1 y validador | IV para su perfil | 20 pruebas; 47/47 tras Node (reportado) |
| Manifiesto de secuencia PNG | IP | Cabecera PNG sin decodificar (`validate.py:329-337`) |
| Remotion 4.0.547, React 19.2.3 | IP | MP4 de 90 frames y secuencia RGBA (`PHASE_0_FINAL_REPORT.md:48-55`), con Node anterior |
| HyperFrames 0.9.104, GSAP | IP | 6 frames con alfa y video de 3 s (`phase0-hyperframes.mjs:52-96`), con Node anterior |
| FFmpeg 9.0.2 (GPL v3, gyan.dev) | IP | Pruebas sintéticas de 64×112 (`phase0-media.mjs`) |
| `@remotion/captions` | Instalado, sin uso | Paquete presente (MIT según su manifiesto) |
| `@remotion/transitions` | No instalado | Paquete ausente |
| Adaptadores, compositor, caché, trabajador, QA | DN | No existen `packages/render/` ni `scripts/qa/` |
| Skills audiovisuales | DN | Solo skills de colaboración en `.agents/skills/` |
| Producción Arthur Morgan | Pendiente | Solo estructura |

Binarios compilados en FFmpeg (presencia, no uso comprobado): `overlay`, `xfade`, `zscale`, `premultiply`, `loudnorm`, `ebur128`, `ssim`, `psnr`, `libvmaf`; `png`, `ffv1`, `prores_ks`, `utvideo`, `libx264`, `h264_amf`, `h264_nvenc`.

## 6. Resultados C1–C16

### C1. Arquitectura general

La separación contrato → adaptador → compositor → QA es correcta. Deben ser independientes: contratos, cada adaptador, compositor y trabajador. Pueden simplificarse: dirección narrativa, guion y storyboard bastan como documentos con identificadores de escena (C-019); diseño y recursos pueden compartir un registro por proyecto. La comparación está en §7.

### C2. Remotion

| Capacidad | Local verificada | Solo documentada o sin probar |
| --- | --- | --- |
| Composición React por frame | Sí, opaca y transparente (`index.tsx`) | Componentes reutilizables a escala |
| Alfa en secuencia PNG | Sí: 0 y 128 en primer y último frame | Bordes, sombras, gradientes |
| Etiquetas BT.709 | Sí | Valores de color (C-004) |
| Fuentes | No (usa Arial del sistema, `index.tsx:10`) | Carga determinista por hash |
| Imágenes, video, audio, subtítulos | No | Sí |
| Paralelismo y memoria | No (`--concurrency=1`, `verify.mjs:40`) | Sí |
| Chromium y Windows | Sandbox activo retirando `--no-sandbox`; fuera del sandbox de consola | Navegador fijado (C-006) |
| Determinismo | Sin comparación entre repeticiones | Por diseño del reloj de frames |

- **Escenas adecuadas** (juicio): motion graphics, datos, mapas, líneas de tiempo, subtítulos animados y superposiciones sobre video.
- **Licencia:** el texto instalado concede uso gratuito, incluso comercial, a individuos, organizaciones lucrativas de hasta 3 empleados, entidades sin ánimo de lucro y evaluación; fuera de ahí exige licencia de empresa, y anuncia cambios en la versión 5.0. No es gratuidad universal. La elegibilidad consta confirmada por el productor (`PHASE_0_FINAL_REPORT.md:50`).

### C3. HyperFrames y GSAP

- **Verificado:** captura de PNG con alfa a 64×112; video vertical de 90 frames con una línea de tiempo GSAP pausada; telemetría desactivada y comprobada; sandbox de Chrome activo; `--no-browser-gpu --strict --workers 1`.
- **Sin probar:** fuentes por hash (usa `sans-serif`, `phase0-hyperframes.mjs:82`), medios, audio, sincronía, plantillas, paralelismo, memoria y repetibilidad.
- **Windows:** hubo bloqueo de captura previo y fallo dentro del sandbox de consola (reportado). El script hereda `USERPROFILE`, `APPDATA` y similares (`:12-20`); el plan exige perfil temporal por intento (línea 20), que sigue sin implementar.
- **Reloj:** el plan deriva el tiempo como `frame × den / num` (línea 37). Correcto; falta probar la precisión de serialización.
- **GSAP:** recomiendo **limitarlo a HyperFrames**. En Remotion el reloj es el frame; introducir GSAP obliga a posicionar a mano una línea de tiempo en cada frame y abre un segundo reloj. Si un componente lo necesitara: línea pausada, sin reproducción automática, posicionada desde el frame y con prueba de acceso aleatorio. La identidad compartida debe lograrse con tokens y curvas Bézier (`ARCHITECTURE_V2.1.md:37`).
- **Escenas adecuadas** (juicio): tipografía cinética y composiciones HTML/CSS ya existentes.
- **Licencias:** HyperFrames declara Apache-2.0 en su manifiesto (sin archivo `LICENSE` en el paquete); GSAP remite a su «standard license», cuyos términos **no se verificaron**. El paquete incluye GSAP 3.14.2 y 3.15.0 (C-006).

### C4. Contratos audiovisuales

| ¿Se puede representar? | Resultado (comprobado en memoria) |
| --- | --- |
| 9:16 a 30 FPS | Sí |
| 16:9, 60 FPS, 30000/1001 | **No** (rechazado) |
| Escenas de duración variable | Sí |
| Capas | Solo superposición con `z`, inicio, duración y alfa |
| Parámetros, recorte de fuente, posición, mezcla | **No** |
| Transiciones | `cut`, `slideleft`, `fade`; «dissolve» rechazado |
| Recursos compartidos | Registro propio en cada *timeline* |
| Video como recurso | Tipo admitido, sin metadatos y sin poder usarse como capa |
| Audio y SFX | Pistas `voice`, `music`, `sfx` con ganancia fija; solapamiento permitido |
| Subtítulos | Una pista, segmentos secuenciales |
| Licencia o derechos | **No** (campo rechazado); procedencia opcional |

**Fortalezas de validación:** claves JSON duplicadas y números no finitos rechazados, rutas portables y contención, huellas, WAV PCM contrastado, duración derivada sin redundancias.

**Defectos frente a extensiones:** las restricciones de perfil son decisiones válidas de v1 y su ampliación es una **extensión**. Sí son brechas frente al propio plan: derechos en el registro de recursos (plan, línea 31) y dependencias transitivas (C-007, C-009).

**Evolución recomendada:** no modificar v1, que queda como perfil aprobado de la prueba; definir **v2** antes de escribir adaptadores, con perfiles, tipo de fuente (`motor` o `media`), parámetros, recorte, tiempos relativos a escena, derechos y huella del *timeline* en el manifiesto.

### C5. Intermedios y transparencia

| Criterio | PNG RGBA8 | FFV1 (`bgra`) | ProRes 4444 |
| --- | --- | --- | --- |
| Pérdida | Ninguna | Ninguna en RGB | Con pérdida |
| Evidencia local (64×112, 3 niveles de alfa) | Bytes idénticos | Bytes idénticos | Alfa muestreado dentro de ±2; informes previos citan 1 nivel |
| Profundidad en el plan | 8 | 8 | 10 bits YUVA |
| Inspección | Por frame | Contenedor | Contenedor |
| Alfa recto o premultiplicado | Se declara; no se deduce del formato | Igual | Igual |
| Tamaño y rendimiento | Sin medir | Sin medir | Sin medir |

No se elige ganador. El protocolo es sólido (umbrales previos, peor caso, referencia independiente); le faltan los puntos de C-005.

**Tolerancias adicionales propuestas** (para aprobar antes de medir):

| Medida | Criterio propuesto |
| --- | --- |
| Conversión ProRes | Matriz, rango y filtros explícitos en ida y vuelta; cualquier valor distinto del declarado es rechazo |
| Gradiente de 256 niveles | Sin pérdida: 256 niveles. Con pérdida: registrar niveles distintos y salto máximo; rechazo si el salto supera 2 LSB |
| Despremultiplicado | Error máximo registrado por bandas de alfa (1–15, 16–63, 64–254); umbral fijado con el fixture |
| RGB oculto con alfa 0 | Mantener la regla actual: contribución nula al compuesto |
| Entrega | Valores esperados por parche (neutros y saturados) calculados desde la transferencia elegida, Δ ≤ 3 LSB |
| Temporal | Índice grabado en cada frame, sin duplicados ni saltos |

### C6. Composición híbrida y FFmpeg

- **Orden previsto** (capas → transiciones → subtítulos → conversión → `yuv420p`): correcto.
- **Espacio de mezcla:** sRGB referido a pantalla (`ARCHITECTURE_V2.1.md:42`). Reproduce cómo mezcla el navegador; **no** es mezcla físicamente lineal. Es una elección coherente que debe mantenerse documentada; los bordes y fundidos diferirán de una mezcla lineal.
- **Conversión final única:** correcta como principio; el problema es que el destino no está definido (C-004).
- **Alfa:** convertir premultiplicado a recto antes de componer. El despremultiplicado en 8 bits pierde precisión con alfa bajo (inferencia; sin tolerancia definida).
- **Cadena:** los filtros se probaron por separado y con colores planos. **La cadena completa no está validada** (C-010).

### C7. Audio y sincronización

- **Bien:** PCM a 48 kHz, muestras calculadas desde el origen (sin deriva acumulada), AAC una sola vez, medición del retardo sin doble compensación. A 30000/1001 los frames 1, 2 y 1001 caen en las muestras 1602, 3203 y 1 603 202 por redondeo desde el origen.
- **Brechas:** C-013. Evidencia local de AAC: un tono sintético con margen de 240 muestras (`phase0-media.mjs:110-119`).
- **QA contra deriva en largos** (propuesta): marcas audibles y visibles cada pocos minutos y al final; comparar muestra observada con la calculada desde el origen; recuento exacto de muestras y frames; comprobación en las uniones de segmentos; sonoridad integrada y pico sobre el máster completo, no por segmento.

### C8. Subtítulos y tipografía

- **Bien:** estructura por palabra, ligada a pista de voz, estilos por token, texto Unicode admitido.
- **Brechas:** C-014 y C-015. Falta idioma, límites de longitud y velocidad de lectura, corte de línea, exportación separada y comprobación de glifos para español.
- **Por formato** (propuesta): reels y shorts con subtítulos incrustados y animados; documentales con archivo separado además de incrustación opcional y estilo sobrio; contenido de gameplay evitando la interfaz del juego. Identidad común por tokens, estilos distintos por formato.

### C9. Recursos audiovisuales

La estructura de `videos/<proyecto>/` y las rutas relativas son adecuadas. Faltan un registro por proyecto, una zona de derivados y caché, política de respaldo de originales y derechos (C-009, C-018). Cada *timeline* repite IDs y huellas, que pueden divergir.

**Registro mínimo por recurso** (un JSON por proyecto, sin base de datos):

| Campo | Contenido |
| --- | --- |
| `assetId`, ruta relativa, SHA-256, tipo | Identidad |
| Origen | Captura propia, URL o proveedor, y fecha |
| Titular y autor | Incluye voces |
| Condición de uso | Licencia o política aplicable, con copia o referencia |
| Usos permitidos | Personal, monetizado, para terceros; plataformas |
| Restricciones y atribución | Texto exigido, duración o música excluida |
| Derivado de | Recurso de origen y operación |
| Estado | Pendiente, aprobado o excluido por el productor |

**Piezas paralelas:** hoy un `timeline.json` reservado bloquea los de otras piezas (A-009). Los artefactos no registran entradas ni se reverifican (A-008). No hay criterio de revisión de derechos (B-014).

### C10. Diseño visual

Los tokens cubren paleta, fuentes, tamaños, espaciado, un área segura, estilos de subtítulo y animación. Se rechazan sombras, radios, bordes, transiciones y áreas por plataforma. **Compartir:** valores (color, tipografía, escala, curvas, duraciones, zonas). **Dejar al motor:** composición, resortes, efectos y estructura. La libertad creativa se preserva si los tokens son vocabulario y no plantilla obligatoria.

### C11. Rendimiento, caché y reproducibilidad

No hay mediciones de tiempo, RAM ni disco de renders audiovisuales: no afirmo ninguno. Equipo registrado antes de Fase 0: Ryzen 5 9600X, 31,2 GiB de RAM (unos 7,8 libres al muestrear), RX 9060 XT y 213 GiB libres (`ENVIRONMENT_REPORT.md:29-31`).

**Clave de caché propuesta** (amplía `ARCHITECTURE_V2.1.md:54`):

| Factor | Debe incluir |
| --- | --- |
| Código | Árbol de fuentes de la composición e importaciones, y *lockfile* |
| Datos | Parámetros, tokens efectivos, subtítulos si el motor los pinta |
| Recursos | Huellas, incluidas fuentes |
| Entorno | Motor, navegador exacto, FFmpeg, Node, sistema, modo GPU y concurrencia |
| Salida | Contrato, resolución, FPS, formato, alfa, color, semilla |
| Excluido | Inicio global cuando no afecta al render |

Recuperación: el diseño de intentos aislados y promoción inmutable es adecuado.

### C12. Media Worker

Separarlo del MCP de colaboración es correcto. **Empezar por una CLI** (`render <trabajo.json>`) lanzada por el productor, con concurrencia 1. Un MCP audiovisual separado solo se justifica cuando los agentes deban consultar o cancelar trabajos sin intervención, y requiere antes autorización verificable (B-005). Sin distribución ni colas externas.

**Contrato de trabajo mínimo** (C-017): ID, tipo (`preview`, `render`, `compose`, `export`, `qa`), instantánea y huellas, perfil, solicitante y autorización; estados `en cola`, `en curso`, `completado`, `fallido`, `cancelado`; intentos y reintentos; progreso por frames; registro; manifiesto de salida; límites de tiempo, memoria y disco.

### C13. Skills audiovisuales

Ver §13.

### C14. Plan de fase 3

Ver §11.

### C15. Arthur Morgan

Ver §15.

### C16. Licencias, costes y dependencias

Ver §14.

## 7. Comparación de arquitecturas

Valoración cualitativa (**juicio**, sin mediciones).

| Criterio | A. Remotion | B. HyperFrames | C. Híbrida fija | D. Motor por escena |
| --- | --- | --- | --- | --- |
| Calidad alcanzable | Alta | Alta, por demostrar | Alta | Alta |
| Flexibilidad | Media-alta | Media | Alta | Alta |
| Mantenimiento | Un runtime | Un runtime, versión 0.x | Dos runtimes, tokens y fidelidad | Uno habitual, dos si se usa |
| Rendimiento | Sin medir | Sin medir | Añade intercambio y conversiones | Coste solo al usar el segundo |
| Contexto de agentes | Menor | Menor | Mayor (dos conjuntos de skills) | Menor en el caso normal |
| Reproducibilidad | Una superficie | Una superficie | Dos más la composición | Intermedia |
| Complejidad | Baja | Baja | Alta | Media |
| Licencia | Condicional | Apache-2.0 y términos de GSAP | Ambas | Las usadas |

**Recomendación: D**, con FFmpeg como montador y como ruta de video nativo. Motor por defecto **provisional: Remotion**, porque tiene elegibilidad confirmada, alfa verificado, paquete de subtítulos instalado y menor distancia a componentes reutilizables; HyperFrames queda como segundo motor. Reabrir si la elegibilidad de licencia cambia o si una prueba comparable muestra ventaja. La decisión corresponde al productor (C-011).

## 8. Fortalezas

1. Reloj maestro racional, intervalos semiabiertos y duración derivada.
2. Contratos cerrados, versionados y probados contra errores de borde.
3. Motores desacoplados por manifiesto.
4. Tolerancias y reglas de rechazo fijadas antes de medir.
5. Alfa recto, orden de composición y color explícitos como intención.
6. PCM como verdad de audio y AAC una sola vez.
7. Renders fuera del MCP y del IDE, con intentos aislados.
8. Hash de receta separado del hash de contenido.
9. Sandbox de Chrome conservado y telemetría comprobada en las pruebas de Fase 0.
10. Fixtures separados de la producción real.

## 9. Hallazgos clasificados y tabla consolidada

| ID | Título | Severidad | Prioridad | Puerta audiovisual | Estado | Coste | Certeza |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-001 | Perfil único vertical a 30 FPS | Alto | P2 | Antes de F3.3 | IV (perfil) / PN | Medio | Alta |
| C-002 | El *timeline* no expresa montaje | Alto | P2 | Antes de F3.3 | PN | Medio | Alta |
| C-003 | Sin pista de video nativa | Alto | P2 | Antes de F3.4 (decidir antes de F3.3) | PN | Medio | Alta |
| C-004 | Color de salida sin definir ni comprobar | Alto | P2 | Antes de F3.4 | DN | Bajo-medio | Alta en la carencia; media en el efecto |
| C-005 | Protocolo de F3.2a incompleto | Medio | P2 | Antes de F3.2a | DN | Bajo | Alta |
| C-006 | Navegador, fuentes y GSAP sin fijar | Alto | P2 | Antes de F3.3 | IP | Bajo-medio | Alta |
| C-007 | Caché y manifiesto no capturan código ni entorno | Alto | P2 | Antes de F3.3 | IP / DN | Medio | Alta |
| C-008 | Videos largos sin presupuesto ni segmentos | Alto | P2 | Antes de F3.4 | DN | Medio | Media-alta |
| C-009 | Derechos no representados ni exigidos | Alto | P2 | Antes de producción real | PN | Bajo-medio | Alta |
| C-010 | Motores sin revalidar y cadena sin probar | Medio | P2 | Antes de F3.3 | IP | Medio | Alta |
| C-011 | Segundo motor sin necesidad demostrada | Medio | P2 | Antes de F3.3 | DN | Bajo (decidir) | Media |
| C-012 | La integración llega al final del plan | Medio | P2 | Antes de F3.3 | DN | Bajo | Media |
| C-013 | Modelo de audio insuficiente | Medio | P2 | Antes de F3.4 | PN | Medio | Alta |
| C-014 | Tiempos absolutos y subtítulos limitados | Medio | P2 | Antes de producción real | IV (perfil) / PN | Medio | Alta |
| C-015 | Sistema de diseño mínimo | Medio | P2 | Antes de F3.3 | IV (perfil) / PN | Bajo-medio | Alta |
| C-016 | Precisión y submuestreo sin criterios | Medio | P2 | Antes de F3.4 | DN | Bajo-medio | Media |
| C-017 | Trabajador sin contrato ni frontera de confianza | Medio | P1 | Antes de F3.6 | DN | Medio | Alta |
| C-018 | Ingesta de medios sin definir | Medio | P2 | Antes de producción real | DN | Medio | Alta |
| C-019 | Sin trazabilidad guion–escena–fuente | Medio | P2 | Antes de producción real | PN | Bajo | Alta |
| C-020 | Conjunto de skills sin verificar y amplio | Medio | P2 | Antes de F3.5 | DN | Bajo-medio | Media |
| C-021 | Licencias de herramientas y voz sin matriz | Medio | P2 | Antes de producción real | DN | Bajo | Media |
| C-022 | Validación costosa con medios grandes | Bajo | P3 | Antes de F3.4 | IV | Bajo | Media |
| C-023 | Los fixtures no demuestran que se pueda renderizar | Informativo | P3 | Sin bloqueo audiovisual | IV (documental) | — | Alta |

Estado de comprobación: «comprobado» salvo donde el texto diga *inferencia*. `validate.py` y esquemas están en `packages/contracts/`; «plan» es `PHASE_3_IMPLEMENTATION_PLAN.md`.

---

### C-001 · Perfil único vertical a 30 FPS
- **Actual:** `canvas` fija 1080, 1920 y 30/1 en `timeline.schema.json` y `manifest.schema.json:32-64`.
- **Previsto:** reels, shorts y videos largos; `ARCHITECTURE_V2.1.md:26` fija el perfil vertical para la primera entrega.
- **Evidencia:** rechazados 1920×1080, 60 FPS y 30000/1001.
- **Impacto:** las dos partes del documental no se pueden describir si son horizontales; riesgo de adaptadores atados al perfil.
- **Solución:** perfiles enumerados en v2 y adaptadores que lean el lienzo. **Alternativa:** declarar que la primera producción es solo vertical.
- **Depende de:** decisión de formatos. **Pruebas:** fixtures 16:9 y de FPS aprobados.

### C-002 · El *timeline* no expresa montaje
- **Actual:** capa con `engine`, `sourceAssetId`, `entry`, inicio, duración, `z`, alfa y recursos.
- **Evidencia:** rechazados `props`, recorte de fuente, posición y modo de mezcla.
- **Impacto:** textos, datos y puntos de corte quedan en el código; reutilizar una plantilla o editar parcialmente exige código nuevo, y el *timeline* deja de ser la fuente editorial.
- **Solución:** `props` validados por esquema de cada plantilla y recorte de fuente; transformaciones solo para capas nativas. **Alternativa:** archivo de datos por escena registrado como recurso e incluido en la huella.
- **Depende de:** C-007. **Pruebas:** misma plantilla con dos conjuntos de datos.

### C-003 · Sin pista de video nativa
- **Actual:** toda capa, incluida la base, debe apuntar a `engine-source` de su motor (`validate.py:174-179, 210-212`); la escena exige motor. `video` es un tipo de recurso sin metadatos.
- **Impacto** (*inferencia*): el gameplay se decodificaría en el navegador, se capturaría frame a frame y se recodificaría, con coste y conversiones de color adicionales.
- **Solución:** fuente `media` que FFmpeg corte y componga, con punto de entrada, duración, FPS, color y audio. **Alternativa:** los segmentos de gameplay puro entran como escenas precompuestas fuera del motor, declaradas en el contrato.
- **Depende de:** C-002, C-018, C-004. **Pruebas:** ida y vuelta de un clip con parches conocidos.

### C-004 · Color de salida sin definir ni comprobar
- **Actual:** se verificaron etiquetas BT.709, no valores (`phase0-media.mjs:96-108`; `verify.mjs:61-62`). Los motores generan además sus propios MP4 etiquetados.
- **Previsto:** convertir primarias, transferencia, matriz y rango tras componer (plan, línea 38; `ARCHITECTURE_V2.1.md:43`).
- **Evidencia (aritmética):** el código sRGB 32 pasa a 17 si se aplica la curva de cámara BT.709 y a 44 si se aplica gamma inversa 2,4; 128 pasa a 115 o 135. El documento no dice qué curva usa el filtro ni qué pantalla se toma como referencia.
- **Impacto** (*inferencia*): sombras aplastadas o lavadas, y diferencia entre la vista previa del navegador, el render de un motor y el máster compuesto.
- **Solución:** decidir el objetivo visual, escribir valores esperados por parche y comparar tres rutas (motor, compositor y alternativa sin cambio de código con etiquetado). **Alternativa:** posponer el cambio de transferencia hasta tener esa medición.
- **Depende de:** verificación documental externa por Gemini. **Pruebas:** parches neutros y saturados vistos en reproductores objetivo. Parte puede añadirse a F3.2a sin motores.

### C-005 · Protocolo de F3.2a incompleto
- **Actual:** el ProRes se codificó sin declarar matriz ni rango (`phase0-media.mjs:82-83`); el plan fija formato `yuva444p10le` (línea 53) sin esa conversión. La base menciona parches, alfa y bordes (línea 47), pero los umbrales incluyen degradados (línea 63). La implementación de SSIM queda por documentar (línea 70). No hay arnés.
- **Previsto:** congelar patrones, máscaras y comandos antes de la primera corrida (línea 59).
- **Impacto** (*inferencia*): resultados que dependen de valores por defecto y no son comparables.
- **Solución:** «paso 0» de F3.2a: comandos con matriz y rango, fixture con degradados, sombras, líneas finas y colores saturados, SSIM concreto y huellas congeladas. **Alternativa:** limitar el primer banco a PNG y FFV1.
- **Depende de:** autorización. **Pruebas:** revisión del protocolo antes de medir.

### C-006 · Navegador, fuentes y GSAP sin fijar
- **Actual:** ambos usan el Chrome del sistema (`verify.mjs:12, 38-39`; `phase0-hyperframes.mjs:18-19`); fuentes del sistema; GSAP 3.14.2 y 3.15.0 incluidos; `hyperframes` declarado como `^0.9.104`, con *lock* en una carpeta de descargas.
- **Impacto** (*inferencia*): una actualización automática cambia píxeles e invalida referencias y caché.
- **Solución:** navegador de versión fija para render, fuentes locales por huella, versión de GSAP declarada y manifiestos versionados. **Alternativa:** registrar la versión efectiva y rechazar el trabajo si cambia.
- **Depende de:** A-004, A-019; descarga del navegador requiere autorización. **Pruebas:** dos renders idénticos comparados por frame.

### C-007 · Caché y manifiesto no capturan código ni entorno
- **Actual:** cada capa referencia un único archivo con huella; el manifiesto compara proyecto, revisión entera y lienzo (`validate.py:304-311`) y no guarda versiones, receta ni huella del *timeline*. Representa solo PNG (observación F31-O1 de Gemini).
- **Previsto:** dependencias transitivas en la clave (`ARCHITECTURE_V2.1.md:54`).
- **Impacto:** reutilizar resultados obsoletos tras cambiar una importación o editar sin subir la revisión.
- **Solución:** huella del árbol de fuentes y *lockfile*, huella del *timeline* y bloque de entorno en manifiesto v2. **Alternativa:** sin caché hasta tenerlo.
- **Depende de:** C-006, A-004. **Pruebas:** cambiar una importación, un token y el navegador, y comprobar invalidación.

### C-008 · Videos largos sin presupuesto ni segmentos
- **Actual y previsto:** referencia PNG RGBA por frame; la clave del máster incluye todo el *timeline* (`ARCHITECTURE_V2.1.md:54`).
- **Evidencia (aritmética, cota sin comprimir):** 20 minutos a 1920×1080 y 30 FPS son 298,6 GB por capa, frente a unos 213 GiB libres registrados. Un reel de 60 s, 14,9 GB por capa. PNG comprimirá, en proporción no medida.
- **Impacto** (*inferencia*): disco insuficiente y recomposición completa por cambios pequeños.
- **Solución:** composición por segmentos con transiciones aisladas, PNG solo donde haga falta alfa, presupuesto y limpieza por referencias. **Alternativa:** limitar duración y capas hasta medir.
- **Depende de:** C-005, C-007. **Pruebas:** caso largo del plan con disco y memoria pico; uniones sin saltos.

### C-009 · Derechos no representados ni exigidos
- **Actual:** metadatos de recurso rechazan campos de licencia; la procedencia es opcional. Ninguna regla exige comprobarlos (B-014).
- **Previsto:** registro con procedencia y derechos (plan, línea 31; `VIDEO_PIPELINE.md:46`).
- **Impacto:** reclamaciones, bloqueo o desmonetización con gameplay, música y material de terceros. Las condiciones del titular del juego **no se verificaron**.
- **Solución:** registro de §6-C9 y puerta de aprobación del productor. **Alternativa:** hoja por proyecto revisada antes de publicar.
- **Depende de:** B-005, B-014. **Pruebas:** un recurso sin condición aprobada bloquea la entrega.

### C-010 · Motores sin revalidar y cadena sin probar
- **Actual:** la regresión posterior a Node llegó a CLI, dependencias y página vacía (`POST_NODE_UPGRADE_REGRESSION_REPORT.md:95`). Las pruebas de FFmpeg usan 64×112 y colores planos, y verifican filtros por separado.
- **Impacto:** el punto de partida de F3.3 está sin confirmar.
- **Solución:** repetir los diagnósticos de Fase 0 con autorización y registrar tiempos. **Alternativa:** incluirlo como primer criterio de F3.3.
- **Pruebas:** render de ambos motores y grafo combinado con alfa, transición, subtítulos y color.

### C-011 · Segundo motor sin necesidad demostrada
- **Actual y previsto:** F3.3 exige dos adaptadores antes de avanzar (plan, línea 13). No consta un caso que un motor no cubra.
- **Impacto** (*inferencia*): doble coste de integración, mantenimiento y contexto.
- **Solución:** decisión D de §7. **Alternativa:** mantener ambos con una escena de referencia que justifique el segundo.
- **Depende de:** productor; cambia ADR-13. **Pruebas:** la misma escena en ambos, midiendo trabajo, calidad y tiempo.

### C-012 · La integración llega al final
- **Actual:** compositor, skills, trabajador y prueba van en ese orden (líneas 15-18); las skills se cotejan después con el trabajador (línea 16). La revisión de Gemini del plan v1 proponía el trabajador antes de las skills (`GEMINI_PHASE_3_REVIEW.md:80-81`).
- **Impacto** (*inferencia*): fallos de integración tardíos y skills reescritas.
- **Solución:** secuencia de §11. **Alternativa:** conservar el orden y añadir una prueba extremo a extremo mínima antes de F3.4.

### C-013 · Modelo de audio insuficiente
- **Actual:** roles `voice`, `music`, `sfx`, ganancia constante; sin fundidos, automatización, bucle, parámetros de *ducking* ni objetivo de sonoridad (rechazado). Solo WAV PCM a 48 kHz; el audio de un video no se representa. El *ducking* y −16 LUFS están fijados en texto para la prueba.
- **Solución:** pista `gameplay`, envolventes por puntos, reglas de *ducking* y sonoridad por perfil, comprobación de pico. **Alternativa:** premezcla externa registrada como una sola pista.
- **Depende de:** C-018. **Pruebas:** mezcla con solapes, recorte y sonoridad medidos.

### C-014 · Tiempos absolutos y subtítulos limitados
- **Actual:** pistas, marcas y subtítulos usan frames del máster. Un segmento no se solapa y debe caber en una única pista de voz (`validate.py:276-301`; F31-O2).
- **Evidencia:** alargar 30 frames la primera escena desplaza las siguientes y deja el audio en su sitio.
- **Impacto:** en un documental largo, cada edición obliga a recalcular todo lo posterior.
- **Solución:** anclaje a escena o a pista con desplazamiento relativo; exportación SRT o VTT; idioma. **Alternativa:** herramienta determinista que desplace tiempos y valide.
- **Pruebas:** insertar una escena y comprobar sincronía.

### C-015 · Sistema de diseño mínimo
- **Actual:** un único rectángulo `safeArea`, usado como caja de subtítulos (90–990 × 1200–1560); sin zonas por plataforma, sombras, bordes, radios ni transiciones. Equivalencia entre motores sin probar.
- **Solución:** separar zonas seguras de cajas de contenido, por perfil; añadir tokens solo cuando una pieza los use. **Alternativa:** extensiones por motor declaradas y excluidas de la equivalencia.
- **Depende de:** C-001. **Pruebas:** frames de referencia por motor.

### C-016 · Precisión y submuestreo sin criterios
- **Actual:** composición RGB y paso a `yuv420p` (plan, línea 38). No se fija profundidad de trabajo, difuminado, posición de croma ni filtro de submuestreo; la entrega se comprueba en colores sólidos (línea 70).
- **Impacto** (*inferencia*): bandas en degradados oscuros y bordes de color en texto fino.
- **Solución:** declarar formato efectivo del grafo, croma y difuminado, y parches de degradado y texto. **Alternativa:** trabajar en mayor profundidad solo si la medición lo pide.

### C-017 · Trabajador sin contrato ni frontera de confianza
- **Actual:** solicitudes «tipadas» sin esquema, estados, cancelación ni progreso definidos (líneas 41-43). Ejecutará código de composiciones escrito por agentes con los permisos del usuario; el sandbox del navegador no cubre el proceso de Node.
- **Solución:** contrato de §6-C12, directorio de trabajo acotado, sin red por defecto y ejecución solo de instantáneas revisadas. **Alternativa:** CLI manual con confirmación del productor.
- **Depende de:** A-004, A-012, B-005. **Pruebas:** cancelación, caída a mitad, reintento y límite de disco.

### C-018 · Ingesta sin definir
- **Actual:** la ingesta figura como paso (`VIDEO_PIPELINE.md:46`) sin contrato. No hay política para cadencia variable, 60 FPS a 30, color de la captura, conversión a 48 kHz ni proxies.
- **Impacto** (*inferencia*): desincronización y cambios de color en gameplay.
- **Solución:** informe de `ffprobe` por recurso y derivado normalizado con huella. **Alternativa:** exigir captura con parámetros fijos.

### C-019 · Sin trazabilidad guion–escena–fuente
- **Actual:** ningún contrato enlaza guion, storyboard, escena, fuentes ni recursos.
- **Impacto:** la revisión factual no puede recorrer una afirmación hasta su fuente.
- **Solución:** IDs de escena compartidos y tabla afirmación–fuente en `guiones/`. **Alternativa:** convención en la ficha de tarea (B-003).

### C-020 · Skills sin verificar y conjunto amplio
- **Actual:** diez skills previstas; ninguna instalada en el proyecto. Varias pueden implicar red o servicios (`ARCHITECTURE_V2.1.md:61`).
- **Solución:** instalar el mínimo de §13 tras revisar procedencia, licencia y scripts. **Alternativa:** documentos de referencia sin instalar nada.
- **Depende de:** C-011, autorización.

### C-021 · Licencias y voz sin matriz
- **Actual:** información dispersa; ver §14. La narración no tiene origen decidido; `Fish Speech` figura como adaptador futuro sujeto a licencia (`VIDEO_PIPELINE.md:66`).
- **Solución:** matriz por componente y uso, verificada por Gemini. **Alternativa:** voz grabada por una persona con consentimiento escrito.

### C-022 · Validación costosa con medios grandes
- **Actual:** se recalcula la huella de cada recurso en cada validación (`validate.py:97-106, 144-145`). Relacionado con A-018.
- **Impacto** (*inferencia*): esperas con gameplay de varios GB; sin medir.
- **Solución:** caché de huellas por tamaño y fecha para previsualización; verificación completa en la entrega.

### C-023 · Fixtures sin fuentes reales
**Informativo.** Las fuentes de motor y la tipografía son textos marcadores (`PHASE_3_1_IMPLEMENTATION_REPORT.md:36`). Documentado: los fixtures prueban el contrato, no el render.

### Complemento: comportamiento previsto, dependencias y pruebas

Completa las fichas anteriores. «Prueba N» remite a §12.

| ID | Comportamiento previsto | Dependencias | Pruebas necesarias |
| --- | --- | --- | --- |
| C-001 | Reels, shorts y videos largos | Decisión de formatos | Prueba 3 |
| C-002 | *Timeline* como contrato editorial compartido | C-007 | Plantilla con dos datos; pruebas 5 y 11 |
| C-003 | Composición por FFmpeg de capas y medios | C-002, C-004, C-018 | Prueba 9 y clip con parches |
| C-004 | Salida BT.709 limitada y verificada | C-005; verificación externa | Prueba 2 |
| C-005 | Protocolo congelado antes de medir | Autorización, B-005 | Prueba 1 |
| C-006 | Instantánea inmutable de herramientas, navegador y fuentes (plan, línea 31) | A-004, A-019 | Prueba 4 |
| C-007 | Clave con dependencias transitivas | C-006, A-004 | Prueba 5 |
| C-008 | Caso largo medido (plan, línea 79) | C-005, C-007 | Pruebas 10 y 11 |
| C-009 | Registro con derechos | B-005, B-014 | Prueba 14 |
| C-010 | Entorno verificado antes de cada banco (plan, línea 7) | Autorización de renders | Pruebas 4 y 8 |
| C-011 | Dos adaptadores independientes | Decisión del productor, ADR-13 | Prueba 7 |
| C-012 | Prueba de extremo a extremo en F3.7 | C-011, ADR-13 | Corte sintético de un reel tras F3.4a |
| C-013 | Mezcla PCM con voz, música y efectos | C-003, C-018 | Pruebas 8 y 10 |
| C-014 | Subtítulos y audio sobre el máster | C-002 (contratos v2) | Prueba 11 |
| C-015 | Tokens compartidos entre motores | C-001 | Prueba 7 |
| C-016 | Una sola conversión final con calidad de entrega | C-004 | Pruebas 2 y 8 |
| C-017 | Trabajador determinista separado | A-004, A-012, B-005 | Prueba 12 |
| C-018 | Registrar fuente, derivados y proxies | C-003, C-007 | Prueba 9 |
| C-019 | Revisión por escena y versión | B-003, B-006 | Seguir una afirmación desde el máster hasta su fuente |
| C-020 | Skills fijadas y probadas | C-011, C-017, autorización | Descubrimiento y uso en cada panel |
| C-021 | Licencias confirmadas antes de aprovisionar (plan, línea 20) | Verificación externa, productor | Matriz revisada sin celdas pendientes |
| C-022 | Verificación de huellas antes de componer | A-018 | Medir validación con un medio grande |
| C-023 | Composiciones y fuentes concretas en F3.3 | C-006 | Pruebas 4 y 7 |

## 10. Dependencias A/B

| Hallazgo previo | Afecta a | Momento |
| --- | --- | --- |
| A-004 Git | C-006, C-007 y todo código nuevo | Antes de F3.3 |
| A-008 artefactos | Verificación de intermedios y entregas | Antes de F3.4 |
| A-009 exclusión editorial | Piezas paralelas | Antes de producción |
| A-012 límites | Solicitudes de trabajo | Antes de F3.6 |
| A-016 validadores de ruta | Rutas compartidas entre MCP y contratos | Antes de F3.3 |
| A-018 operaciones bloqueantes | Registro de medios grandes | Antes de F3.4 |
| A-019 dependencias | Manifiestos de motores | Antes de F3.3 |
| B-003 ficha de tarea | Encargos audiovisuales | Antes de F3.3 |
| B-005 autorización | Renders y trabajador | Antes de F3.2a |
| B-006 y B-014 revisión y derechos | Guion y entrega | Antes de producción |

La verificación B de Gemini (17 confirmados y B-006 parcial, reportado) propone elevar `cancelled` y la lectura de hilos a P0; no cambia las puertas audiovisuales.

## 11. Revisión de fase 3

**Secuencia vigente (ADR-13):** F3.1 → F3.2a → F3.3 → F3.2b → F3.4 → F3.5 → F3.6 → F3.7.

**Secuencia recomendada** (cambia ADR-13; requiere decisión):

| Paso | Contenido | Aceptación |
| --- | --- | --- |
| F3.2a | Protocolo completado (C-005) y parches de color (C-004) | Mismas puertas v1 más las nuevas |
| F3.1b | Contratos v2: perfiles, `media`, parámetros, recorte, tiempos relativos, derechos, manifiesto | Fixtures vertical y horizontal |
| F3.3a | Revalidación (C-010) y un adaptador con navegador y fuentes fijados | Render repetible |
| F3.4a | Corte mínimo extremo a extremo: motor, video nativo, audio, subtítulos, color | Un reel sintético verificado |
| F3.3b y F3.2b | Segundo adaptador y banco cruzado, **solo si se justifica** | Plan actual |
| F3.4 | Compositor completo y segmentos | Caso largo |
| F3.6 | Trabajador como CLI con contrato | Cancelación y recuperación |
| F3.5 | Skills sobre interfaces ya estables | Descubrimiento y uso |
| F3.7 | Prueba de 450 frames y caso horizontal corto | Revisión cruzada |

Se conserva el benchmark sintético primero, su separación del cruzado y las puertas de fidelidad. Requisitos previos transversales: A-004 y B-005.

**Redundancias:** conjunto amplio de skills y comparación de intermedios entre motores si solo hay uno. **Criterios de aceptación a añadir:** repetibilidad por frame, valores de color, disco pico y recuperación.

## 12. Pruebas adicionales propuestas

No ejecutadas.

| N.º | Prueba | Puerta |
| --- | --- | --- |
| 1 | Parches y degradados por cada candidato con conversión explícita | F3.2a |
| 2 | Tres rutas de color hasta el MP4 con valores esperados | F3.2a / F3.4 |
| 3 | Fixtures 16:9 y 60 a 30 FPS | F3.3 |
| 4 | Dos renders idénticos comparados por frame, con acceso aleatorio | F3.3 |
| 5 | Invalidación de caché por importación, token, fuente y navegador | F3.3 |
| 6 | Alfa premultiplicado con bordes y sombras | F3.3 |
| 7 | Misma escena en ambos motores: poses, tipografía y color | F3.2b |
| 8 | Grafo completo: capas, dos transiciones, subtítulos, audio, color | F3.4 |
| 9 | Clip de captura con cadencia variable | F3.4 |
| 10 | Caso largo: disco, memoria, uniones y deriva | F3.4 |
| 11 | Editar una escena intermedia sin recalcular lo no afectado | F3.4 |
| 12 | Cancelación, caída, reintento y disco lleno | F3.6 |
| 13 | Subtítulos en español: glifos, líneas y zonas por plataforma | F3.7 |
| 14 | Entrega bloqueada con un recurso sin derechos aprobados | Producción |

## 13. Skills audiovisuales

Procedencia y licencia **no verificadas** en ningún caso. Ninguna está instalada en `.agents/skills/`.

| Skill | Origen previsto | Clasificación | Observación |
| --- | --- | --- | --- |
| `remotion-best-practices`, `-markup`, `-render` | Oficial Remotion | Necesaria (motor por defecto) | Agrupar; hay un plugin disponible en Claude cuya versión no se verificó |
| `remotion-captions` | Oficial Remotion | Necesaria | Solapa con el compositor de subtítulos |
| `remotion-license`, `-studio` | Oficial Remotion | Opcional | La primera exigida por el plan y no localizada antes |
| `hyperframes`, `hyperframes-cli` | Oficial HyperFrames | Solo con segundo motor | Copia en disco de Fase 0 (reportado) |
| `hyperframes-registry` | Oficial HyperFrames | Aplazar | Descargas de catálogo |
| `media-use` | Oficial HyperFrames | Aplazar | Posible red o servicios |
| `reverse-any-video`, `style-sampling` | Oficial HyperFrames | Aplazar | No localizadas; revisar uso de material ajeno |
| `audio-subtitles-qa` | Propia | **Necesaria** | Debe apoyarse en comprobaciones deterministas |
| `vertical-design-system` | Propia | Fusionar en guía de diseño por perfil | El nombre excluye horizontal |
| `hybrid-composer` | Propia | Necesaria como `composer`, solo planificación | El trabajo pesado es del trabajador, no de la skill |

No identifiqué skills comunitarias en el plan. Instalación futura: versión fijada, revisión de scripts y autorización.

## 14. Licencias y costes

| Componente | Lo que consta localmente | Pendiente de verificar (Gemini) |
| --- | --- | --- |
| Remotion | Gratis para individuo, empresa de hasta 3 empleados, sin ánimo de lucro o evaluación; si no, licencia de pago; cambios en 5.0 | Servicios a terceros, recuento efectivo, telemetría por ruta (`ARCHITECTURE_V2.1.md:63`) |
| HyperFrames | Apache-2.0 en el manifiesto | Dependencias, telemetría y funciones alojadas |
| GSAP | «Standard license» de GSAP en cabecera | **Términos completos**, uso comercial y en herramientas |
| FFmpeg | Compilación GPL v3 con `libx264` | Obligaciones si se redistribuye; patentes de H.264 y AAC |
| Chrome y Chromium | Chrome instalado | Términos de uso automatizado y de la versión fijada |
| Skills | Sin instalar | Origen y licencia de cada una |
| Fuentes | Ninguna elegida | Licencia de incrustación en video |
| Gameplay, música, imágenes | Ninguno incorporado | Política del titular del juego, música y monetización |
| Voz | Sin decidir | Modelo local, consentimiento y derechos de voz |

- **Uso personal, comercial y a terceros:** las condiciones cambian; confirmar la situación del productor antes de producir.
- **Claves, nube y suscripciones:** el flujo local previsto no exige claves de API ni nube para renderizar. Las descargas de paquetes, navegador, fuentes o modelos requieren autorización. No afirmo coste cero.

## 15. Simulación conceptual Arthur Morgan

Una escena documental hipotética: narración sobre un fragmento de gameplay, mapa animado, imágenes, música, SFX y subtítulos. No se escribe guion ni se produce.

| Componente | Responsable preferente | Herramienta propuesta | Motivo | Hoy |
| --- | --- | --- | --- | --- |
| Investigación y fuentes | Gemini | Documento con fuentes | Verificable | Posible |
| Guion | Claude | Documento con IDs de escena | Trazabilidad | Posible |
| Narración | Productor | Voz humana o modelo autorizado | Derechos | Sin decidir |
| Gameplay | Codex | **FFmpeg (video nativo)** | Evita el navegador | No representable |
| Imágenes | Codex | Remotion | Movimiento y rótulos | Sin adaptador |
| Mapa o línea de tiempo | Codex | Remotion | Datos y reutilización | Sin adaptador |
| Música y SFX | Productor y Codex | FFmpeg sobre PCM | Mezcla exacta | Sin envolventes |
| Subtítulos | Codex | Capa de Remotion y archivo separado | Estilo e interoperabilidad | Sin exportación |
| Composición y color | Codex | FFmpeg | Salida única | Sin compositor |
| Revisión factual, creativa y técnica | No autor | `review` y QA determinista | Independencia | Sin criterios completos |
| Aprobación y entrega | Productor | Manifiesto y derechos | Control | Manual |

| Aspecto | Un motor más FFmpeg | Híbrida con dos motores |
| --- | --- | --- |
| Continuidad visual | Un sistema de componentes | Hay que igualar fuentes, curvas y color |
| Edición parcial | Rehacer la capa afectada | Igual, con dos rutas que mantener |
| Reutilización y reels derivados | Misma plantilla con otro perfil (tras C-001 y C-002) | Doble adaptación |
| Calidad | Suficiente para lo descrito (juicio) | Ventaja solo si una técnica la exige |
| Revisión independiente | Una cadena | Comprobar además la frontera entre motores |

**Recomendación para esta escena:** Remotion para gráficos y subtítulos, FFmpeg para gameplay, mezcla y salida. Derivar un reel exige reencuadre y reanclaje de tiempos; no es un recorte automático. Intervención manual: aprobaciones de guion, recursos y entrega, y apertura de cada turno.

## 16. Recomendaciones priorizadas

| Orden | Recomendación | Hallazgos | Puerta |
| --- | --- | --- | --- |
| 1 | Completar y congelar el protocolo de F3.2a, incluidos parches de color | C-005, C-004 | F3.2a |
| 2 | Decidir formatos, motor por defecto y necesidad del segundo | C-001, C-011 | F3.3 |
| 3 | Definir contratos v2 sin alterar v1 | C-002, C-003, C-007, C-009, C-014 | F3.3 |
| 4 | Fijar navegador, fuentes, versiones y revalidar | C-006, C-010 | F3.3 |
| 5 | Corte extremo a extremo antes de ampliar | C-012 | F3.4 |
| 6 | Color, audio, precisión y segmentos | C-004, C-008, C-013, C-016 | F3.4 |
| 7 | Trabajador como CLI con contrato | C-017 | F3.6 |
| 8 | Skills mínimas sobre interfaces estables | C-020 | F3.5 |
| 9 | Ingesta, derechos, narrativa y licencias | C-009, C-018, C-019, C-021 | Producción |

## 17. Decisiones que requieren autorización

1. Formatos de las dos partes y de los derivados.
2. Arquitectura D y motor por defecto.
3. Cambiar la secuencia (ADR-13).
4. Contratos v2.
5. Objetivo de color y reproductores de referencia.
6. Ejecutar F3.2a y repetir los diagnósticos de motores.
7. Descargar un navegador fijado, fuentes y skills.
8. Origen de la voz y responsable de aprobar derechos.
9. Presupuesto de disco y respaldo de originales.
10. Consulta documental externa de licencias por Gemini.

## 18. Limitaciones

- Misma conversación que la preparación y los bloques A y B, contra lo pedido en el encargo; el auditor puede arrastrar conclusiones previas.
- Sin renders, benchmarks, suites ni reproducción visual o auditiva: color, alfa, calidad y rendimiento no están medidos.
- Sin consultas externas: capacidades de motores no comprobadas localmente, licencias y políticas quedan pendientes.
- Las comprobaciones en memoria usan esquemas y funciones puras; no validan archivos alterados en disco.
- Los dos informes de Haiku fueron parciales y uno superó en una llamada su presupuesto. Una contradicción señalada entre el inventario y el cierre de Fase 0 se resuelve a favor del cierre, que es posterior.
- No se inspeccionaron salidas de render, `.local/`, credenciales ni árboles de dependencias; solo manifiestos, licencia y cabeceras concretas.
- Algunos documentos se leyeron por rangos o a través de Haiku (§3).
- Costes, certezas y valoraciones comparativas son estimaciones.

## 19. Veredicto final

- **Arquitectura propuesta: REQUIERE CORRECCIONES.** La estructura es válida; hay que resolver formatos, montaje, video nativo, color, escalado y la obligación de dos motores.
- **Contratos F3.1: APROBADO CON LIMITACIONES.** Correctos para la prueba vertical; no sirven todavía para producción.
- **Preparación de F3.2a: APROBADO CON LIMITACIONES.** Puede iniciarse con autorización si antes se cierra C-005.
- **Composición híbrida: REQUIERE CORRECCIONES.** Diseñada, sin cadena validada ni objetivo de color.
- **Producción real: BLOQUEADO.** Faltan motores integrados, compositor, formatos, ingesta, derechos y validación.
- **Global: REQUIERE CORRECCIONES.**

Fin del bloque C. No se inició F3.2a, la fase 4 ni el bloque D, y no se aplicaron correcciones.
