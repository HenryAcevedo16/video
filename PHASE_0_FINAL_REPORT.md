# Fase 0 · Resultados de consolidación

**28 de noviembre de 2026 · Fase 0 aprobada y cerrada.** El productor confirmó los resultados de ambos paneles y autorizó el inicio de la Fase 1. La [lista de Fase 0](PHASE_0_CHECKLIST.md) registra la aprobación. El [informe de Gemini](GEMINI_PHASE_0_REPORT.md) y el [inventario previo](ENVIRONMENT_REPORT.md) conservan el historial.

## Runtime local y SQLite

`uv --version` devolvió `0.12.11` en esta consola. Se preparó `.venv` con `uv venv --managed-python --no-python-downloads --python 3.13.14 .venv` usando el intérprete de uv ya presente. Al usar el caché global, uv devolvió acceso denegado. `UV_CACHE_DIR` se fijó solo para el proceso, bajo `phase0-downloads/uv-cache`.

`python -B scripts/phase0-sqlite.py` dentro de `.venv` verificó SQLite **3.53.1**, `sqlite_source_id()` que empieza por `2026-05-05 10:34:17 c88b2201`, WAL activo, FTS5, `busy_timeout=5000`, lector con snapshot estable, integridad `ok` y una sola reclamación entre dos escritores (`[0,1]`). `gemini-phase0-probes/sqlite-stress.py` con ese mismo intérprete reclamó **80 de 80** trabajos entre cuatro procesos (`[30,30,20,0]`) y terminó con integridad `ok`.

[.python-version](.python-version) fija el intérprete. [`phase0-requirements.in`](scripts/phase0-requirements.in) y [`phase0-requirements-win.lock`](scripts/phase0-requirements-win.lock) fijan `mcp==1.30.0` y las 30 dependencias resueltas, con hashes. Se ejecutó `uv --no-config pip sync --python .venv/Scripts/python.exe --default-index https://pypi.org/simple --require-hashes scripts/phase0-requirements-win.lock`. Los artefactos anteriores continúan en `phase0-downloads/` como referencia. La `.venv` usa la DLL incluida en CPython de uv.

