# Fase 0 · Informe del entorno Windows

**Fecha** · 28 de noviembre de 2026 · `E:\proyectos\redes`

Los resultados siguientes distinguen pruebas de ejecución, inventario y comprobación documental. El estado de aprobación está en [PHASE_0_CHECKLIST.md](PHASE_0_CHECKLIST.md).

## Reproducción

Desde la raíz del workspace, en PowerShell:

```powershell
& ([scriptblock]::Create((Get-Content -Raw -LiteralPath scripts/phase0-inventory.ps1))) -WorkspaceRoot (Get-Location).Path
& "$env:LOCALAPPDATA\Python\pythoncore-3.14-64\python.exe" -B scripts/phase0-sqlite.py
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" -B scripts/phase0-sqlite.py
& "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe" -B scripts/phase0-sqlite.py
node scripts/phase0-media.mjs
& "$env:LOCALAPPDATA\davinci-resolve-mcp\venv\Scripts\python.exe" -B scripts/phase0-mcp.py --self-test
```

El último comando reutilizó el SDK ya instalado en un entorno virtual ajeno al proyecto para una prueba aislada. No es la ruta propuesta para producción. El diagnóstico de medios escribe sus fixtures en un subdirectorio nuevo del workspace, imprime todos los argumentos de FFmpeg/ffprobe y elimina ese subdirectorio al terminar. El de SQLite trabaja en una base temporal del volumen del proyecto y devuelve código `2` si falla el control de versión o una prueba funcional. La ejecución directa del `.ps1` devolvió `PSSecurityException`. Se ejecutó el contenido del script propio desde la sesión actual con la raíz explícita, sin cambiar la política del sistema.

## Herramientas y capacidad de la estación

| Comprobación | Resultado observado |
| --- | --- |
| `node --version` / `npm.cmd --version` | `24.14.0` / `11.11.0`. |
| `ffmpeg -version` / `ffprobe -version` | `9.0.2-full_build-www.gyan.dev` en ambos. `-buildconf` confirma `libx264`, `libass`, `libzimg`, `--enable-gpl` y `--enable-version3`. |
| `git --version` / `git rev-parse --show-toplevel` | `2.56.0.windows.4`. El segundo comando devuelve `fatal: not a git repository`. La carpeta quedó como estaba. |
| `DriveInfo` de `E:` | NTFS. 228 916 998 144 bytes libres de 256 042 332 160, aproximadamente 213,2 de 238,5 GiB. |
| API `os` de Node | AMD Ryzen 5 9600X de 6 núcleos, 12 CPUs lógicas. 33 451 745 280 bytes de RAM visibles, unos 31,2 GiB. Disponibilidad de RAM al muestrear de unos 7,8 GiB, variable con carga. |
| Registro de adaptadores de pantalla | Radeon integrada, driver `32.0.21045.29003`, 512 MiB reportados. Radeon RX 9060 XT, driver `32.0.32029.2010`, 17 095 983 104 bytes reportados. `Get-CimInstance Win32_VideoController` devolvió acceso denegado. La lectura selectiva del registro obtuvo el inventario. |
| Ejecutables de navegador | Chrome `158.0.8127.37` y Edge `158.0.4370.45` por metadatos de archivo. Validación de navegador contra cada motor pendiente. |

## Python y SQLite

`Get-Command python.exe -All` pone `WindowsApps` primero. `py -0p` informó `No installed Pythons found!`, aunque la inspección por rutas y procesos encontró intérpretes funcionales. También apareció `%LOCALAPPDATA%\Python\bin\python.exe`, un *hardlink* cuyo proceso resolvió al ejecutable real `pythoncore-3.14-64\python.exe`.

| Ejecutable real bajo `%LOCALAPPDATA%` | Python | SQLite | Prueba de FTS5 y WAL | Control WAL-reset |
| --- | --- | --- | --- | --- |
| `Python\pythoncore-3.14-64\python.exe` | 3.14.3 | 3.50.4 | Pasa | Falla |
| `Programs\Python\Python312\python.exe` | 3.12.10 | 3.49.1 | Pasa | Falla |
| `Programs\Python\Python311\python.exe` | 3.11.9 | 3.45.1 | Pasa | Falla |
| ZIP oficial CPython en staging, sin modificar | 3.14.10 | 3.50.4 | Pasa | Falla |
| Copia aislada del ZIP anterior con DLL oficial SQLite | 3.14.10 | 3.54.1 | Pasa | Pasa |

