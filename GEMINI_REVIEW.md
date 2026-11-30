# Revisión técnica independiente de `ARCHITECTURE.md`

**Revisor:** Gemini (Arquitecto senior de sistemas multiagente)  
**Documento revisado:** [ARCHITECTURE.md](file:///e:/proyectos/redes/ARCHITECTURE.md)  
**Fecha:** 28 de noviembre de 2026  
**Alcance:** Evaluación de viabilidad técnica, verificación contra documentación oficial y entorno local, detección de errores/omisiones y preparación para producción audiovisual, manteniendo el requisito estricto de usar exclusivamente las suscripciones actuales sin API Keys.

---

## 1. Veredicto general y clasificación de propuestas

La arquitectura planteada por Codex en [ARCHITECTURE.md](file:///e:/proyectos/redes/ARCHITECTURE.md) parte de un diagnóstico realista: **no existe hoy un mecanismo oficial para que un servidor MCP despierte de forma autónoma y bidireccional los paneles de chat abiertos en Antigravity IDE**, por lo que plantear un **MVP manual mediante servidor MCP local en Python + SQLite** es pragmático y técnicamente sólido en su núcleo.

Sin embargo, la propuesta presenta **varios puntos críticos que requieren ajustes** antes de implementarse: discrepancias en la ruta de configuración MCP de Antigravity IDE, fricción potencial con la instalación de la extensión de Codex en Antigravity (Open VSX), una elección subóptima de modo de diario en SQLite (`DELETE` frente a `WAL` con dos procesos concurrentes), omisiones importantes sobre `stdio` en Windows (`\r\n` y `cp1252`), ausencia de `AGENTS.md` compartido y **ninguna previsión para artefactos binarios pesados ni flujos de producción audiovisual**.

### Tabla de clasificación de propuestas de Codex

| # | Propuesta en `ARCHITECTURE.md` | Clasificación | Motivo principal |
| :--- | :--- | :--- | :--- |
| 1 | Colaboración desde paneles actuales en Antigravity IDE usando únicamente suscripciones vigentes (sin API Keys) | **Requiere cambios** | Viable, pero debe contemplar que Antigravity IDE usa Open VSX por defecto (puede requerir instalar Codex vía `.vsix` o ajustar la URL del marketplace) y el requisito explícito de *project trust* en Codex. |
| 2 | Configuración MCP de Antigravity en `.agents/mcp_config.json` o `~/.gemini/config/mcp_config.json` | **Requiere cambios** | La guía integrada de Antigravity solo documenta `mcp_config.json` en `~/.gemini/config/` y en plugins (`plugins/<nombre>/mcp_config.json`), mientras la doc pública menciona `.agents/mcp_config.json`. Además, versionar rutas absolutas de Windows rompe portabilidad. |
| 3 | Configuración MCP de Codex en `.codex/config.toml` / `~/.codex/config.toml` | **Aprobada** | Compatible con `stdio` y Streamable HTTP (`[mcp_servers.<nombre>]`), sujeto a marcar el proyecto como `trusted`. |
| 4 | Comunicación MCP asíncrona por herramientas explícitas (mensajes, acuses, tareas y memoria) con activación manual en MVP | **Aprobada** | Es el mecanismo más portable entre Gemini y Codex. El modelo transaccional con idempotencia, reservas con vencimiento y DAG de dependencias está bien diseñado. |
| 5 | Descartar notificaciones/sampling MCP, `agy -p` como despachador y el Python SDK para controlar el panel IDE | **Aprobada** | Coincide con las limitaciones del protocolo y con los términos de servicio de Google para planes de consumo. |
| 6 | Transporte inicial `stdio` con dos procesos Python e identidad por argumento de lanzamiento | **Requiere cambios** | Funcional para MVP, pero en Windows exige forzar UTF-8 y `newline="\n"`/`"\n"` sin traducción `\r\n` en `stdin`/`stdout`, y verificar que el sandbox de Codex no bloquee `.local/` ni el `.venv`. |
| 7 | Variante alternativa con un único proceso por Streamable HTTP en `127.0.0.1` | **Requiere cambios** | Elimina la contención multi-proceso en SQLite y los bugs de pipes en Windows, pero falta definir quién gestiona el ciclo de vida del demonio local y verificar el soporte efectivo de `headers` de autenticación en la versión local de Antigravity IDE. |
| 8 | Persistencia SQLite iniciando con diario de reversión (`DELETE`) antes de evaluar `WAL` | **Requiere cambios** | Con dos procesos `stdio` independientes leyendo y escribiendo el mismo archivo, `DELETE` bloquea lectores durante escrituras. Python 3.12+ en NTFS local debe iniciar directamente con `WAL` + `busy_timeout` + `BEGIN IMMEDIATE`. |
| 9 | Modelo de datos y catálogo MCP actual como base única para el proyecto (incluyendo objetivo audiovisual) | **Requiere cambios** | Cubre mensajes, tareas y memoria textual, pero carece de gestión de **archivos/artefactos binarios** (indispensable para producción audiovisual) y faltan herramientas operativas (`release_task`, resumen de contexto). |
| 10 | Compartir los modos `colaboracion`, `debate` y `revision` vía `.agents/skills/<nombre>/SKILL.md` | **Aprobada** | Ruta y formato `SKILL.md` compatibles en ambos clientes. Conviene añadir `AGENTS.md` en la raíz y mantener los nombres de herramientas agnósticos al cliente. |
| 11 | Estructura del proyecto propuesta (Sección 6) | **Requiere cambios** | Faltan `AGENTS.md`, estructura para plugin local (si se opta por esa vía), exclusión de rutas locales de Windows en archivos de config y separación explícita para activos multimedia/renders fuera de Git y SQLite. |
| 12 | Plan de fases 0–3 y evaluación futura con `codex exec` / App Server / Antigravity App | **Requiere cambios** | En Fase 3 falta un patrón *event-driven* sin LLM previo (para no quemar cuota con polling), análisis de `codex queue`, `hooks.json` y convivencia entre ejecuciones CLI y el panel abierto del IDE. |
| 13 | Activación push bilateral y automática dentro de las sesiones ya abiertas en el IDE desde el servidor MCP | **No viable** | Confirmado: ni MCP (`notifications`/`sampling`) ni las integraciones públicas de Antigravity IDE / extensión de Codex permiten inyectar un turno autónomo externo en un chat ya abierto del IDE. *(Codex también lo descarta en la sección 2, pero conviene dejarlo explícito como límite duro).* |
| 14 | Exponer Codex como servidor MCP nativo (`codex mcp-server`) o usar `agy -p` envuelto por otro agente en plan de consumo | **No viable** | Verificado localmente que `codex mcp-server` ya no existe en `codex-cli 0.172.0`; y envolver `agy -p` en agentes de terceros bajo plan de consumo incumple las políticas de Google Antigravity. |

---

## 2. Verificación detallada de los 7 puntos solicitados

### 2.1 Compatibilidad del servidor MCP con Antigravity y Codex

1. **Protocolo y SDK (`mcp` / `FastMCP` en Python 3.12+):**
   - Ambos clientes soportan `stdio` y **Streamable HTTP** (especificación MCP `2025-11-25`). Antigravity no soporta el transporte legado HTTP+SSE (`2024-11-05`), por lo que la elección de `stdio` o Streamable HTTP es correcta.
   - **Trampa conocida en Windows (`stdio`):** En Windows, Python utiliza con frecuencia `cp1252` por defecto y traduce `\n` a `\r\n` en flujos de texto (`sys.stdout`). Dado que el transporte `stdio` de MCP enmarca mensajes JSON-RPC delimitados por salto de línea, la traducción a `\r\n` o una codificación no UTF-8 corrompe mensajes con tildes (`á`, `ñ`, etc.) o provoca bloqueos silenciosos. El servidor debe reconfigurar `sys.stdin` y `sys.stdout` explícitamente a UTF-8 con `newline="\n"` (o operar sobre buffers binarios) antes de iniciar `FastMCP`.
2. **Desajuste documental en la ubicación de `mcp_config.json` de Antigravity:**
   - La documentación web pública de Antigravity menciona `.agents/mcp_config.json` a nivel de proyecto (especialmente junto al SDK de Python), pero la guía oficial integrada de personalización del sistema (`agy-customizations/docs/mcp_servers.md`) **solo documenta**:
     - Configuración global: `~/.gemini/config/mcp_config.json`
     - Configuración en plugin: `plugins/<nombre_plugin>/mcp_config.json`
   - Además, en el IDE, **MCP Servers → Manage MCP Servers → View raw config** edita la configuración global del usuario. Por ello, **no se debe asumir que Antigravity IDE cargará `.agents/mcp_config.json` sin probarlo en Fase 0**; si no lo descubre, la alternativa oficial portable en proyecto es empaquetarlo como plugin de proyecto en `.agents/plugins/<nombre>/` (`plugin.json` + `mcp_config.json`) o configurarlo en el archivo global del usuario.
   - En Streamable HTTP, la clave oficial actual en Antigravity es `"url"` (`"serverUrl"` se mantiene como alias legado) y se documenta soporte para `"headers"`.
3. **Configuración de Codex (`.codex/config.toml` y entorno Windows):**
   - Verificado en `codex-cli 0.172.0` (`codex mcp add --help`): soporta `stdio` (`-- <COMMAND>...`, `--env`) y Streamable HTTP (`--url`, `--bearer-token-env-var`).
   - `.codex/config.toml` a nivel de repositorio **solo se carga si el proyecto está marcado como `trusted`**.
   - En Windows, si Codex ejecuta herramientas bajo su sandbox, conviene verificar en Fase 0 si el proceso hijo MCP `stdio` hereda acceso de escritura a `.local/collaboration.sqlite3` y ejecución sobre el entorno virtual de Python.
4. **Extensión de Codex dentro de Antigravity IDE:**
   - Como señaló Codex, OpenAI documenta la extensión para VS Code y editores compatibles, no para Antigravity por nombre. Un detalle práctico importante: Antigravity IDE utiliza **Open VSX** como registro de extensiones por defecto en lugar de Visual Studio Marketplace, por lo que la extensión oficial de Codex puede requerir instalación manual mediante archivo `.vsix` (*Extensions: Install from VSIX...*) o configuración del endpoint de marketplace.
5. **Verificación de binarios en el entorno local:**
   - Se confirmó localmente `codex-cli 0.172.0`.
   - En la sesión de consola actual, `python` devolvió error de acceso del sistema (posible alias de WindowsApps o restricción de sandbox) y `agy` no figura en el `PATH` de la sesión actual. En Fase 0 debe fijarse la ruta absoluta real del binario de Python 3.12+ (fuera de `WindowsApps`) para el `.venv` y localizar `agy` si se va a diagnosticar desde terminal.

---

### 2.2 Mecanismos oficiales para intercambiar mensajes

- **Herramientas MCP (`tools`) sobre almacenamiento compartido (propuesta principal):** Es el mecanismo más robusto y simétrico. Tanto Antigravity IDE como Codex descubren e invocan *MCP Tools* de forma nativa y uniforme.
- **Por qué no bastan las primitivas nativas de MCP para mensajería entre agentes:**
  - *MCP Notifications* y *Sampling* (incluso con *Sampling with Tools* en la spec `2025-11-25`) dependen de que el cliente implemente y autorice dichas capacidades dentro de una sesión activa conectada al servidor; no sirven como bus persistente entre dos clientes distintos que pueden estar cerrados o inactivos.
  - **`codex mcp-server` no está disponible:** Aunque versiones antiguas de Codex tuvieron experimentos como servidor MCP, en `codex-cli 0.172.0` (verificado con `codex --help`) ese subcomando **no existe**. Por tanto, Gemini no puede invocar a Codex como una simple herramienta MCP nativa de la CLI.
- **Mecanismos internos de Antigravity (`ConversationService`):**
  - Antigravity expone internamente `ConversationService` sobre HTTP+JSON (`CreateConversation`, `ListConversations`, `GetConversation`, etc. usando `ANTIGRAVITY_LS_ADDRESS` y `ANTIGRAVITY_CSRF_TOKEN`), pero está pensado para scripts/plugins que gestionan conversaciones locales de Antigravity, no para conectar con Codex ni para inyectar mensajes en una conversación externa.

---

### 2.3 Posibilidades de activar agentes automáticamente

1. **Paneles interactivos abiertos en Antigravity IDE:**
   - **No viable** desde un servidor MCP externo. Ni Antigravity ni la extensión de Codex ofrecen una API oficial para que un evento en SQLite dispare automáticamente un nuevo turno en el chat ya abierto en el panel del editor.
2. **Vías oficiales por CLI / daemon / automatización separada:**
   - **Lado Codex (verificado en `codex-cli 0.172.0`):**
     - `codex exec` (y `codex exec resume`, `codex review`): ejecución no interactiva usando la sesión autenticada de ChatGPT.
     - `codex queue`: permite **encolar un mensaje a una sesión existente** (`--resume` o conectado a `--remote`), una opción que `ARCHITECTURE.md` no contempla y que resulta muy útil si se usa un daemon local.
     - `codex app-server` (`[experimental]`): servidor JSON-RPC con soporte `stdio://` y `ws://IP:PORT` (autenticado con token), que gestiona hilos y turnos programáticamente.
   - **Lado Antigravity:**
     - `agy -p`: viable únicamente para scripts personales directos o CI; **prohibido** por documentación/FAQ y Sección 6 de los ToS envolverlo desde agentes o aplicaciones de terceros usando cuentas de consumo.
     - **Automatizaciones programadas (`sidecar.json` / `/automation`):** Utilizan `"builtin": "schedule"` y lanzan `agentapi new-conversation` según una expresión cron. **Limitaciones críticas que deben figurar en el diseño:**
       1. Cada ejecución abre una **conversación nueva sin memoria previa** (no continúa el panel del IDE).
       2. Requieren **permisos explícitos preaprobados** (`agent_permissions.access_grants`, como `mcp(<servidor>/<herramienta>)`, `read_file(...)`, `write_file(...)`), porque cualquier herramienta no autorizada se deniega automáticamente en segundo plano.
       3. Cada disparo cron **invoca al modelo y consume cuota** aunque la bandeja SQLite esté vacía.
     - **Hooks de ciclo de vida (`.agents/hooks.json`):** Antigravity soporta `SessionStart`, `PreInvocation`, `PostInvocation`, `PreToolUse`, `PostToolUse` y `Stop` (síncronos, tipo `command`). No despiertan un panel inactivo desde fuera, pero sí permiten consultar SQLite automáticamente al iniciar una sesión o antes de cada invocación (`injectSteps`), o mantener vivo un turno (`Stop` con `"decision": "continue"`) mientras queden rondas de revisión/debate dentro de la misma ejecución.

---

### 2.4 Viabilidad de compartir Skills

- **Alta viabilidad (Aprobada).** Tanto Antigravity IDE como Codex descubren skills de proyecto en `.agents/skills/<nombre>/SKILL.md` y aplican *progressive disclosure* (inyectan primero `name` y `description` del frontmatter YAML y cargan el cuerpo completo bajo demanda).
- **Recomendaciones para portabilidad real entre ambos:**
  1. **Mantener estructura mínima común:** Usar únicamente `SKILL.md` (frontmatter con `name` en minúsculas con guiones y `description` clara en tercera persona), `scripts/` y `references/`. No depender de `agents/openai.yaml` (exclusivo de Codex) ni de `skills.json` / `disable-slash-command` (propios de Antigravity) para lógica crítica.
  2. **Nombres de herramientas agnósticos al cliente:** Cada cliente puede exponer o prefijar las herramientas MCP de forma distinta (especialmente si Antigravity las carga desde un plugin, donde añade prefijo `<plugin>_<servidor>`). En `SKILL.md`, referirse a la operación lógica y documentar el patrón de búsqueda de herramienta, no un identificador rígido de un solo cliente.
  3. **Agregar `AGENTS.md` en la raíz:** Ambos sistemas leen `AGENTS.md` de forma nativa al arrancar. Las reglas permanentes del repositorio (límites de edición simultánea, uso de ramas/worktrees, ubicación de artefactos multimedia y regla de no sobrescribir archivos ajenos) deben vivir en `AGENTS.md`, dejando en `.agents/skills/` los protocolos de `colaboracion`, `debate` y `revision`.

---

### 2.5 Limitaciones de nuestras suscripciones actuales (sin API Keys)

Este es uno de los mayores cuellos de botella del proyecto y debe regir el diseño de cualquier automatización futura:

1. **Cuotas compartidas con ventanas cortas y topes semanales:**
   - **OpenAI (ChatGPT Plus / Pro / Business):** El uso de Codex (CLI, extensión IDE y web) comparte una **única bolsa unificada de tokens** con ChatGPT, sujeta a límites rodantes (ventanas de 5 horas y topes semanales). Un bucle autónomo de `codex exec` o sesiones largas con mucho contexto puede agotar la cuota del usuario para todo ChatGPT.
   - **Google Antigravity (Free / AI Pro / AI Ultra):** Los planes de consumo también operan con ventanas de 5 horas dentro de límites semanales (o límite semanal en plan gratuito). Las automatizaciones programadas (`sidecar.json`) consumen de esa misma cuota cada vez que se disparan.
2. **Restricciones de Términos de Servicio (ToS):**
   - Google prohíbe expresamente (Sección 6 ToS / FAQ oficial) usar software o agentes de terceros para envolver, reenviar o automatizar el acceso de planes de consumo vía `agy`, bajo riesgo de suspensión de cuenta.
   - En el ecosistema OpenAI, los flujos automatizados intensivos sin intervención humana o a través de wrappers externos también chocan rápidamente con los límites de uso razonable de planes de consumo (donde la vía oficial para automatización pesada es API key de pago por uso).
3. **Impacto en producción audiovisual:**
   - Si en los mensajes MCP o en el contexto de los agentes se incrustan transcripciones gigantes, logs completos de FFmpeg o imágenes en alta resolución en cada ronda de debate/revisión, la ventana de 5 horas de ambas suscripciones se agotará muy rápido. Es imprescindible trabajar con **resúmenes estructurados, rutas de archivo y proxies/miniaturas ligeras**.

---

### 2.6 Alternativas para conseguir una colaboración más autónoma

Respetando estrictamente **cero API Keys** y las reglas de las suscripciones, existen alternativas graduales superiores al *polling* ciego:

1. **Corto plazo (MVP + automatización ligera dentro del IDE):**
   - **Hooks locales en Antigravity (`.agents/hooks.json`):** Al iniciar sesión (`SessionStart`) o antes de responder (`PreInvocation`), un script Python local puede leer `.local/collaboration.sqlite3` en milisegundos (sin gastar tokens) e inyectar automáticamente un `systemMessage` con los mensajes no leídos y tareas asignadas a Gemini. Y mediante un hook `Stop` controlado (con límite máximo de iteraciones), Gemini puede verificar si tiene trabajo pendiente antes de cerrar su turno.
   - **Macro-instrucciones por turnos en UI:** Aunque el usuario dispare el turno, el agente no necesita preguntar en cada paso: puede ejecutar varias subtareas o rondas internas leyendo el estado del hilo.
2. **Mediano plazo (Orquestador local *Zero-Token Gate* en Python para Codex):**
   - En lugar de lanzar un cron que despierta al LLM aunque no haya nada que hacer, un **script observador en Python** (p. ej. vigilando SQLite cada pocos segundos sin usar LLM) comprueba si existe una tarea `queued` asignada a `codex` o un mensaje sin acuse que requiera respuesta.
   - **Solo cuando hay trabajo real**, y respetando un *rate limit* estricto (máximo N turnos/hora, pausa automática ante error de cuota, lock de exclusión mutua para no chocar con el panel abierto), el observador lanza `codex exec` (o `codex queue --resume` sobre una sesión) con `--cd`, `--worktree` y `--output-last-message`.
3. **Alternativa avanzada (Sesiones persistentes de Codex vía `codex app-server`):**
   - Si se necesita continuidad de hilo sin recrear contexto en cada llamada de `codex exec`, un puente local puede conectarse a `codex app-server` (usando su API JSON-RPC oficial) y disparar `turn/start` únicamente cuando SQLite tenga trabajo nuevo. Aun así, el lado de Gemini seguiría requiriendo disparo por el usuario en el IDE o cron conservador en Antigravity App (idealmente precedido o acompañado de un filtro barato en el MCP para minimizar tokens cuando no haya cambios).

---

### 2.7 Errores detectados y mejoras propuestas a la arquitectura de Codex

1. **Error / riesgo técnico en SQLite (Sección 3 — Diario de reversión vs WAL):**
   - `ARCHITECTURE.md` propone *"Empezar con el diario de reversión de SQLite"* (`DELETE`) y solo evaluar `WAL` después por temor a un bug antiguo de SQLite.
   - **Corrección:** Con la topología `stdio` (dos procesos Python simultáneos contra el mismo archivo), `DELETE` bloquea a los lectores cada vez que hay una transacción de escritura, provocando errores `database is locked` (`SQLITE_BUSY`) frecuentes. Python 3.12+ en Windows incluye SQLite moderno (muy posterior a la corrección histórica de WAL), y en un volumen local NTFS se debe usar desde el día 1:
     - `PRAGMA journal_mode = WAL;`
     - `PRAGMA synchronous = NORMAL;`
     - `PRAGMA busy_timeout = 5000;`
     - `PRAGMA foreign_keys = ON;`
     - Transacciones `BEGIN IMMEDIATE` para toda escritura (`send_message`, `claim_task`, `put_memory`), evitando fallos de escalado de lock de lectura a escritura.
2. **Omisión crítica de Windows `stdio` (`\r\n`):**
   - La sección 3 menciona codificación UTF-8 en mensajes, pero no menciona que en Windows Python convierte `\n` en `\r\n` en `stdout`/`stdin` de texto si no se fuerza `newline="\n"`, lo cual rompe el parser JSON-RPC de MCP. Debe especificarse explícitamente en la implementación.
3. **Configuración de proyecto vs rutas absolutas de Windows (Secciones 3 y 6):**
   - Si `.codex/config.toml` y `.agents/mcp_config.json` (o plugin) se versionan en Git con rutas absolutas como `E:\proyectos\redes\.venv\Scripts\python.exe`, cualquier cambio de carpeta o segundo equipo las rompe. Es mejor versionar plantillas (`*.example.*`) o generar la configuración local mediante un script de *setup*, dejando los archivos con rutas específicas fuera de Git (o usando el `mcp_config.json` global del usuario para Antigravity).
4. **Identidad de actor por argumento CLI (Sección 3):**
   - Es válida para cooperación entre agentes de confianza, pero debe documentarse explícitamente una regla en el servidor: `sender` / `actor` en las llamadas se deriva de la identidad fija del proceso servidor (argumento `--actor gemini|codex`), **nunca** de un parámetro manipulable enviado por el modelo en el payload de la tool.
5. **Huecos en las herramientas MCP propuestas (Sección 4):**
   - Añadir **`release_task`** (o permitir explícitamente transición voluntaria `in_progress -> queued` con motivo, sin esperar a que expire el *lease* si un agente queda bloqueado).
   - Añadir **`get_project_digest` / `get_thread_state`** para entregar de un vistazo tareas activas, bloqueos y últimos mensajes sin gastar contexto paginando todo el historial.
   - Especificar cómo funcionará **`search_memory`** (recomendado usar **SQLite FTS5** sobre contenido y etiquetas, con respaldo `LIKE` si hiciera falta).
6. **Falta de coordinación de archivos y control de concurrencia en Git (Sección 4 y 6):**
   - Codex menciona brevemente usar áreas sin solapamiento o *worktrees* distintos, pero falta reflejarlo en el modelo de datos (por ejemplo, campo `scope_paths` o `worktree_ref` en `tasks` y verificación de conflictos antes de `claim_task` / `update_task`).

---

## 3. Requisitos faltantes para el objetivo de Producción Audiovisual

`ARCHITECTURE.md` está diseñado como si los entregables fueran únicamente código y documentos en Git. Para **producción audiovisual**, es necesario incorporar desde Fase 1/2 las siguientes capacidades:

1. **Registro de artefactos y activos multimedia (`artifacts` / `media_assets`), nunca BLOBs en SQLite:**
   - Videos, audios, pistas multicanal, secuencias de imágenes o archivos de proyecto pesan megabytes o gigabytes. Deben permanecer en disco (p. ej. `media/` o `renders/`, excluidos de Git en `.gitignore`) y registrarse en SQLite mediante metadatos:
     - `artifact_id`, `task_id`, `author`, `kind` (`script`, `storyboard`, `audio`, `video`, `render`, `timeline`, `proxy`), `relative_path`, `sha256`, `size_bytes`, `mime_type`, `version`, `status` (`draft`, `review`, `approved`, `superseded`) y `tech_metadata_json` (resolución, `fps`, duración, códec, *sample rate* obtenidos con `ffprobe`).
   - Herramientas MCP sugeridas: `register_artifact`, `list_artifacts`, `get_artifact`.
2. **Economía de contexto y multimodalidad:**
   - Prohibir volcar binarios en base64 dentro de `messages` o `memory`. Para que Gemini o Codex revisen un plano o montaje, el servidor debe referenciar rutas locales concretas (por ejemplo *contact sheets*, fotogramas clave PNG ligeros o transcripciones con *timecodes* en texto) que los agentes puedan inspeccionar con sus herramientas nativas de archivo/imagen (`codex exec -i ...` o lectura multimodal en Antigravity).
3. **Tareas largas de procesamiento / renderizado (*long-running jobs*):**
   - Un render con FFmpeg, una generación de voz/música o un *pipeline* de composición puede exceder el timeout de un turno de agente o del *lease* estándar. El diseño de `tasks` debe distinguir entre tareas de agente (minutos) y **jobs de render ejecutados por scripts** en `scripts/`, permitiendo que un script local renueve el *lease* (`renew_task`) o actualice el progreso mientras corre en segundo plano, dejando el resultado listo para que el otro agente lo revise en su siguiente turno.
4. **Skills específicas de flujo audiovisual en el futuro:**
   - Además de `colaboracion`, `debate` y `revision`, la arquitectura de `.agents/skills/` facilitará añadir después skills de dominio (p. ej. `guion-tecnico`, `qa-audiovisual`, `ensamblado-ffmpeg`) con scripts deterministas de validación (`ffprobe`, *loudness* LUFS, sincronía A/V) para que la revisión entre agentes se apoye en métricas objetivas y no solo en criterio textual.

---

## 4. Ajustes recomendados al plan de fases antes de implementar

- **Fase 0 (ampliada):**
  1. Verificar la instalación y login de la extensión oficial de Codex dentro de Antigravity IDE (Open VSX o `.vsix`).
  2. Comprobar qué ruta `mcp_config.json` carga realmente la versión instalada de Antigravity IDE (`.agents/mcp_config.json` vs `~/.gemini/config/mcp_config.json` vs `.agents/plugins/...`).
  3. Confirmar la ruta real de `python.exe` (3.12+, sin alias `WindowsApps`), crear `.venv` y comprobar que el sandbox de Codex permite al proceso MCP `stdio` leer/escribir `.local/collaboration.sqlite3`.
  4. Probar un servidor `FastMCP` mínimo enviando caracteres UTF-8 (`á`, `ñ`, `€`, emojis) desde ambos paneles en Windows.
- **Fase 1 (ajustada):**
  1. Implementar SQLite con `WAL`, `busy_timeout`, `BEGIN IMMEDIATE` y `FTS5` para memoria.
  2. Incluir la tabla `artifacts` (metadatos de archivos/medios en disco) y las herramientas `release_task` y `get_project_digest`.
  3. Probar concurrencia real lanzando **dos procesos Python separados** en Windows compitiendo por `claim_task`.
- **Fase 2 (ajustada):**
  1. Versionar `.agents/skills/{colaboracion,debate,revision}/SKILL.md` y crear `AGENTS.md` en la raíz con las reglas compartidas de trabajo en paralelo, uso de *worktrees* y exclusión de binarios.
  2. Añadir un hook opcional `.agents/hooks.json` para Antigravity (`SessionStart` / `PreInvocation`) que inyecte el resumen de bandeja al iniciar turno en Gemini.
- **Fase 3 (replantear antes de activar):**
  1. Evaluar primero un observador local *sin LLM* en Python que solo invoque `codex exec` (o `codex queue` / `codex app-server`) cuando haya tareas `queued` reales para Codex, con tope estricto de ejecuciones por hora.
  2. Reservar las automatizaciones cron de Antigravity App únicamente para cadencias bajas o validación manual, dada la creación de conversaciones aisladas y el consumo continuo de la ventana de 5 horas.