El build fijado incorpora WAL-reset. SQLite publica correcciones posteriores a 3.53.1 para escenarios como SQL arbitrario o bases manipuladas. Antes de producción, revisar el build mantenido de uv y limitar las entradas a SQL parametrizado y bases locales creadas por el estudio. [Registro de cambios](https://sqlite.org/changes.html) · [CVE de SQLite](https://sqlite.org/cves.html)

## HyperFrames

Se reprodujeron los dos fixtures con [`phase0-hyperframes.mjs`](scripts/phase0-hyperframes.mjs), HyperFrames **0.9.104**, Chrome **158.0.8127.37** y FFmpeg **9.0.2**. El script conserva `USERPROFILE`, `APPDATA`, `LOCALAPPDATA`, `TEMP` y `TMP`, deja a Puppeteer crear su perfil temporal y copia el GSAP **3.15.0** que distribuye el propio paquete. El proceso verifica que la telemetría esté desactivada.

```powershell
node scripts/phase0-hyperframes.mjs phase0-downloads/hyperframes/node_modules/hyperframes/bin/hyperframes.mjs "$env:ProgramFiles\Google\Chrome\Application\chrome.exe"
```

- Secuencia PNG de **6 frames**, con alfa aproximado de 128 en el parche y 0 en el fondo. El script falla si cualquiera de esas condiciones queda fuera de su tolerancia.
- MP4 de **3,000 s**, **1080×1920**, **90 frames**, fps nominal y promedio `30/1`, H.264 `yuv420p`. ffprobe confirmó matriz, primarias y transferencia BT.709 con rango `tv`. Esta prueba verifica propiedades de la salida y alfa del fixture. La comparación de parches entre motores corresponde a la prueba híbrida.
- En Fase 0, el sandbox de consola impidió iniciar Chrome correctamente. El render aprobado se ejecutó fuera de ese sandbox. El script exige el sandbox de Chrome y no añade flags que lo desactiven. [Configuración oficial de HyperFrames](https://github.com/heygen-com/hyperframes/blob/main/docs/packages/cli.mdx)

## MCP y skill de los paneles

El `--self-test` del [servidor de diagnóstico](scripts/phase0-mcp.py) en `.venv` devolvió los dos actores y `áñ€🎬` exacto sobre MCP `2025-11-25`. Solo se expone `phase0_echo(text)` y se marca como lectura. Se crearon configuraciones **nuevas de proyecto** que apuntan a ese mismo ejecutable: [Codex](.codex/config.toml) con `--actor codex` y [Antigravity](.agents/mcp_config.json) con `--actor gemini`. La [skill temporal](.agents/skills/phase0-test/SKILL.md) es la única skill de proyecto añadida.

**Diagnóstico inicial de Codex.** En un turno `codex exec` se obtuvo el marcador único de la skill. El primer evento de llamada MCP durante ese turno terminó con `status: failed`. Después, `node scripts/phase0-codex.mjs` comprobó el descubrimiento con `skills/list` y realizó una llamada real mediante `mcpServer/tool/call` en el App Server oficial de Codex. Devolvió `{"actor":"codex","text":"áñ€🎬"}` con FastMCP marcado como lectura. La prueba usó un hilo efímero y una configuración MCP solo para ese proceso. Con `--workspace`, la skill siguió visible, pero el mismo endpoint devolvió `unknown MCP server 'phase0'`. Ninguna de las dos pruebas de App Server inició un turno de modelo. [Codex App Server](https://learn.chatgpt.com/docs/app-server)

**Alta global confirmada.** Tras la autorización expresa del productor, [`phase0-register-mcp.py`](scripts/phase0-register-mcp.py) probó la fusión y el reemplazo atómico en un archivo temporal. Antes de registrar `phase0`, creó y verificó byte a byte estas copias junto a sus originales:

- Codex `~/.codex/config.toml.phase0-20261128T225508452976Z.bak`.
- Gemini `~/.gemini/config/mcp_config.json.phase0-20261128T225508452976Z.bak`.

Se añadió exclusivamente `phase0`, con `.venv/Scripts/python.exe` y `--actor codex` o `--actor gemini`. Las comparaciones estructurales confirmaron que los servidores y valores anteriores se conservaron. `node scripts/phase0-codex.mjs --workspace` descubrió `phase0-test` y llamó a `phase0_echo` a través de Codex App Server con el registro persistente. Devolvió `{"actor":"codex","text":"áñ€🎬"}`. `agy mcp list` enumeró `phase0`. Si se revierte y el archivo recibió cambios posteriores, retirar solo la entrada `phase0` tras respaldar el estado actual. Si no hubo cambios posteriores, se puede restaurar la copia original. [MCP de Antigravity](https://antigravity.google/docs/mcp?tab=ide) · [MCP de Codex](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)

**Prueba en los paneles completada.** Codex descubrió `phase0-test`, obtuvo `FASE0-CLIP-7294` e invocó `phase0_echo` por MCP nativo. La respuesta fue `{"actor":"codex","text":"áñ€🎬"}`. El productor confirmó que Gemini descubrió la misma skill, devolvió el mismo marcador e invocó el mismo MCP desde su panel. La respuesta de Gemini fue `{"actor":"gemini","text":"áñ€🎬"}`. El productor aceptó también las pruebas locales de Remotion y HyperFrames registradas en este informe.

## Remotion

El uso descrito, una persona que produce videos y monetiza **los videos terminados** en redes sociales, encaja en la licencia gratuita para uso individual comercial. Se revisó la licencia del tag **4.0.547**. Node 24, npm, Chrome y FFmpeg están presentes en Windows. [Licencia de 4.0.547](https://github.com/remotion-dev/remotion/blob/v4.0.547/LICENSE.md) · [Elegibilidad oficial](https://www.remotion.dev/docs/license/faq) · [Requisitos](https://www.remotion.dev/docs/#system-requirements)

Se instalaron 242 paquetes únicamente en [`scripts/phase0-remotion`](scripts/phase0-remotion). El [lockfile de npm](scripts/phase0-remotion/package-lock.json) fija `remotion` y `@remotion/cli` en **4.0.547**, React y React DOM en **19.2.3** y las dependencias transitivas. Se validaron las versiones, sus campos de integridad y la sintaxis de [`verify.mjs`](scripts/phase0-remotion/verify.mjs).

El diagnóstico incluye una composición opaca y otra transparente, ambas de 3 s y 90 frames. Al ejecutarlo, `ffprobe` comprueba dimensiones, duración, tasa y etiquetas BT.709 del MP4. También comprueba formato `rgba` y FFmpeg mide alfa real en el primer y último PNG de la secuencia. La inspección del paquete instalado encontró que Remotion añade `--no-sandbox` por defecto. El diagnóstico lo elimina y conserva las protecciones relevantes mediante las opciones oficiales `chromium-flags` y `chromium-features`. [Opciones del CLI](https://www.remotion.dev/docs/cli/render#--chromium-flags)

El productor confirmó expresamente su elegibilidad para la licencia gratuita. `npm.cmd --prefix scripts/phase0-remotion run render:phase0` terminó con código `0`. Se usó el CLI local sin clave de licencia y el log detallado de ambos renders no reportó un evento de uso enviado. La guía oficial documenta que omitir esa clave en CLI/SSR evita la telemetría de uso. [Telemetría de Remotion](https://www.remotion.dev/docs/telemetry)

| Artefacto | Resultado verificado |
| --- | --- |
| [MP4](phase0-downloads/remotion-render-YdbZK2/phase0.mp4) | `ffprobe` confirmó 1080×1920, 3,000 s, 90 fotogramas, FPS nominal y medio `30/1`, H.264 `yuv420p`, matriz, primarias y transferencia `bt709`, rango `tv`. |
| [Secuencia PNG](phase0-downloads/remotion-render-YdbZK2/rgba) | 90 fotogramas. `ffprobe` confirmó `rgba` en el primero y el último. FFmpeg decodificó alfa **0** en el fondo y **128** en el parche semitransparente en ambos fotogramas. |
