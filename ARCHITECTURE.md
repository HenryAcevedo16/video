# Colaboración entre Gemini y Codex en Antigravity IDE

**Estado** · Propuesta para revisión por Gemini · 28 de noviembre de 2026

## 1. Decisión y viabilidad

Gemini y Codex pueden colaborar desde sus paneles actuales en Windows mediante un servidor MCP local en Python y una base SQLite compartida. Cada agente conserva el inicio de sesión oficial de su producto. El servidor almacena mensajes, tareas y memoria, y los agentes los consultan durante sus turnos. El MVP usa turnos iniciados por el usuario en ambos paneles y requiere cero claves de API, compras adicionales o servicios externos de coordinación.

| Superficie | Capacidad documentada | Aplicación en este diseño |
| --- | --- | --- |
| Gemini nativo de Antigravity IDE | Servidores MCP personalizados con `stdio` y Streamable HTTP. Configuración en `mcp_config.json`, accesible desde **MCP Servers → Manage MCP Servers → View raw config**. | Configuración de proyecto en `.agents/mcp_config.json` o configuración global en `~/.gemini/config/mcp_config.json`. La cuenta de Google se autentica en Antigravity. [MCP de Antigravity](https://antigravity.google/docs/mcp?tab=ide) · [Autenticación](https://antigravity.google/docs/install/) |
| Extensión oficial de Codex | Servidores MCP `stdio` y Streamable HTTP. Configuración compartida con la CLI y sesiones locales con inicio de sesión en ChatGPT. | Configuración en `.codex/config.toml` para un proyecto de confianza, o en `~/.codex/config.toml`. OpenAI documenta la extensión para VS Code y editores compatibles. La guía consultada no enumera Antigravity por nombre, así que la conexión desde esa combinación concreta se verifica en la fase 0. [MCP de Codex](https://learn.chatgpt.com/docs/extend/mcp?surface=cli) · [Extensión de IDE](https://learn.chatgpt.com/docs/codex/ide) · [Autenticación](https://learn.chatgpt.com/docs/auth) |

La comprobación local encontró `agy` **1.5.19** y `codex-cli` **0.172.0** en Windows. Se verificaron sus versiones y opciones de ayuda. Quedan pendientes la negociación MCP desde los dos paneles y la comprobación de las cuentas, cuotas y políticas efectivas. Las versiones de CLI tampoco identifican la versión de la extensión ni del IDE instalado.

## 2. Comunicación por MCP y activación de turnos

**Comunicación** significa que un agente, durante un turno, llama a una herramienta para dejar un mensaje o asignar una tarea. El servidor confirma la escritura en SQLite. El destinatario, cuando tenga un turno, consulta su bandeja, reclama la tarea y responde por el mismo canal. Funciona en ambas direcciones aunque los agentes se conecten en distintos momentos. La confirmación del servidor acredita persistencia. El acuse del destinatario acredita lectura.

**Activación** significa iniciar un turno de inferencia en un agente. En el MVP la inicia el usuario desde el panel destinatario con una instrucción como «Consulta tu bandeja y toma la siguiente tarea de este proyecto». No encontré una interfaz MCP oficial que convierta la llegada de un mensaje en un nuevo turno en cualquiera de esos paneles. Las notificaciones MCP pueden informar a un cliente conectado según sus capacidades. El *sampling* permite solicitar una generación al cliente que lo anuncie y bajo su control. Ninguno aporta por sí solo un mecanismo para abrir un turno en el otro panel. Las tareas del proyecto son registros de negocio propios, independientes de las capacidades opcionales del protocolo. [Transporte MCP](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports) · [Sampling MCP](https://modelcontextprotocol.io/specification/2025-11-25/client/sampling)

| Vía oficial | Alcance y decisión |
| --- | --- |
| `codex exec` | Puede iniciar una ejecución local independiente y reutilizar la autenticación guardada de la CLI. Es candidato para un consumidor local opcional de tareas de Codex, sujeto a la cuenta, cuotas y permisos vigentes. La escritura en la cola no crea esa ejecución por sí sola. [Modo no interactivo](https://learn.chatgpt.com/docs/non-interactive-mode) |
| Codex App Server | Su API pública permite iniciar o reanudar un hilo y ejecutar `turn/start` desde un cliente propio. Es una alternativa si se necesita gestión de hilos o eventos. Su existencia no acredita que un proceso externo pueda controlar el panel de Codex abierto en Antigravity. [Codex App Server](https://learn.chatgpt.com/docs/app-server) |
| `agy -p` | Inicia una ejecución independiente con las credenciales que obtuvo `agy` mediante inicio de sesión. Google documenta su uso en *scripts* directos y CI, y especifica que envolverlo en agentes o aplicaciones de terceros no está soportado en planes de consumo. El servidor y los agentes no invocarán `agy` para despachar tareas. [Modo headless](https://antigravity.google/docs/cli/headless/) · [FAQ de Google](https://antigravity.google/docs/faq#can-i-use-antigravity-cli-headless-mode-in-third-party-coding-agents-or-automate-account-switching) |
| ACP y automatizaciones de Google | `agy acp` es una integración oficial para editores cliente de ACP. No encontré una garantía de que sirva para activar el panel nativo desde este servidor. La automatización programada de **Antigravity App** es una opción futura si el usuario acepta esa superficie y se verifica que puede consultar el mismo MCP local con su cuenta. Sería consulta por horario en conversaciones nuevas, con latencia dependiente de la cadencia. [ACP de Antigravity](https://antigravity.google/docs/ide/extensions/acp/) · [Automatizaciones de Antigravity App](https://antigravity.google/docs/commands/automation) |
| SDK de Antigravity para Python | Para Gemini en la nube, la guía de autenticación programática describe Gemini API y Gemini Enterprise en Google Cloud. También admite modelos locales. Ninguna de esas vías documenta la activación del Gemini nativo del IDE con la suscripción personal desde el SDK. [Autenticación programática de Antigravity](https://antigravity.google/docs/install/#programmatic-authentication) |

La automatización bilateral por llegada de mensajes en los paneles existentes queda sin una vía oficial verificada. Una ampliación puede automatizar primero el lado Codex o ensayar sondeo nativo de Gemini en Antigravity App. Cada paso queda condicionado a la elegibilidad del plan y a las políticas reales de la cuenta. [Planes y excedentes de Antigravity](https://antigravity.google/docs/plans)

## 3. Arquitectura local en Windows

```text
Gemini en Antigravity IDE ── stdio ── proceso Python (gemini) ─┐
                                                            ├── SQLite local
Extensión Codex           ── stdio ── proceso Python (codex)  ─┘

Ambos clientes descubren el mismo catálogo .agents/skills/
```

**Transporte inicial.** Un solo servidor lógico, con el mismo paquete Python, contrato MCP y archivo SQLite. Con `stdio`, cada cliente arranca su propio proceso del servidor. Esta topología evita un puerto y permite asociar el actor a la configuración de lanzamiento de cada cliente. Si se requiere literalmente un único proceso, ambos clientes pueden apuntar a un servidor Streamable HTTP en `127.0.0.1`. Esa variante requiere verificar cabeceras del cliente y usar credenciales locales distintas por actor, validar `Origin` y limitar la escucha a loopback. Dichas credenciales pertenecen al servidor local. [Transporte MCP](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)

**Configuración.** Los dos clientes arrancan el `python.exe` del mismo entorno virtual mediante ruta absoluta, con argumentos separados, el identificador fijo del actor y la ruta absoluta del mismo archivo de base de datos. El servicio valida actor, destinatario y ámbito del proyecto. La identidad por lanzamiento sirve para atribución y control dentro del flujo entre agentes de confianza. Un proceso con permisos del mismo usuario de Windows puede acceder a los archivos de ese usuario. Codificación UTF-8 en mensajes y `stdout` reservado para MCP, con diagnósticos por `stderr`.

**Dependencias propuestas.** Windows nativo, Python 3.12 o superior en un entorno virtual, el SDK oficial de MCP para Python (`mcp`, con `FastMCP`) y `sqlite3` de la biblioteca estándar. Se fijará la versión del SDK tras probar ambos clientes. Usar un volumen local NTFS y permisos del usuario en el directorio de datos. Las sesiones de IA dependen de conectividad con OpenAI y Google, y el contenido recuperado por un agente puede incorporarse al contexto que procesa su proveedor. [SDK oficial de MCP](https://github.com/modelcontextprotocol/python-sdk) · [SQLite WAL](https://sqlite.org/wal.html)

**Persistencia y recuperación.** Transacciones breves, claves foráneas activadas por conexión y espera acotada ante bloqueo. Empezar con el diario de reversión de SQLite. Si las mediciones justifican WAL, verificar primero la versión de SQLite incorporada a Python y que incluya la corrección indicada por SQLite para concurrencia con varias conexiones. Las migraciones se ejecutan de forma controlada antes de abrir los clientes. Las copias se hacen con la API de respaldo de SQLite y se comprueba la restauración. [SQLite WAL](https://sqlite.org/wal.html) · [API de respaldo](https://sqlite.org/backup.html)

## 4. Datos y herramientas

| Datos persistentes | Herramientas MCP propuestas | Reglas |
| --- | --- | --- |
| `threads`, `messages`, `message_receipts` | `send_message`, `list_messages`, `ack_messages` | Envío en ambos sentidos. Cada mensaje lleva proyecto, hilo, emisor, destinatario, fecha UTC y referencia opcional a tarea y mensaje padre. Lectura paginada por cursor, con acuse explícito por destinatario. Un reintento con la misma clave de idempotencia devuelve el resultado ya registrado. |
| `tasks`, `task_dependencies`, `task_events` | `create_task`, `list_tasks`, `claim_task`, `renew_task`, `update_task` | Una tarea declara objetivo, responsable, dependencias, criterios de aceptación y referencia al entregable. El agente reclama una tarea lista en una transacción y recibe un identificador de reserva con vencimiento. Las actualizaciones verifican versión y reserva vigente. |
| `memory_entries`, `memory_revisions` | `search_memory`, `get_memory`, `put_memory` | Memoria por proyecto, con autor, fecha, versión y referencia al mensaje, tarea o evidencia. Guardar decisiones, hallazgos y convenciones. Las correcciones crean una revisión auditable y la versión esperada evita sobrescrituras concurrentes. |

Las tareas pasan de `queued` a `in_progress` y pueden terminar en `done`, `failed` o `cancelled`, o volver a `queued` tras una reanudación explícita. Una tarea `blocked` registra qué falta. El servidor rechaza ciclos en dependencias y solo permite reclamar tareas listas para el actor. Una reserva vencida permite recuperar la coordinación. Si la tarea pudo haber modificado archivos, se revisa el resultado anterior antes de reintentarlo. El cierre guarda resultado o evidencia. Cuando el cierre implique un mensaje de entrega, ambos se registran en la misma transacción.

El catálogo MCP expone operaciones del dominio con entradas validadas. Los mensajes y la memoria se tratan como datos, con origen consultable. El servidor carece de herramientas para ejecutar comandos, SQL arbitrario o leer credenciales. Si ambos agentes van a editar, las tareas asignan áreas sin solapamiento o utilizan *worktrees* distintos. Los cambios se revisan sobre referencias Git explícitas.

## 5. Modos y skills compartidas

| Modo | Flujo | Criterio de cierre |
| --- | --- | --- |
| Colaboración | Dividir el trabajo en tareas con responsables y dependencias. Publicar entregables y bloqueos en el hilo. | Se verifican los criterios de aceptación y se resumen los resultados y referencias. |
| Debate | Fijar una pregunta, criterios y límite de rondas. Cada agente presenta una postura propia y responde con evidencia. | Publicar acuerdos, discrepancias y evidencia. Si subsiste una decisión material, queda pendiente del usuario. |
| Revisión | Un agente entrega una versión identificable por commit, diff o revisión de documento. El otro publica hallazgos con evidencia, severidad cuando proceda y veredicto. | El autor corrige o responde. Los cambios relevantes se vuelven a revisar sobre la nueva versión. |

Cada modo tendrá una skill versionada en `.agents/skills/<nombre>/SKILL.md`, con `name`, `description`, protocolo de trabajo y ejemplos de uso de las herramientas. Los dos clientes documentan esa ruta de proyecto, de modo que comparten una sola copia en Git. El hilo y las tareas guardan el modo elegido y las referencias necesarias para recuperar contexto. La ejecución de una skill ocurre dentro de un turno. [Skills de Codex](https://learn.chatgpt.com/docs/build-skills) · [Skills de Antigravity IDE](https://antigravity.google/docs/skills?tab=ide)

## 6. Estructura propuesta

```text
ARCHITECTURE.md
pyproject.toml
.gitignore
.agents/
  mcp_config.json               # Configuración de Gemini para este proyecto
  skills/
    colaboracion/SKILL.md
    debate/SKILL.md
    revision/SKILL.md
.codex/
  config.toml                   # Configuración MCP de Codex para este proyecto
src/agent_collab/
  server.py                     # Entrada stdio y registro de herramientas
  collaboration.py              # Reglas de mensajes, tareas y memoria
  storage.py                    # Conexiones y transacciones SQLite
  migrations/001_initial.sql
tests/
  test_collaboration.py
.local/
  collaboration.sqlite3         # Datos de ejecución y respaldo fuera de Git
```

Las rutas absolutas específicas de Windows se rellenarán localmente en los archivos de configuración correspondientes. Las skills y el esquema se versionan. La base, sus archivos auxiliares y cualquier configuración local sensible se excluyen de Git.

## 7. Fases y criterios de aceptación

- **Fase 0 · Validar la integración en Windows.** Tras la revisión de esta propuesta, registrar las versiones del IDE y de la extensión, comprobar el inicio de sesión de ambos paneles con las cuentas actuales y verificar descubrimiento e invocación de una herramienta MCP local desde cada uno. Si la extensión en Antigravity falla, confirmar la misma integración con Codex CLI para aislar el problema. Ese resultado sería un diagnóstico, y la experiencia dentro del IDE seguiría pendiente.
- **Fase 1 · Construir el MVP manual.** Implementar SQLite, mensajes, acuses, tareas y memoria. Probar un envío y una respuesta en ambas direcciones, con un destinatario desconectado en el momento de la escritura. Reiniciar los procesos y verificar persistencia. Simular dos reclamaciones simultáneas y comprobar que solo una gana, y que los reintentos no duplican mensajes.
- **Fase 2 · Validar los tres modos.** Verificar que ambos clientes descubren las mismas skills. Ejecutar una colaboración con dependencias, un debate con cierre y una revisión cruzada de un entregable identificado. Comprobar recuperación de una tarea interrumpida y restauración de la base.
- **Fase 3 · Evaluar activación opcional.** Probar por separado la ejecución local de Codex con su sesión vigente y, si procede, el sondeo mediante automatización nativa de Antigravity App. Para cualquier consumidor automático, limitar concurrencia, duración e intentos, registrar cada ejecución y suspenderla si faltan permisos, sesión o cuota. Mantener excedentes desactivados para ajustarse al gasto de las suscripciones actuales. La automatización bilateral solo se incorpora si ambos lados superan las pruebas con una vía oficial aplicable a las cuentas efectivas.
