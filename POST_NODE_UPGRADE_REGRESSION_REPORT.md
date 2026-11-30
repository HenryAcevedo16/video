# Validación de regresión tras la actualización de Node.js

**29 de noviembre de 2026 · Santo Domingo · Windows · E:\proyectos\redes**

**Veredicto: aprobada para el alcance comprobado.** Pasaron **47/47 pruebas**, incluidas las 27 de colaboración MCP y las 20 de contratos audiovisuales F3.1. Los CLI locales de Remotion e HyperFrames respondieron bajo Node 24.22.3. Chrome abrió por Puppeteer y GSAP ejecutó una operación en una página vacía. La ejecución audiovisual de los motores queda pendiente de validación posterior a la actualización.

## Versiones y rutas efectivas

La línea base combina el [inventario inicial](ENVIRONMENT_REPORT.md), el [cierre de Fase 0](PHASE_0_FINAL_REPORT.md) y el [diagnóstico de Gemini](GEMINI_PHASE_0_REPORT.md). Para cada componente se usa la evidencia más específica disponible. Las rutas de Node, npm, Git y FFmpeg/FFprobe corresponden a la resolución actual. El inventario escrito de Fase 0 registra sus versiones, pero no publica esas rutas completas.

| Componente | Fase 0 | Medición actual y ruta efectiva |
| --- | --- | --- |
| Node.js | 24.14.0 | **24.22.3** en `C:\Program Files\nodejs\node.exe`, confirmado por `process.execPath`. |
| npm | 11.11.0 | **11.11.0**. PowerShell resuelve `C:\Users\emil-\AppData\Roaming\npm\npm.ps1` y `npm.cmd` resuelve al directorio Roaming. `C:\Program Files\nodejs\npm.cmd` también devuelve 11.11.0 al invocarlo por ruta absoluta. |
| Python de consola | 3.14.3. El alias de WindowsApps aparecía primero. | **3.14.3**. `Get-Command` devuelve `C:\Users\emil-\AppData\Local\Microsoft\WindowsApps\python.exe` primero y el proceso declara `C:\Users\emil-\AppData\Local\Python\pythoncore-3.14-64\python.exe`. |
| uv | 0.11.28 en `C:\Users\emil-\.local\bin\uv.exe` según Gemini. El cierre de Codex registró 0.12.11 en su consola. | **0.11.28** en `C:\Users\emil-\.local\bin\uv.exe`. Coincide con el inventario de Gemini. `.venv/pyvenv.cfg` registra **0.12.11** como versión de creación. |
| Entorno virtual | CPython 3.13.14, SQLite 3.53.1 y SDK MCP 1.30.0. | **CPython 3.13.14**, **SQLite 3.53.1**, **mcp 1.30.0**, **jsonschema 4.26.0**. Intérprete `E:\proyectos\redes\.venv\Scripts\python.exe`, con Python base en `C:\Users\emil-\AppData\Roaming\uv\python\cpython-3.13.14-windows-x86_64-none`. El identificador de SQLite coincide con Fase 0 (`2026-05-05 10:34:17 c88b2201…`). La versión de jsonschema coincide con F3.1. |
| Git | 2.56.0.windows.4. `git rev-parse` devolvía `not a git repository`. | **2.56.0.windows.4**, `C:\Program Files\Git\cmd\git.exe`. Esta carpeta sigue sin metadatos Git y devuelve el mismo diagnóstico. |
| FFmpeg y FFprobe | 9.0.2-full_build-www.gyan.dev en ambos. | **9.0.2-full_build-www.gyan.dev**. `ffmpeg.exe` y `ffprobe.exe` en `C:\Users\emil-\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin`. |
| Chrome | 158.0.8127.37 en `C:\Program Files\Google\Chrome\Application\chrome.exe`. | **158.0.8127.37**, misma ruta. Coinciden los metadatos del ejecutable y la versión devuelta por DevTools. |
| Puppeteer | `puppeteer-core` 25.19.0, dependencia local de HyperFrames. | **25.19.0** en `phase0-downloads/hyperframes/node_modules/puppeteer-core`. El módulo cargó y abrió Chrome headless mediante `pipe: true`. |
| Remotion | `remotion` y `@remotion/cli` 4.0.547. React y React DOM 19.2.3. | **4.0.547** para Remotion y CLI. **19.2.3** para React y React DOM. Los paquetes resuelven desde `scripts/phase0-remotion/node_modules` y su CLI local `.bin/remotion.cmd versions` informó que todas las versiones de Remotion coinciden. |
| HyperFrames | 0.9.104 instalado en `phase0-downloads/hyperframes`. | **0.9.104**. El manifiesto y el CLI `phase0-downloads/hyperframes/node_modules/hyperframes/bin/hyperframes.mjs` coinciden. |
| GSAP | 3.15.0, distribuido con HyperFrames. | **3.15.0** en `phase0-downloads/hyperframes/node_modules/hyperframes/dist/vendor/npm/gsap@3.15.0/dist/gsap.min.js`. Chrome cargó ese archivo local y `gsap.set` cambió una propiedad de 0 a 42 en `about:blank`. |