Todos devolvieron `journal=wal`, `busy_timeout=5000`, `foreign_keys=1`, una coincidencia FTS5 para texto con diacríticos, reclamaciones de dos subprocesos `[0,1]`, lector con snapshot `0` que observó `1` tras terminarlo e `integrity_check=ok`. La prueba de concurrencia fue ordinaria. Los tres builds instalados y el ZIP oficial sin modificar preceden a las correcciones de WAL-reset y a otras correcciones de FTS5 y lectura de WAL. El runtime experimental ejecutó SQLite 3.54.1 con `sqlite_source_id()` `2026-10-16 14:45:20 555e07ef33f69a0957d24d8e555b702464a131d6f1607f4c3c1e4551e8e6ca76`, coincidente con la publicación oficial, y el script devolvió `0`. Antes de adoptarlo, fijar una distribución mantenible y comprobar FastMCP con ese mismo runtime desde el IDE. La superficie prevista crea su propia BD local y evita SQL libre o bases externas. [WAL-reset](https://sqlite.org/wal.html) · [CVE de SQLite](https://sqlite.org/cves.html) · [Release de SQLite 3.54.1](https://sqlite.org/releaselog/3_54_1.html)

### Prueba del candidato aislado

Se usó `curl.exe -fsSL --output` para descargar los dos ZIP oficiales al workspace. Se compararon contra los hashes publicados: `Get-FileHash -Algorithm SHA256` para [`python-3.14.10-embed-amd64.zip`](https://www.python.org/downloads/release/python-31410/) devolvió `90905e64a840557d8c1bc4f5b74db3d7ee85e3ffb217611cac1c7813acea4159`. Node `crypto.createHash('sha3-256')` sobre [`sqlite-dll-win-x64-3540100.zip`](https://sqlite.org/download.html) devolvió `c2d09c8babb9399277055c057c97a53f1ffd7c5f11d0c1f2118ffdfa39f2daa4`. Se descomprimió con `Expand-Archive`, se copió el runtime y se sustituyó con `Copy-Item` únicamente la DLL de esa copia de diagnóstico. Las dos invocaciones fueron:

```powershell
& .\phase0-downloads\python-3.14.10\python.exe -B scripts/phase0-sqlite.py
& .\phase0-downloads\python-3.14.10-sqlite-3.54.1\python.exe -B scripts/phase0-sqlite.py
```

## Pruebas ejecutadas de medios

- **Inventario.** `-encoders`, `-decoders` y `-filters` no dejaron faltantes en las listas del script. Entre ellos `png`, `libx264`, `aac`, `pcm_s16le`, `prores_ks`, `ffv1`, `libvpx-vp9`, `overlay`, `xfade`, `concat`, `zscale`, `ass`, `loudnorm`, `ebur128`, `acrossfade`, `sidechaincompress` y `alphaextract`. La mera presencia de un filtro o decodificador no valida su uso en un render real del estudio.
- **Alfa y formatos.** PNG y FFV1 BGRA en MKV devolvieron los bytes RGBA originales. En la franja semitransparente sobre blanco se obtuvo `[231,175,143]` y sobre negro `[104,48,16]`. ProRes 4444 con `prores_ks` y `yuva444p10le` devolvió alfas `[0,129,255]` para muestras de entrada `[0,128,255]`. WebM con alfa, los subtítulos ASS y el benchmark de E/S quedaron fuera de estas pruebas sintéticas.
- **Composición y color.** `xfade` y `zscale` produjeron un H.264 de 45 frames, 1,500 s a 30/1. ffprobe comprobó `yuv420p`, matriz, primarias y transferencia BT.709 y rango `tv`. La prueba valida el grafo y las etiquetas. Aún se debe contrastar el color de parches del render de cada motor.
- **Transiciones de V2.1.** Una cadena sintética de escenas de 165, 165 y 150 frames, con offsets `5.0` y `10.0` y transiciones de 0,5 s, produjo exactamente 450 frames. Los hashes de frames verificaron las zonas estables entre transiciones.
- **Priming AAC.** El primer paquete presentó PTS `−1024` y `Skip Samples=1024`, sin `discard_padding` en ese paquete. El stream marcó 72 000 muestras a 48 kHz y FFmpeg devolvió 72 000 al decodificarlo. Un tono programado en la muestra 24 000 cruzó el umbral de detección en 24 002. El decodificador ya había compensado el priming. Restarlo otra vez habría introducido un desfase.

## IDE, MCP y skills

- **Instalación de Codex verificada.** `Get-Process` resolvió Antigravity IDE y el ejecutable reportó versión de producto `2.8.0`. `antigravity-ide.cmd --version` mostró también `1.107.0`, build `8dc5315afe097a21a6cb38dda76edc0835dfabfa`, x64. `--list-extensions --show-versions` y el manifiesto de `%USERPROFILE%\.antigravity-ide\extensions` mostraron `openai.chatgpt@26.1120.50957` para win32-x64. En la consola apareció un error de permiso al crear el directorio de logs y un mensaje de Crashpad. La extensión se enumeró de todos modos. El proceso activo, la sesión y la invocación desde el panel son comprobaciones diferentes. `codex.cmd --version` devolvió `0.172.0` y `agy --version` devolvió `1.5.19`.
- **Rutas encontradas por presencia.** Codex `%USERPROFILE%\.codex\config.toml`. Google `%USERPROFILE%\.gemini\config\mcp_config.json` y `%USERPROFILE%\.gemini\antigravity-ide\mcp_config.json`. No estaban `.codex/config.toml`, `.agents/mcp_config.json` ni `.agents/plugins` dentro del workspace. La existencia de los archivos de usuario no determina precedencia ni carga efectiva. Registrar el archivo que abre *View raw config* y el que abre el menú MCP de Codex, y comprobar una llamada en cada panel. Solo se inspeccionaron rutas y metadatos de configuración. [Google MCP](https://antigravity.google/docs/mcp?tab=ide) · [Codex MCP](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)
- **MCP aislado verificado.** Con SDK `mcp 1.30.0` ya disponible, se negociaron dos sesiones `2025-11-25` por `stdio`, se listó `phase0_echo(text)` y se recuperó `áñ€🎬` con actores `codex` y `gemini`. El cliente usado fue el SDK, por lo que la evidencia no cubre permisos del IDE, confianza del proyecto ni configuración cargada por los paneles.
- **Skills compartidas pendientes.** El inventario contó cero `SKILL.md` bajo `.agents/skills/`. Hacen falta una skill inocua de verificación, su reconocimiento desde los dos paneles y la auditoría de las skills oficiales antes de activarlas. [Codex](https://learn.chatgpt.com/docs/build-skills) · [Antigravity IDE](https://antigravity.google/docs/skills?tab=ide)

## Motores y licencias

- **Remotion.** No se encontró paquete local en `node_modules` ni CLI en PATH. La *Free License* contempla, entre otros casos, individuos, equipos de hasta tres personas y evaluación no comercial. El tamaño de equipo, entidad y uso efectivo requieren confirmación del operador. La página de términos v5 se identifica como futura respecto a v4, por lo que se debe aplicar la licencia del release que se use. La guía confirma que `free-license` en CLI/SSR instrumentado puede enviar eventos y que `renderFrames()` no envía automáticamente. No se aceptó una licencia ni se ejecutó Remotion. [Elegibilidad](https://www.remotion.dev/docs/license/faq) · [Términos v4](https://www.remotion.dev/docs/terms-4-0) · [Términos v5](https://www.remotion.dev/docs/terms) · [Telemetría](https://www.remotion.dev/docs/telemetry)
- **HyperFrames.** No estaba instalado inicialmente. Se descargó `hyperframes@0.9.104` en staging con `npm.cmd install ... --prefix ... --ignore-scripts --no-audit --no-fund`, aislando caché y archivos de configuración npm y usando el registro público. El registro y el manifiesto instalado reportaron Apache-2.0. El CLI se ejecutó, reportó `telemetryEnabled=false` mediante `HYPERFRAMES_NO_TELEMETRY` y aprobó el lint del fixture corregido con 0 errores y 0 advertencias. Dentro del sandbox, Chrome terminó con `Target.setDiscoverTargets: Target closed` y fallo de su proceso GPU, también al forzar software. En una repetición aprobada fuera del sandbox con `--no-browser-gpu --strict`, la composición se compiló y calculó seis frames, pero quedó en `capture_disk` con cero frames completados hasta el timeout de 45 s. Tampoco se obtuvieron PNG en ese intento. El componente bloqueado es la captura. Probar el Chrome headless fijado por el CLI en un perfil aislado antes de atribuir la causa al motor, al navegador del sistema o a la máquina. [Repositorio y licencia](https://github.com/heygen-com/hyperframes) · [Chrome para HyperFrames](https://github.com/heygen-com/hyperframes/blob/main/skills/hyperframes-cli/references/doctor-browser.md)
- La primera consulta de red con `curl.exe -fsSI` a `www.python.org` y `registry.npmjs.org` falló con `curl: (7)` dentro del entorno restringido. Al repetir la consulta con aprobación, ambas fuentes públicas devolvieron HTTP 200. No se utilizaron credenciales del usuario para esas consultas.

Comando de la prueba HyperFrames, con dependencias locales en `phase0-downloads/` para repetir el diagnóstico y sin instalación global:

```powershell
node scripts/phase0-hyperframes.mjs phase0-downloads/hyperframes/node_modules/hyperframes/bin/hyperframes.mjs "$env:ProgramFiles\Google\Chrome\Application\chrome.exe"
```

El script imprime versiones, estado de telemetría y comandos ejecutados. La captura usa un perfil de Windows temporal, una composición sintética y la lista mínima de variables de entorno. Se mantuvo separada de los perfiles del usuario.
