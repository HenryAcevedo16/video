# Informe Técnico de Fase 0 — Verificación y Diagnóstico Activo (Gemini)

**Fecha:** 28 de noviembre de 2026  
**Estación:** Windows (`E:\proyectos\redes`)  
**Documentos y artefactos de referencia:** [ARCHITECTURE_V2.1.md](file:///e:/proyectos/redes/ARCHITECTURE_V2.1.md), [ENVIRONMENT_REPORT.md](file:///e:/proyectos/redes/ENVIRONMENT_REPORT.md), [PHASE_0_CHECKLIST.md](file:///e:/proyectos/redes/PHASE_0_CHECKLIST.md), [VIDEO_POC_PLAN.md](file:///e:/proyectos/redes/VIDEO_POC_PLAN.md), [RISKS_AND_IMPROVEMENTS.md](file:///e:/proyectos/redes/RISKS_AND_IMPROVEMENTS.md).  
**Sondas locales creadas (sin modificar archivos originales):** carpeta [gemini-phase0-probes/](file:///e:/proyectos/redes/gemini-phase0-probes).

---

## Resumen ejecutivo

| Tarea | Estado | Hallazgo principal |
| :--- | :--- | :--- |
| **1. Integración MCP y Skills en Antigravity** | **Parcial / Bloqueo operativo controlado** | Se identificó la ruta efectiva de configuración MCP de Antigravity IDE (`C:\Users\emil-\.gemini\config\mcp_config.json`) y se validó [phase0-mcp.py](file:///e:/proyectos/redes/scripts/phase0-mcp.py) `--self-test` (`mcp 1.30.0`, `--actor codex/gemini`, `áñ€🎬`). No fue posible invocar `phase0_echo` en vivo dentro de esta sesión ya iniciada porque `phase0` no está registrado en la configuración global ni debe instalarse/modificarse sin autorización previa. |
| **2. HyperFrames `0.9.104`** | **Resuelto en diagnóstico (bloqueo superado)** | Se reprodujo y aisló la causa exacta del fallo fuera de sandbox: [phase0-hyperframes.mjs](file:///e:/proyectos/redes/scripts/phase0-hyperframes.mjs) redirigía `USERPROFILE/APPDATA/LOCALAPPDATA`, provocando que Chrome `158.0.8127.37` rechazara `--user-data-dir` sobre `--remote-debugging-pipe` y se colgara en `capture_disk`. Al conservar el entorno de perfil normal y el `gsap.min.js` incluido en el paquete, se completó el fixture alfa de 6 frames (`[128, 0]`) y se renderizó un **MP4 vertical de 3 s (`1080x1920`, `30 FPS`, `90 frames`, `BT.709`)** verificado con `ffprobe`. |
| **3. Python 3.14.10 embebido + SQLite 3.54.1** | **Validado técnicamente / Alternativa oficial superior hallada** | La integridad criptográfica y las pruebas WAL de 2 y 4 procesos pasan, pero el paquete embebido carece de `venv`, `pip` y tiene `#import site` deshabilitado. Se halló en el equipo **`uv 0.11.28`** con **`CPython 3.13.14` y `3.12.13` que ya integran oficialmente `SQLite 3.53.1`** (`>= 3.51.3`) y pasan [phase0-sqlite.py](file:///e:/proyectos/redes/scripts/phase0-sqlite.py) con código `0`, siendo la alternativa oficial recomendada. |

---

## Tarea 1 · Integración MCP y Skills con Antigravity IDE y Codex

### 1.1 Ubicación efectiva de configuración MCP en Antigravity IDE

Se inspeccionaron en modo lectura únicamente los nombres de claves bajo `mcpServers` (sin leer valores ni credenciales) y se contrastaron con el servidor activo en esta sesión (`github`) y con `agy mcp list`:

- **Comando ejecutado:**
  ```powershell
  foreach ($p in "$env:USERPROFILE\.gemini\config\mcp_config.json", "$env:USERPROFILE\.gemini\antigravity-ide\mcp_config.json", "$env:USERPROFILE\.gemini\antigravity\mcp_config.json") {
    if (Test-Path $p) { $j = Get-Content -Raw $p | ConvertFrom-Json; "$p => keys: $($j.mcpServers.PSObject.Properties.Name -join ', ')" } else { "$p => MISSING" }
  }
  agy mcp list
  ```
- **Resultado observado:**
  - `C:\Users\emil-\.gemini\config\mcp_config.json` → `keys: github`
  - `C:\Users\emil-\.gemini\antigravity-ide\mcp_config.json` → `keys: ` *(archivo presente pero vacío de servidores)*
  - `C:\Users\emil-\.gemini\antigravity\mcp_config.json` → `MISSING`
  - `agy mcp list` → `github  stdio  enabled  npx -y @modelcontextprotocol/server-github`
- **Conclusión:** La configuración efectiva compartida por esta instancia de **Antigravity IDE** y por **`agy` (`1.5.19`)** es **`C:\Users\emil-\.gemini\config\mcp_config.json`**. En el workspace actual no existen `.agents/mcp_config.json` ni `.agents/plugins/`.

### 1.2 Pruebas del servidor MCP (`phase0_echo`), `--actor` y Unicode

1. **Estado dentro de la sesión activa del IDE:**
   - En el contexto actual de esta sesión de Antigravity IDE únicamente está montado el servidor `github`. Dado que el servidor `phase0` no está registrado en `C:\Users\emil-\.gemini\config\mcp_config.json`, no existe un proyecto `.venv` propio del estudio todavía (por la restricción de no iniciar Fase 1 ni instalar software global sin autorización), y Antigravity inyecta las herramientas MCP al iniciar/recargar la sesión, **no fue posible ejecutar una llamada nativa a `phase0_echo` directamente como herramienta del panel en esta conversación**.
2. **Verificación directa por `stdio` ejecutada contra el script de Codex:**
   - **Comando ejecutado:**
     ```powershell
     & "$env:LOCALAPPDATA\davinci-resolve-mcp\venv\Scripts\python.exe" -B e:\proyectos\redes\scripts\phase0-mcp.py --self-test
     ```
   - **Resultado observado:**
     ```json
     {"sdk": "1.30.0", "results": {"codex": {"protocol": "2025-11-25", "echo": {"actor": "codex", "text": "\u00e1\u00f1\u20ac\ud83c\udfac"}}, "gemini": {"protocol": "2025-11-25", "echo": {"actor": "gemini", "text": "\u00e1\u00f1\u20ac\ud83c\udfac"}}}}
     ```
   - Confirma protocolo MCP `2025-11-25`, SDK `mcp 1.30.0`, esquema de herramienta sin parámetro suplantable (`inputSchema.properties == {"text"}`), atribución fija por `--actor` (`codex` y `gemini`) y ida y vuelta exacta de `áñ€🎬`.

### 1.3 Descubrimiento de Skills compartidas (`.agents/skills/`)

- En el workspace actual no existe la carpeta `.agents/skills/` (`0` skills en disco; esta sesión únicamente tiene cargadas las skills integradas del sistema).
- Antigravity IDE descubre skills de proyecto en `<workspace>/.agents/skills/<nombre>/SKILL.md` al iniciar turno/sesión mediante *progressive disclosure* (`name` y `description` en frontmatter YAML).
- **Pendiente de prueba en vivo con autorización del usuario:** crear una skill inocua de diagnóstico temporal en `.agents/skills/phase0-probe/SKILL.md`, abrir una nueva conversación en ambos paneles para confirmar que aparece en el descubrimiento de Gemini y Codex, y retirarla al concluir (ítem 12 de [PHASE_0_CHECKLIST.md](file:///e:/proyectos/redes/PHASE_0_CHECKLIST.md)).

### 1.4 Pasos documentados para conectar ambos paneles (cuando se apruebe)

1. **Antigravity IDE (Gemini):**
   ```powershell
   agy mcp add phase0 "<RUTA_VENV_PYTHON>" -B "E:\proyectos\redes\scripts\phase0-mcp.py" --actor gemini
   ```
   *(O añadir la entrada `"phase0"` manualmente en `C:\Users\emil-\.gemini\config\mcp_config.json` y recargar MCP Servers / abrir nueva conversación; opcionalmente validar si el IDE descubre `.agents/mcp_config.json` o `.agents/plugins/<nombre>/mcp_config.json`).*
2. **Codex (CLI + Extensión en Antigravity IDE):**
   - Verificado con `codex mcp list` que actualmente no tiene servidores MCP configurados.
   - Si el workspace tiene repositorio Git y confianza activada (`trusted`), o en configuración de usuario (`%USERPROFILE%\.codex\config.toml`):
     ```powershell
     codex mcp add phase0 -- "<RUTA_VENV_PYTHON>" -B "E:\proyectos\redes\scripts\phase0-mcp.py" --actor codex
     ```
   - O en `.codex/config.toml` del proyecto (requiere marcar el proyecto como `trusted` al abrirlo en la extensión de Codex):
     ```toml
     [mcp_servers.phase0]
     command = "<RUTA_VENV_PYTHON>"
     args = ["-B", "E:\\proyectos\\redes\\scripts\\phase0-mcp.py", "--actor", "codex"]
     ```

---

## Tarea 2 · Diagnóstico y resolución de HyperFrames `0.9.104`

### 2.1 Mecanismo real de captura inspeccionado

Inspeccionando el código distribuido en [phase0-downloads/hyperframes/node_modules/hyperframes/](file:///e:/proyectos/redes/phase0-downloads/hyperframes/node_modules/hyperframes/package.json):
- HyperFrames `0.9.104` **no usa Playwright**; usa **`puppeteer-core` (`25.19.0` instalada)** con comunicación por **`pipe: true` (`--remote-debugging-pipe`)**.
- En Windows (`process.platform === "win32"`), el modo `beginframe` (`chrome-headless-shell` en Linux) se desactiva explícitamente y siempre utiliza **`captureMode = "screenshot"`**.
- Al no pasar `userDataDir` (cuando `PRODUCER_RESTRICT_PAGE_NETWORK` no está activo), Puppeteer genera un directorio temporal propio (`puppeteer_dev_chrome_profile-*`).
- Ejecutamos también `node phase0-downloads/hyperframes/node_modules/hyperframes/bin/hyperframes.mjs doctor --json`:
  - `Chrome`: `ok: true` (`system: C:\Program Files\Google\Chrome\Application\chrome.exe`)
  - `FFmpeg` / `FFprobe`: `ok: true` (`9.0.2-full_build-www.gyan.dev`)
  - `Memory`: `ok: false` (`31.2 GB total · 0.5 GB available` en el momento del muestreo; advertencia de memoria disponible ajustada, no causante del cuelgue).

### 2.2 Reproducción del fallo y causa raíz exacta

1. **Dentro del sandbox del agente:**
   - **Comando:** `$env:HF_DEBUG_RENDER="1"; node e:\proyectos\redes\scripts\phase0-hyperframes.mjs ...`
   - **Error exacto:** `Protocol error (Target.setDiscoverTargets): Target closed` · `Chrome exited with code 4294930433` · `[ERROR:third_party\crashpad\crashpad\util\win\registration_protocol_win.cc:136] TransactNamedPipe: Ha terminado la canalización. (0x6D)` / `crash server failed to launch, self-terminating`.
   - **Causa:** El sandbox de terminal de Windows bloquea las named pipes de Crashpad/IPC requeridas por Chrome.
2. **Fuera del sandbox (reproducción del cuelgue de 45 s en `capture_disk`):**
   - Al ejecutar [diag-hf.mjs](file:///e:/proyectos/redes/gemini-phase0-probes/diag-hf.mjs) con `HF_DEBUG_RENDER=1` fuera del sandbox, el proceso se detuvo en `phase: "capture_disk"`, `framesCompleted: 0` hasta el timeout sin imprimir `[BrowserManager] Browser launched`.
   - Al instrumentar `child_process.spawn` con [trace-hf-api.mjs](file:///e:/proyectos/redes/gemini-phase0-probes/trace-hf-api.mjs), capturamos el `stderr` real del proceso `chrome.exe` (`158.0.8127.37`):
     ```text
     [TRACE child stderr 32544]
     DevTools remote debugging requires a non-default data directory. Specify this using --user-data-dir.
     ```
   - Mediante pruebas aisladas en [probe-chrome.mjs](file:///e:/proyectos/redes/gemini-phase0-probes/probe-chrome.mjs), [probe-chrome2.mjs](file:///e:/proyectos/redes/gemini-phase0-probes/probe-chrome2.mjs) y [probe-chrome3.mjs](file:///e:/proyectos/redes/gemini-phase0-probes/probe-chrome3.mjs) comprobamos por eliminación:
     - `buildChromeLaunchEnv(process.env)` **sin** redirigir `USERPROFILE/APPDATA/LOCALAPPDATA`: **PASA en `186–399 ms`** (`Chrome/158.0.8127.37`).
     - Cualquier ejecución (incluso con `--user-data-dir` explícito o sin filtro de variables) donde se sobrescriban **`USERPROFILE`, `APPDATA` y `LOCALAPPDATA`** al directorio temporal `profile` —exactamente lo que hacía [scripts/phase0-hyperframes.mjs](file:///e:/proyectos/redes/scripts/phase0-hyperframes.mjs) líneas 16–20— hace que **Chrome 158 en Windows rechace la depuración remota por pipe/data-dir** y cuelgue la espera inicial de Puppeteer hasta el timeout.

### 2.3 Corrección reversible aplicada en sonda y render de 3 segundos verificado

Se creó el script independiente [test-hf-3s.mjs](file:///e:/proyectos/redes/gemini-phase0-probes/test-hf-3s.mjs) (sin alterar `scripts/phase0-hyperframes.mjs`) con dos correcciones locales y reversibles:
1. Mantener `HYPERFRAMES_NO_TELEMETRY=1`, `DO_NOT_TRACK=1` y `HYPERFRAMES_BROWSER_PATH="C:\Program Files\Google\Chrome\Application\chrome.exe"` **sin sobrescribir `USERPROFILE`, `APPDATA`, `LOCALAPPDATA`, `TEMP` ni `TMP`** (Puppeteer/HyperFrames ya aísla el perfil de Chrome por ejecución).
2. Copiar `gsap.min.js` desde el propio paquete instalado (`phase0-downloads/hyperframes/node_modules/hyperframes/dist/vendor/npm/gsap@3.15.0/dist/gsap.min.js`) a `assets/gsap.min.js` para ejecutar la animación 100 % offline cumpliendo `hyperframes lint --json`.

**Resultados reales obtenidos:**

1. **Fixture alfa de 6 frames (equivalente al de Codex):**
   ```text
   ALPHA_FIXTURE_RESULT: {"elapsedMs":3744,"frames":6,"alphaSample":[128,0]}
   ```
   - 6 PNG generados en `3.74 s`, alfa medido en `[128, 0]` (mitad izquierda `rgba(208,96,32,0.5)`, mitad derecha transparente).
2. **Composición vertical mínima de 3 segundos (`1080x1920`, `30 FPS`, animación GSAP offline):**
   - **Lint (`hyperframes lint --json`):** `ok: true`, `errorCount: 0`, `warningCount: 1` (`nested_structure_needs_subcomposition`, aviso editorial no bloqueante).
   - **Render MP4 (`--format mp4 --fps 30 --workers 1 --no-browser-gpu --strict`):** completado en **`10,128 ms`**.
   - **Verificación `ffprobe -v error -count_frames -show_format -show_streams -of json`:**
     ```json
     {
       "elapsedMs": 10128,
       "sizeBytes": 165639,
       "duration": "3.000000",
       "width": 1080,
       "height": 1920,
       "r_frame_rate": "30/1",
       "avg_frame_rate": "30/1",
       "nb_read_frames": 90,
       "pix_fmt": "yuv420p",
       "codec_name": "h264",
       "color_space": "bt709",
       "color_range": "tv"
     }
     ```

---

## Tarea 3 · Revisión de Python 3.14.10 embebido + SQLite 3.54.1 y alternativa oficial

### 3.1 Procedencia e integridad

Se verificaron localmente los hashes y firmas de los artefactos en `phase0-downloads/` y se contrastaron con `python.org` y `sqlite.org`:

- **`python-3.14.10-embed-amd64.zip`**: SHA-256 `90905e64a840557d8c1bc4f5b74db3d7ee85e3ffb217611cac1c7813acea4159` (coincide con publicación oficial en `python.org`).
  - `python.exe`: firma Authenticode **`Valid`** emitida a **`Python Software Foundation`**.
- **`sqlite-dll-win-x64-3540100.zip`**: SHA3-256 `c2d09c8babb9399277055c057c97a53f1ffd7c5f11d0c1f2118ffdfa39f2daa4` (coincide con descarga oficial `3.54.1` en `sqlite.org`).
  - `sqlite3.dll` dentro de `python-3.14.10-sqlite-3.54.1` y `sqlite-3.54.1`: SHA-256 idéntico (`4b59d3cded9dc1608544160f3b4b10ac974c6ac0d6ffc23064e5f4c8dbd05aea`), `Status: NotSigned` (esperable en el ZIP oficial de `sqlite.org`; la integridad descansa en el SHA3-256 oficial).
  - `sqlite_source_id()`: `2026-10-16 14:45:20 555e07ef33f69a0957d24d8e555b702464a131d6f1607f4c3c1e4551e8e6ca76`.

### 3.2 Pruebas de concurrencia ejecutadas

1. **Script de Codex ([phase0-sqlite.py](file:///e:/proyectos/redes/scripts/phase0-sqlite.py)):** ejecutado con código de salida `0`, `sqlite: "3.54.1"`, `wal_reset_release_gate: true`, `journal: "wal"`, `fts5_match: 1`, `writer_claims: [0, 1]`, `reader_snapshot: 0`, `reader_after: 1`, `integrity: "ok"`.
2. **Prueba de estrés adicional ([sqlite-stress.py](file:///e:/proyectos/redes/gemini-phase0-probes/sqlite-stress.py)):** 4 subprocesos simultáneos compitiendo por 80 trabajos con `BEGIN IMMEDIATE`, `busy_timeout=5000` y `synchronous=FULL`:
   ```json
   {
     "sqlite": "3.54.1",
     "workers": 4,
     "total_jobs": 80,
     "claimed_per_worker": [30, 20, 0, 30],
     "sum_claimed": 80,
     "db_total_and_owned": [80, 80],
     "integrity": "ok"
   }
   ```

### 3.3 Evaluación de estabilidad, reproducibilidad y mantenimiento (por qué NO adoptarlo en producción)

Aunque el parche de DLL funciona para ejecutar pruebas de `sqlite3`, el uso de `python-3.14.10-embed-amd64.zip` + sustitución manual de `sqlite3.dll` presenta riesgos operativos importantes para el proyecto:
- **Sin `venv`, `pip` ni `ensurepip`:** probado directamente (`No module named venv`, `No module named pip`).
- **`site_enabled: False` por `python314._pth`:** el entorno embebido ignora por defecto paquetes externos y rutas estándar de entorno virtual, obligando a parches manuales para instalar el SDK `mcp` (`FastMCP`, `pydantic`, `anyio`, etc.).
- **Mantenimiento manual frágil:** mezclar manualmente `sqlite3.dll` externa con `_sqlite3.pyd` fuera de un gestor de versiones rompe la reproducibilidad declarativa (`pyproject.toml` / lockfile) y exige re-parchear en cada actualización menor.

### 3.4 Alternativa oficial, limpia y ya presente en la estación (`uv` + CPython 3.13.14 / 3.12.13)

Al inventariar `uv` en la máquina (`uv 0.11.28` en `C:\Users\emil-\.local\bin\uv.exe`), detectamos dos distribuciones completas de CPython ya instaladas cuyo `sqlite3` integrado **ya incluye una versión oficial posterior a `3.51.3`**:

| Intérprete ya instalado | Python | SQLite integrado | `sqlite_source_id()` | Resultado `phase0-sqlite.py` |
| :--- | :--- | :--- | :--- | :--- |
| `AppData\Roaming\uv\python\cpython-3.13-windows-x86_64-none\python.exe` | `3.13.14` | **`3.53.1`** | `2026-05-05 10:34:17 c88b22011a54b4f6fbd149e9f8e4de77658ce58143a1af0e3785e4e6475127e9` | **Pasa (exit `0`)** |
| `AppData\Roaming\uv\python\cpython-3.12-windows-x86_64-none\python.exe` | `3.12.13` | **`3.53.1`** | `2026-05-05 10:34:17 c88b22011a54b4f6fbd149e9f8e4de77658ce58143a1af0e3785e4e6475127e9` | N/A *(misma compilación SQLite `3.53.1`)* |
| `AppData\Local\Python\pythoncore-3.14-64\python.exe` | `3.14.3` | `3.50.4` | `2025-07-30 19:33:53 4d8adfb30e03f9cf27f800a2c1ba3c48fb4ca1b08b0f5ed59a4d5ecbf45e20a3` | Falla gate (< 3.51.3) |

**Recomendación oficial:** Usar **`uv venv --python 3.13`** (respaldado por `cpython-3.13.14` con `SQLite 3.53.1` nativo) y `pyproject.toml` + `uv.lock` al iniciar Fase 1, descartando el runtime embebido parcheado manualmente.

---

## Cierre y próximos pasos recomendados para aprobar Fase 0

1. **HyperFrames:** Desbloqueado (actualizar `scripts/phase0-hyperframes.mjs` o su sucesor para no sobrescribir `USERPROFILE/APPDATA/LOCALAPPDATA`, y ejecutar el render fuera del sandbox de terminal).
2. **Python / SQLite:** Desbloqueado adoptando `uv` + `CPython 3.13.14` (`SQLite 3.53.1`).
3. **Pendientes con autorización del operador antes de declarar Fase 0 aprobada:**
   - Autorizar la creación de `.venv` con `uv` (`--python 3.13`) e instalación de `mcp` en el proyecto, registrar `phase0` en `C:\Users\emil-\.gemini\config\mcp_config.json` y `.codex/config.toml` (marcando el workspace `trusted`), y probar una llamada viva `phase0_echo("áñ€🎬")` y una skill temporal en `.agents/skills/` desde ambos paneles en una sesión nueva.
   - Confirmar elegibilidad/autorización de licencia de **Remotion** y validar su render mínimo de prueba para cerrar el ítem 13 de [PHASE_0_CHECKLIST.md](file:///e:/proyectos/redes/PHASE_0_CHECKLIST.md).