Las rutas relativas se resuelven desde `E:\proyectos\redes`. El inventario de FFmpeg confirmó los encoders PNG, H.264/libx264, AAC, PCM s16le, ProRes, FFV1 y VP9, y los filtros `overlay`, `xfade`, `concat`, `zscale`, `ass`, `loudnorm`, `ebur128`, `acrossfade`, `sidechaincompress` y `alphaextract`.

## Pruebas de regresión

| Suite | Resultado |
| --- | ---: |
| MCP de colaboración · `test_collaboration` | 10/10 |
| MCP de colaboración · `test_phase1_audit` | 17/17 |
| Contratos y validadores F3.1 · `test_audiovisual_contracts` | 20/20 |
| **Total** | **47/47 en 23,471 s. Código de salida 0.** |

El descubrimiento ejecutó los 47 casos, sin omisiones. El MCP de prueba usó bases SQLite bajo raíces temporales, también en los procesos hijos iniciados por stdio. Las pruebas cubrieron migraciones, recepción Unicode, reservas concurrentes, recuperación de procesos, copias y restauración, además de junctions y contención de rutas. Las llamadas al MCP activo consultaron el resumen y el historial sin enviar IDs de acuse. La suite no usó la base de producción.

F3.1 copió los fixtures a directorios temporales y ejercitó el validador en su entrada CLI, incluidas rutas con Unicode, recursos ausentes o alterados, errores de JSON y escapes por junction. Pasaron las comprobaciones del banco de **240 frames** y del PoC de **450 frames**, así como las validaciones de subtítulos, tokens y manifiestos con muestras sintéticas. [Pruebas de referencia de F3.1](PHASE_3_1_TEST_RESULTS.md)

## Integridad del proyecto y Hermes

- **MCP activo.** `collaboration.get_project_digest` devolvió el actor `codex` y `read_inbox` devolvió historial. El MCP de diagnóstico de Fase 0 devolvió `áñ€🎬` con el mismo actor. El panel de Gemini no se abrió en esta sesión. Las pruebas stdio sí ejercitaron ambos actores en el servidor aislado.
- **Contratos y validadores.** Se localizaron los esquemas de timeline, manifiesto, diseño y subtítulos, los fixtures y `packages/contracts/validate.py`. Su funcionamiento se comprobó con los 20 casos de F3.1.
- **Skills compartidas.** Se localizaron ocho carpetas con `SKILL.md` y cabecera `name` concordante. Las ocho figuran en el catálogo activo de Codex, incluida `phase0-test`. El descubrimiento en Gemini conserva la evidencia histórica de aceptación.
- **Producción.** Se verificaron `videos/arthur-morgan/PROJECT.md`, la biblioteca `recursos/{audios,imagenes,videos}`, `guiones`, `investigacion`, `miniaturas`, `reels` y `videos-largos/{parte-1,parte-2}`.
- **Hermes y Node anterior.** No se encontraron entradas de Hermes en los PATH de proceso, usuario o máquina. Tampoco se resolvieron `hermes` ni `hermes-agent`, ni aparecieron procesos Hermes, entradas de desinstalación en las claves consultadas, variables coincidentes o archivos en las ubicaciones habituales inspeccionadas. La búsqueda de `hermes`, `22.23.2` y `24.14.0` en configuración y código del proyecto no encontró referencias funcionales. Las menciones observadas en `CLAUDE_CONTEXT_OPTIMIZATION.md` y `CLAUDE_PROJECT_CONTEXT.md` documentan el incidente anterior del Node 22.23.2 de Hermes. Los informes de Fase 0 y las revisiones conservan menciones históricas a Node 24.14.0. Los PATH de usuario y máquina contienen variantes de `C:\Program Files\nodejs` con y sin barra final, que apuntan a la misma instalación.

## Comandos y sondas ejecutados

Desde `E:\proyectos\redes`, en PowerShell:

