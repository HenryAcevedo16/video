# Informe de implementación · F3.1

**Implementado y validado localmente. Revisión independiente pendiente.** F3.1 entrega contratos v1 y validación documental para los dos motores. La autorización alcanzó los contratos y las correcciones del plan. El productor decidirá el avance a F3.2a. [Plan vigente](PHASE_3_IMPLEMENTATION_PLAN.md) · [Correcciones](PHASE_3_CORRECTIONS_REPORT.md)

## Contratos

| Archivo | Responsabilidad |
| --- | --- |
| [timeline.schema.json](packages/contracts/timeline.schema.json) | Proyecto, revisión, lienzo, FPS racional, motores y escenas, base y capas, transiciones, recursos, audio, subtítulos y salida. La duración autoritativa es la de cada escena. La duración de su base, los inicios de montaje y el total de frames y muestras se derivan. Una transición explícita, incluso un corte, conecta cada par vecino. |
| [design.schema.json](packages/contracts/design.schema.json) | Paleta, tipografías por ID de recurso, tamaños, espaciado, safe area, estilos de subtítulos y duración y curvas de animación. Los motores consumen los mismos valores. |
| [captions.schema.json](packages/contracts/captions.schema.json) | Segmentos y palabras con límites globales semiabiertos, estilo y pista de voz fuente. El validador comprueba orden, contención y sincronía contractual con pista y ventana de subtítulos. |
| [manifest.schema.json](packages/contracts/manifest.schema.json) | Manifiesto v1 de referencia para salida PNG RGBA8. Incluye proyecto, revisión, escena/capa, motor, lienzo, FPS, alfa y color declarados, procedencia e índices de frame con rutas y SHA-256. |
| [validate.py](packages/contracts/validate.py) | Valida los esquemas Draft 2020-12 con `jsonschema 4.26.0` ya fijado en la `.venv`, y comprueba referencias, orden, colisiones, límites, archivos y salida de referencia. Devuelve un JSON derivado con intervalos de montaje, offsets, marcas y PCM por canal. |

### Recursos y color

Un registro de activos relaciona IDs con rutas relativas portables, SHA-256, tipo y metadatos. Las rutas usan `/` y admiten espacios y Unicode. Se rechazan absolutos, unidades, segmentos vacíos, navegación a padres, dispositivos de Windows, ADS y archivos cuya ruta resuelta sale de la raíz autorizada, incluso mediante junction. Los consumidores reutilizan el mismo ID y el validador detecta recursos duplicados por ruta resuelta o huella. El verificador abre archivos verificables bajo la raíz declarada. Esta validación documental no reemplaza la reserva editorial ni el aislamiento del sistema operativo.

El espacio de trabajo fija RGB sRGB de rango completo, primarias BT.709 y matriz RGB. La base es opaca y las capas declaran alfa recto, premultiplicado u opaco. PNG RGBA8 es la referencia inicial. El adaptador futuro deberá declarar color y alfa observados en su manifiesto. El compositor normalizará alfa y color a RGB recto antes de sobreponer y aplicará la conversión final explícita a BT.709 SDR limitado para H.264 `yuv420p`. El manifiesto valida índices, revisión, dimensiones de cabecera y huellas. La decodificación completa y la comprobación de parches y alfa efectivo quedan para los bloques de render y benchmark.

### Reloj de audio y subtítulos

Los intervalos de pista empiezan en frames enteros y recortan su PCM con `sourceInSample`. La longitud se deriva por diferencia de límites calculados desde el reloj absoluto con enteros. El validador confronta tasa, canales y cantidad de muestras con el WAV PCM real, rechaza pistas que exceden la fuente o el máster y deriva las marcas de audio a muestras. El máster usa 48 kHz estéreo. Las marcas 157 y 307 de la PoC se resuelven a 251.200 y 491.200 muestras. La detección medida de onset y pico se fija en el plan y queda para la PoC. El rango derivado está acotado a enteros portables de JSON.

## Uso y fixtures

```powershell
.\.venv\Scripts\python.exe -B packages/contracts/validate.py --root packages/contracts/fixtures benchmark-240.json
.\.venv\Scripts\python.exe -B packages/contracts/validate.py --root packages/contracts/fixtures poc-450.json
```

