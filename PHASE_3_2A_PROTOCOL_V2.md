# Protocolo v2 de medición · F3.2a

## 1. Estado

**BORRADOR, NO CONGELADO.** Este documento no autoriza ejecutar nada: ni benchmarks, ni renders, ni descargas, ni instalaciones.

Se congela solo con aprobación expresa del productor, registrando entonces su SHA-256 fuera de este archivo (lugar de registro: **por definir**). v1 exige fijar coordenadas, máscaras, patrones, comandos y criterios antes de la primera corrida ([plan, L99](PHASE_3_IMPLEMENTATION_PLAN.md#L99)). Por eso no debe congelarse mientras quede un «por definir» que afecte a la medición. Una vez congelado, cualquier cambio exige versión nueva, justificación previa y reejecución comparable ([plan, L114](PHASE_3_IMPLEMENTATION_PLAN.md#L114)).

| Marca | Significado |
| --- | --- |
| (sin marca) | Heredado de v1 o fijado por la fuente citada |
| **v2-nuevo** | No figura en v1. Procede de la auditoría C o de su verificación |
| **propuesta** | Redacción de este borrador sin fuente que la fije. Requiere aprobación |
| **por definir** | Falta el dato. No se rellena por suposición |

## 2. Relación con v1

- v1 queda intacto: [plan, §4 y §5](PHASE_3_IMPLEMENTATION_PLAN.md#L85).
- v2 hereda las tolerancias y los umbrales de imagen de v1, salvo lo marcado **v2-nuevo**.
- No hay resultados previos que reclasificar: F3.2a sigue pendiente ([lista, L11](PHASE_3_CHECKLIST.md#L11)).
- No se aplican en F3.2a las reglas de audio de v1 ([plan, L112](PHASE_3_IMPLEMENTATION_PLAN.md#L112)) ni sus causas de rechazo por sonido ([DEC-26](DECISIONS.md#L93)).
- La comprobación de 3 LSB sobre la entrega H.264 ([plan, L110](PHASE_3_IMPLEMENTATION_PLAN.md#L110)) queda fuera: los bancos de intermedios (F3.2a), entrega H.264 (F3.4) y comparación de motores (F3.2b) se mantienen separados ([verificación C, L136](GEMINI_AUDIT_BLOCK_C_VERIFICATION.md#L136)).
- El motivo de versionar v2 es E-004 ([handoff, L458-L462](HANDOFF_MAESTRO_CLAUDE.md#L458-L462)).

### Representación de comparación

Valores RGBA rectos en RGB sRGB de rango completo. Cada canal se convierte a 8 bits desde la profundidad efectiva con `floor(255 × valor normalizado + 0,5)`. La referencia PNG y las comparaciones sin pérdida usan la misma representación RGBA8. Se mide por frame y por parche y se guarda el peor resultado. Se compone sobre `#FFFFFF` y `#0A0A0A` con el mismo operador y la misma referencia. Las máscaras (interior sólido, alfa parcial, borde o degradado, transparencia total) salen del fixture, no del resultado de un candidato ([plan, L99](PHASE_3_IMPLEMENTATION_PLAN.md#L99)).

### Tolerancias heredadas de v1

Copia literal de [plan, L101-L108](PHASE_3_IMPLEMENTATION_PLAN.md#L101-L108).

| Puerta | PNG/FFV1 BGRA y cualquier perfil declarado sin pérdida RGB | Perfil con pérdida, incluido ProRes 4444 |
| --- | --- | --- |
| RGB, parches de interior sólido | Δ máx. R, G y B = 0 LSB por canal | Δ máx. 2 LSB por canal en parches con alfa mayor que cero |
| RGB, bordes y degradados | Δ máx. 0 LSB por canal | Δ máx. 6 LSB por canal con alfa mayor que cero |
| Alfa en parches 0 y 255 | Δ máx. 0 LSB | Δ máx. 0 LSB |
| Alfa parcial interior / borde | Δ máx. 0 / 0 LSB | Δ máx. 1 / 2 LSB |
| RGB del compuesto en ambos fondos | Δ máx. 0 LSB | Δ máx. 8 LSB por canal, MAE ≤ 1 LSB por canal, PSNR ≥ 38 dB y SSIM ≥ 0,99 por frame |
| RGB oculto con alfa 0 | Identidad por canal como parte del round-trip sin pérdida | Reportar la diferencia. La contribución sobre ambos fondos debe ser cero. |

PSNR con pico 255 y error cuadrático promediado en los tres canales. SSIM por canal sobre un ROI comprometido antes de medir; se reporta el mínimo. El ROI incluye el patrón transparente y evita diluir defectos en zonas uniformes ([plan, L110](PHASE_3_IMPLEMENTATION_PLAN.md#L110)). Implementación: filtros `ssim` y `psnr` de FFmpeg ([verificación C, L135](GEMINI_AUDIT_BLOCK_C_VERIFICATION.md#L135)). Ventanas, parámetros y coordenadas del ROI: **por definir**.

### Criterios añadidos (v2-nuevo)

Se aplican además de la tabla anterior; no sustituyen ninguna de sus puertas.

| Medida | Criterio | Fuente |
| --- | --- | --- |
| **v2-nuevo** · Degradado de 256 niveles | Sin pérdida: se conservan los 256 niveles. Con pérdida: registrar niveles distintos y salto máximo; rechazo si el salto supera 2 LSB. Fórmula exacta del salto máximo: **por definir** | [auditoría C, L181](CLAUDE_AUDIT_BLOCK_C.md#L181) |
| **v2-nuevo** · Despremultiplicado por bandas de alfa (1–15, 16–63, 64–254) | Registrar el error máximo de cada banda. Umbral: **por definir**, se fija con el fixture antes de congelar | [auditoría C, L182](CLAUDE_AUDIT_BLOCK_C.md#L182) · [verificación C, L134](GEMINI_AUDIT_BLOCK_C_VERIFICATION.md#L134) |

## 3. Banco

| Parámetro | Valor |
| --- | --- |
| Frames | 240, índices 0–239 |
| Duración | 8 s |
| Lienzo | 1080×1920 |
| Cadencia | 30/1 CFR |
| Corte | Frame 90 (escena de 90 frames seguida de escena de 150) |
| Audio | **Fuera de F3.2a** ([DEC-26](DECISIONS.md#L93)) |

Fuentes: [informe F3.1, L34](PHASE_3_1_IMPLEMENTATION_REPORT.md#L34) · [benchmark-240.json](packages/contracts/fixtures/benchmark-240.json) · [handoff, L703](HANDOFF_MAESTRO_CLAUDE.md#L703).

**Audio.** El fixture declara audio (384.000 muestras por canal, una pista de voz de 20 frames y `marks: []`), pero F3.2a no lo genera ni lo mide. **Prohibido reutilizar las marcas 251200 y 491200** de la prueba de 450 frames; la segunda ni siquiera cabe en este banco ([handoff, L460](HANDOFF_MAESTRO_CLAUDE.md#L460)).

**Fuente de imagen.** `benchmark-240.json` es un contrato: sus recursos son marcadores y no contiene imágenes ([informe F3.1, L36](PHASE_3_1_IMPLEMENTATION_REPORT.md#L36)). La fuente sintética y la referencia RGBA con parches todavía no existen. Generador, versión, ubicación, huellas y qué cambia visualmente en el frame 90: **por definir**. **Propuesta:** generar la fuente aparte del *timeline* y tomar de este solo reloj, duración y corte, porque sus escenas base son opacas ([validate.py, L174-L179](packages/contracts/validate.py#L174-L179)) y los parches necesitan alfa parcial.

### Nota F31-O1: FFV1 y ProRes 4444 sin cambiar contratos v1

El manifiesto v1 solo representa PNG: fija `png-rgba` y `rgba` ([manifest.schema.json, L68-L73](packages/contracts/manifest.schema.json#L68-L73); [F31-O1](GEMINI_PHASE_3_1_AUDIT.md#L49)). Además exige un motor `remotion` o `hyperframes` ([L26-L31](packages/contracts/manifest.schema.json#L26-L31)), se vincula a una capa con su mismo número de frames y comprueba cabeceras PNG RGBA de 8 bits ([validate.py, L304-L337](packages/contracts/validate.py#L304-L337)). Se compara así (**propuesta**):

1. Referencia: secuencia PNG RGBA8 de 240 frames.
2. Cada candidato se codifica desde la referencia y se decodifica de nuevo a RGBA recto, convertido a 8 bits con la regla del §2.
3. Se compara por índice de frame cada resultado decodificado con la referencia.
4. Contenedor, códec, formato de píxel, matriz, rango, comandos y SHA-256 del intermedio y de los frames decodificados van en un registro propio del banco, fuera de los contratos v1. Formato del registro: **por definir**.
5. No se emite manifiesto v1 para la fuente sintética: obligaría a declarar un motor que no la produjo. Si el productor lo quiere, cómo hacerlo queda **por definir**.

Ampliar el manifiesto pertenece a los contratos v2 (F3.1b) y queda fuera.

## 4. Parches y color

### Contenido de la fuente

Parches deterministas con valores esperados declarados antes de medir.

| Contenido | Origen |
| --- | --- |
| Marca única y visible por índice de frame | v1 ([plan, L87](PHASE_3_IMPLEMENTATION_PLAN.md#L87)) |
| Alfa 0, parcial y 1; bordes sobre fondos claros y oscuros | v1 ([plan, L87](PHASE_3_IMPLEMENTATION_PLAN.md#L87)) |
| **v2-nuevo** · Parches sólidos neutros y saturados | [verificación C, L133](GEMINI_AUDIT_BLOCK_C_VERIFICATION.md#L133) |
| **v2-nuevo** · Degradado de 256 niveles, bordes de 1 px y sombras suaves | [verificación C, L133](GEMINI_AUDIT_BLOCK_C_VERIFICATION.md#L133) · [auditoría C, L364](CLAUDE_AUDIT_BLOCK_C.md#L364) |
| **v2-nuevo** · RGB no nulo oculto bajo alfa 0 | [verificación C, L133](GEMINI_AUDIT_BLOCK_C_VERIFICATION.md#L133) |
| **v2-nuevo** · Regiones de alfa 1–15, 16–63 y 64–254 | [verificación C, L134](GEMINI_AUDIT_BLOCK_C_VERIFICATION.md#L134) |

Coordenadas, valores RGBA de cada parche y máscaras: **por definir**.

### Valores esperados y escalas

En F3.2a no se transforma la transferencia, así que el valor esperado de cada parche es el de la referencia RGBA8, con las tolerancias del §2 (**propuesta**, derivada de DEC-21).

Referencia para no confundir escalas. **No se aplica en F3.2a.** Fuentes: [auditoría C, L355](CLAUDE_AUDIT_BLOCK_C.md#L355) · [handoff, L704](HANDOFF_MAESTRO_CLAUDE.md#L704).

| Código sRGB (RGB completo 0–255) | Curva de cámara BT.709 (RGB completo 0–255) | Curva de cámara BT.709 (Y legal 16–235) | Gamma inversa 2,4 (RGB completo 0–255) | Gamma inversa 2,4 (Y legal) |
| ---: | ---: | ---: | ---: | --- |
| 32 | 17 | 30,23 | 44 | por definir |
| 128 | 115 | 115,05 | 135 | por definir |

Los códigos RGB 0–255 y los valores Y 16–235 son escalas distintas y no se comparan entre sí.

### Reglas de color

- **No transformar hasta medir parches en los reproductores objetivo** ([DEC-21](DECISIONS.md#L92)). Etiquetar y transformar son operaciones distintas ([handoff, L705](HANDOFF_MAESTRO_CLAUDE.md#L705)).
- Reproductores objetivo y pantalla de referencia (sRGB o BT.1886): **por definir**.
- ProRes 4444: matriz, rango y filtros declarados de forma explícita en ida y vuelta; un valor distinto del declarado es rechazo ([auditoría C, L180](CLAUDE_AUDIT_BLOCK_C.md#L180); v1 ya rechaza la declaración de color que no coincide, [plan, L114](PHASE_3_IMPLEMENTATION_PLAN.md#L114)). Valores de matriz y rango: **por definir**. **Propuesta:** esa conversión RGB↔YUV propia del códec no cuenta como transformación de transferencia bajo DEC-21; confirmar.

### Alfa

- Convertir alfa premultiplicado a recto antes de componer.
- Mezcla en sRGB, no lineal, documentada.
- Medir el error en alfa 1–15 (y en las demás bandas del §2).
- RGB oculto con alfa 0: identidad en perfiles sin pérdida; en perfiles con pérdida se reporta la diferencia y su contribución sobre ambos fondos debe ser cero.
- Fuentes: [handoff, L706](HANDOFF_MAESTRO_CLAUDE.md#L706) · [plan, L108](PHASE_3_IMPLEMENTATION_PLAN.md#L108).
- Variante de entrada premultiplicada para medir el despremultiplicado, y cómo se genera: **por definir**.

## 5. Medición

### Candidatos

| Candidato | Configuración | Papel |
| --- | --- | --- |
| PNG RGBA8 | Secuencia indexada con hash por frame | Referencia diagnóstica y candidato |
| FFV1 en MKV | `bgra` | Sin pérdida |
| ProRes 4444 en MOV | `prores_ks`, `yuva444p10le` o el formato efectivo acreditado | Con pérdida |

Fuentes: [plan, L89-L93](PHASE_3_IMPLEMENTATION_PLAN.md#L89-L93) · [verificación C, L130-L131](GEMINI_AUDIT_BLOCK_C_VERIFICATION.md#L130-L131). **Propuesta:** dejar fuera de este banco el control RGBA sin compresión (opcional en v1), UtVideo y VP9.

### Procedimiento

1. Congelar códigos, fuentes, versiones, referencia, comandos, parámetros y tolerancias ([plan, L118](PHASE_3_IMPLEMENTATION_PLAN.md#L118)). Comandos: **por definir**.
2. Una ejecución de calentamiento y **al menos tres corridas medidas** por candidato, en la misma máquina y volumen, con entradas idénticas ([plan, L119](PHASE_3_IMPLEMENTATION_PLAN.md#L119)).
3. Reportar **mediana**, dispersión, fallos y tiempos de preparación. Anotar estado de caché y carga de fondo.
4. Comprobar decodificación completa, recuento, índices 0–239, PTS y cadencia ([plan, L120](PHASE_3_IMPLEMENTATION_PLAN.md#L120)).
5. Repetición en 450 frames y en un caso más largo, que v1 pide para candidatos viables ([plan, L119](PHASE_3_IMPLEMENTATION_PLAN.md#L119)): si corresponde a F3.2a, **por definir**. Este borrador solo cubre 240.

### Registro obligatorio

| Dato | Detalle |
| --- | --- |
| Comandos | Línea exacta con argumentos |
| Versiones | Las efectivas de FFmpeg y ffprobe; Fase 0 verificó 9.0.2 y se registra de nuevo antes del banco ([plan, L7](PHASE_3_IMPLEMENTATION_PLAN.md#L7)) |
| Hardware | CPU, memoria, volumen y disco usados |
| Hilos | Valor efectivo por comando |
| Tiempo | Segundos y frames/s por etapa: codificación, escritura, lectura y decodificación, conversión, composición |
| Tamaño | Bytes en disco, número de archivos y volumen leído y escrito |
| RAM | Pico solo si la medición es fiable; si no, anotar «no fiable» |
| CPU y GPU | CPU; GPU solo con contadores fiables ([plan, L121](PHASE_3_IMPLEMENTATION_PLAN.md#L121)) |

## 6. Aceptación, rechazo, evidencia y límites

### Aceptación de un perfil (todo debe cumplirse)

- 240 frames decodificados, índices 0–239, sin duplicados ni huecos, cadencia 30/1.
- Declaración de color coherente con parches y etiquetas.
- Todas las tolerancias del §2 por frame, parche, canal y compuesto, incluido el degradado (**v2-nuevo**).
- Alfa conservado y contribución nula del RGB oculto.
- Perfiles sin pérdida RGB: igualdad de bytes bajo el mismo perfil ([plan, L120](PHASE_3_IMPLEMENTATION_PLAN.md#L120)). **Propuesta:** comprobarla sobre los frames decodificados a RGBA8.
- Error por banda de alfa registrado (**v2-nuevo**); su umbral está por definir.
- Sin halos reproducibles.
- Calentamiento y al menos tres corridas completas.

### Rechazo (basta uno)

- Falta un frame, hay duplicados temporales o cambia el orden o la cadencia.
- Falla la decodificación en la ruta requerida.
- La declaración de color no coincide con parches y etiquetas.
- Se pierde alfa o se supera una tolerancia.
- **v2-nuevo:** un perfil sin pérdida no conserva los 256 niveles, o uno con pérdida supera un salto de 2 LSB.
- Halos reproducibles.

Fuente de las reglas heredadas: [plan, L114](PHASE_3_IMPLEMENTATION_PLAN.md#L114).

### Inconcluso y recomendación

Metadatos insuficientes o perfil sin verificar: resultado **inconcluso** y aprobación bloqueada ([plan, L114](PHASE_3_IMPLEMENTATION_PLAN.md#L114)). Un fallo de alfa, color o disponibilidad bloquea el perfil aunque sea más rápido ([plan, L121](PHASE_3_IMPLEMENTATION_PLAN.md#L121)). Solo se recomienda un formato con evidencia de fidelidad y una mejora operativa medible; si no, PNG RGBA sigue como referencia. La decisión es posterior al banco y a la revisión ([plan, L122](PHASE_3_IMPLEMENTATION_PLAN.md#L122)).

### Evidencia a conservar

- Como mínimo: comando, versiones, huellas y resultado; en pruebas de nivel E, también cliente y modelo ([V2, L746](CLAUDE_AUDIT_BLOCK_E_V2.md#L746)).
- **L4: conservar entregas e intentos**, incluidos los fallidos, interrumpidos e inconclusos ([V2, L746](CLAUDE_AUDIT_BLOCK_E_V2.md#L746)).
- La fila AV1 indica «Descartar intentos» como reversión ([V2, L707](CLAUDE_AUDIT_BLOCK_E_V2.md#L707)). **Propuesta:** descartar significa excluirlos de la decisión, nunca borrarlos.
- Ubicación de la evidencia: **por definir**.

### Condición de parada (propuesta)

Detener la ejecución, conservar lo obtenido e informar si:

- cambia la huella de una entrada congelada, o alguien pide ajustar un umbral tras ver resultados;
- hace falta un dato «por definir»;
- hace falta una descarga, instalación, motor o material de producción;
- el espacio libre no alcanza lo exigido en §7;
- se completan las corridas previstas: no se añaden candidatos ni repeticiones.

Tope de tiempo y de intentos: **por definir**.

### Límites

Sin motores (Remotion, HyperFrames, Chrome). Sin descargas ni instalaciones. Sin producción ni material de Arthur Morgan. Sin audio. Sin cambios en contratos v1 ni en el servidor MCP. Sin entrega H.264 (F3.4) ni benchmark cruzado (F3.2b). Alcance previsto de AV1: `scripts/qa/` y un fixture versionado ([V2, L707](CLAUDE_AUDIT_BLOCK_E_V2.md#L707)).

## 7. Requisitos previos de ejecución

Cumplirlos **no autoriza** ejecutar.

| Requisito | Condición | Fuente |
| --- | --- | --- |
| W01 cerrado | Git local y respaldo externo verificado, con restauración de prueba íntegra y P-00 superada | [V2, L661](CLAUDE_AUDIT_BLOCK_E_V2.md#L661) |
| RT1 cerrado | Matriz de autorización publicada y revisada por quien no la escribió | [V2, L663](CLAUDE_AUDIT_BLOCK_E_V2.md#L663) |
| Autorización propia | Del productor, para F3.2a, con DEC-29 (por etapa) y DEC-26 | [DEC-29](DECISIONS.md#L53) · [DEC-26](DECISIONS.md#L93) |
| Protocolo congelado | Aprobación expresa y SHA-256 registrado | §1 |
| Material congelado | Fuente sintética, referencia, máscaras, comandos y huellas | [plan, L118](PHASE_3_IMPLEMENTATION_PLAN.md#L118) |
| Espacio en disco | Libre medido y necesario estimado, verificados antes de ejecutar. Cifra exigida: **por definir** | — |
| Ejecutor y revisor | Distintos. Responsable previsto de AV1: Codex o Gemini | [V2, L499](CLAUDE_AUDIT_BLOCK_E_V2.md#L499) · [V2, L707](CLAUDE_AUDIT_BLOCK_E_V2.md#L707) |

Dato teórico, no es el requisito de espacio: 240 frames RGBA de 8 bits sin compresión ocupan 1.990.656.000 bytes antes de cabeceras ([plan, L94](PHASE_3_IMPLEMENTATION_PLAN.md#L94)).

## 8. Pruebas asociadas

Ninguna ejecutada. Nivel: I, integración temporal; E, aceptación editorial.

| Prueba | Nivel · responsable | Resultado esperado | Evidencia propia | Limpieza | Fuente |
| --- | --- | --- | --- | --- | --- |
| P-26 · Protocolo v2 de F3.2a | I · Codex o Gemini | Protocolo v2 y alcance de audio congelados antes; sin marcas de la prueba de 450 frames; rechazos aplicados | Huellas y métricas | L4 | [handoff, L918](HANDOFF_MAESTRO_CLAUDE.md#L918) |
| P-27 · Parches por tres rutas | I, E · Gemini y productor | Valores esperados en los reproductores objetivo | Mediciones y visión | L4 | [handoff, L919](HANDOFF_MAESTRO_CLAUDE.md#L919) |

**Propuesta para P-26:** demostrar el rechazo con casos negativos sintéticos (por ejemplo, un frame ausente y un canal fuera de tolerancia).

**Alcance de P-27.** Las tres rutas son motor, compositor y una alternativa sin cambio de código con etiquetado ([auditoría C, L357](CLAUDE_AUDIT_BLOCK_C.md#L357)). La ruta de motor no puede ejecutarse en F3.2a, que excluye motores; C-004 reparte la prueba entre «F3.2a parches» y F3.4 ([handoff, L376](HANDOFF_MAESTRO_CLAUDE.md#L376)). Qué rutas se ejecutan en F3.2a: **por definir**. **Propuesta:** no declarar P-27 superada solo con F3.2a.

## Pendiente antes de congelar

1. Fuente sintética: generador, versión, ubicación, huellas y cambio en el corte.
2. Coordenadas, valores RGBA, máscaras, ROI y parámetros de SSIM y PSNR.
3. Fórmula del salto máximo y umbrales por banda de alfa.
4. Entrada premultiplicada de prueba.
5. Matriz y rango de ProRes y relación de esa conversión con DEC-21.
6. Reproductores objetivo, pantalla de referencia y rutas de P-27 en F3.2a.
7. Comandos exactos y formato del registro del banco.
8. Repetición en 450 frames o más.
9. Ubicación de la evidencia, topes de tiempo e intentos y espacio en disco exigido.
10. Lugar donde se registra el SHA-256 al congelar.
11. Aprobar o descartar cada punto marcado como **propuesta**.