```powershell
Get-Command node,npm.cmd,npm,python,uv,git,ffmpeg,ffprobe -All
node --version
node -p process.execPath
npm --version
npm.cmd --version
& 'C:\Program Files\nodejs\npm.cmd' --version
python --version
python -B -c 'import sys; print(sys.executable)'
uv --version
Get-Content .venv/pyvenv.cfg
git --version
git status --short
git rev-parse --show-toplevel
ffmpeg -version
ffprobe -version
ffmpeg -hide_banner -encoders
ffmpeg -hide_banner -filters
(Get-Item "$env:ProgramFiles\Google\Chrome\Application\chrome.exe").VersionInfo
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
Push-Location scripts/phase0-remotion
.\node_modules\.bin\remotion.cmd versions
Pop-Location
$env:HYPERFRAMES_NO_TELEMETRY='1'
node .\phase0-downloads\hyperframes\node_modules\hyperframes\bin\hyperframes.mjs --version
```

- `[Environment]::GetEnvironmentVariable('Path', $scope)` para `Process`, `User` y `Machine`, junto con `Get-Command hermes,hermes-agent -All`, `Get-Process -Name '*hermes*'`, `Get-ItemProperty` en las tres vistas de desinstalación de HKCU/HKLM consultadas y `Test-Path` sobre las ubicaciones candidatas. Se buscaron coincidencias con `rg` en fuentes y configuración, excluyendo dependencias de terceros, cachés y medios.
- Con `.\.venv\Scripts\python.exe -B -` se consultaron `sys.executable`, `sys.base_prefix`, `sqlite_source_id()` en SQLite en memoria y los metadatos de `mcp` y `jsonschema`. `Get-ChildItem` y `rg --files` confirmaron la estructura y los archivos de skills.
- Con `node -` se resolvieron los manifiestos instalados desde cada módulo local con `createRequire`. El mismo script lanzó Chrome con `puppeteer.launch({ executablePath: chrome, pipe: true, headless: true, timeout: 20000 })`, cargó GSAP por ruta con `page.addScriptTag`, evaluó la operación y cerró el navegador. La sonda devolvió código 0.
- Se probó primero `remotion.cmd --version`. El CLI imprimió 4.0.547 y la ayuda general con código 1. El subcomando `versions` que enumera el propio CLI, ejecutado en el directorio del paquete, validó las dependencias con código 0.
- La primera consulta de metadatos Python con `-c` perdió las comillas al pasar por Windows PowerShell. Se repitió mediante entrada estándar y devolvió las versiones esperadas.
- Se invocaron `collaboration.get_project_digest`, `collaboration.read_inbox(unread_only=false)` y `phase0.phase0_echo`. El arranque del ejecutor de comandos dentro del sandbox falló con `setup refresh had errors` incluso para `Get-Location`. Las lecturas y sondas se ejecutaron fuera de ese sandbox con autorización. Este error del ejecutor no se reprodujo al iniciar los componentes bajo prueba fuera del sandbox.

## Regresiones detectadas y riesgos pendientes

| Hallazgo | Evaluación y seguimiento propuesto |
| --- | --- |
| Pruebas y dependencias comprobadas | No se observó una regresión funcional en los componentes ejercitados. |
| Dos versiones históricas de uv | La consola actual coincide con la ruta y versión que vio Gemini. El `pyvenv.cfg` coincide con la versión del cierre de Codex. La diferencia entre consolas es compatible con distinta resolución del ejecutable en Fase 0. Si se vuelve a recrear `.venv`, registrar primero la ruta y la versión exactas de uv para reproducir el procedimiento. |
| Arranque del sandbox de terminal | El error ocurrió antes de iniciar PowerShell. La causa raíz queda sin determinar. Si persiste en otro turno, revisar el estado del ejecutor aislado con una llamada mínima antes de atribuirlo a Node o a los motores. |
| Sesiones abiertas antes de la actualización | La medición verifica la consola utilizada y los PATH persistentes. Otras sesiones abiertas pueden conservar una instantánea anterior del entorno. Si alguna vuelve a resolver otra ruta, comprobar su `process.execPath` en una sesión nueva. |
| Ejecución audiovisual posterior a la actualización | Quedan pendientes la ejecución de los fixtures de Remotion y HyperFrames y la verificación de salida con FFmpeg/FFprobe, incluidas captura, alfa, BT.709, cadencia, audio y rendimiento cuando corresponda. El antecedente de Fase 0 son renders aprobados con el Node anterior. Esta verificación llegó hasta CLI, dependencias y control de Chrome en una página vacía. Cualquier repetición de los renders queda para un turno autorizado por el productor. |

La validación terminó con la entrega de este informe. La comprobación de motores se mantuvo en el alcance de disponibilidad y arranque, sin generar salidas audiovisuales.