`--manifest` permite añadir la ruta relativa de un manifiesto PNG. El CLI devuelve código 2 y un motivo ante un contrato inválido. Las pruebas lo invocan por su entrada normal.

- [Banco de 240 frames](packages/contracts/fixtures/benchmark-240.json). Dos escenas, corte en 90 y capa en `[114,180)`. Deriva 8 s y 384.000 muestras por canal.
- [PoC de 450 frames](packages/contracts/fixtures/poc-450.json). Escenas de 165, 165 y 150 frames, solapamientos de 15, offsets de 5 y 10 s, capa `[315,435)` y subtítulos `[15,435)`. Deriva 15 s y 720.000 muestras por canal a 48 kHz.
- Ambos fixtures viven fuera de las producciones y comparten tokens, recursos identificados y una muestra WAV PCM sintética. Las referencias de entradas y fuente son marcadores de contrato. Para los renders futuros se necesitarán composiciones y fuentes concretas. Las variantes efectivas de alfa en ambos sentidos quedan programadas en F3.3.

## Inventario verificable

| Archivo | Bytes | SHA-256 |
| --- | ---: | --- |
| `packages/contracts/captions.schema.json` | 2056 | `440d1cc640c181ab340446d10a8c7abeae455961fd65681602fe895bff1003f8` |
| `packages/contracts/design.schema.json` | 4956 | `04bceecbce1e1113c8ff43faf8fcbbbdb3d10f461357f1eb0f4d529ea8f5e3b7` |
| `packages/contracts/fixtures/benchmark-240.json` | 3633 | `da3f90bd2b0bd7eac973a46ffcb069fc2f8ecf76c0c6035b4dd4e517a57c7b0d` |
| `packages/contracts/fixtures/design/tokens.json` | 776 | `6edbddd5f42f4a87bab59cb641f878ec8e7c3163e00db75db1b04dcdf3b4f5e5` |
| `packages/contracts/fixtures/poc-450.json` | 4789 | `6219e0b9a35335c43ba37e7bc3c7947fb332eb08d330d54b3a11dd2dc78b738c` |
| `packages/contracts/fixtures/recursos/Fuente síntetica.txt` | 71 | `79930a110b1c02d7c78449a5aa71929bef094f76396672c2870513f5a0814e85` |
| `packages/contracts/fixtures/recursos/HyperFrames escena ñ.txt` | 88 | `076ae6ffdf1e073fb8c2ca9cd9a154625ab6729387694b4714122a0e569b03b3` |
| `packages/contracts/fixtures/recursos/Pulso 48 kHz.wav` | 96044 | `0496f0330bd51eaac43007cd6c15a6bddadd508cf74be30b320d27932930f2ba` |
| `packages/contracts/fixtures/recursos/Remotion entrada.txt` | 85 | `782889af578057d153f6da55b03816dc55a9edb620b8324c8d4391d4f1730575` |
| `packages/contracts/fixtures/subtitulos/benchmark.json` | 413 | `df08f731bf5be5ef37e2419b43b04cd881d75b4ba518bb4f902ab4456e769bb5` |
| `packages/contracts/fixtures/subtitulos/poc.json` | 414 | `52b2c51c7c7616cf17909ec0d93c37ce0eaf7b9e0e51192de4aeaf50e606cc38` |
| `packages/contracts/manifest.schema.json` | 3154 | `9216b9cb1127a205e7ec11093a6c245f5f465a71e12dc2efea28ef1e9913b986` |
| `packages/contracts/timeline.schema.json` | 15200 | `51a1ef8a8463ee4db7e6c25469814444745a2f663f9292b0ea054591f31782ab` |
| `packages/contracts/validate.py` | 15862 | `fd0610149bf4814abb46c67c80b70320e46415fa5546ef2a60cd97c4f24f5d9d` |
| `tests/test_audiovisual_contracts.py` | 12320 | `8e09af43fa9f3ccd111e26521bf1cb5732272490e13d5581361719a707b50658` |

Las 20 pruebas de contratos y las 27 regresiones de colaboración finalizaron correctamente. F3.2a, motores, compositor, skills, trabajador y Fase 4 quedan fuera de la implementación de este turno. [Resultados](PHASE_3_1_TEST_RESULTS.md)
