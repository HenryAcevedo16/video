# Referencia de herramientas MCP · Fase 1.1

El servidor `studio_collaboration` ofrece 15 herramientas por JSON-RPC `stdio` con UTF-8 y delimitador LF. El proceso fija la identidad mediante `--actor codex` o `--actor gemini`. Ambos comparten la base del proyecto. Los permisos de disco corresponden a la cuenta local de Windows.

## Convenciones

- Cada ejemplo muestra `arguments` de una llamada `tools/call`. Los IDs y tokens son ilustrativos. Las respuestas de éxito son objetos JSON en `structuredContent`. Los errores de herramienta llevan `isError=true` y un mensaje en `content`.
- El esquema raíz de cada herramienta declara `additionalProperties: false`. El validador del SDK rechaza campos desconocidos, tipos incompatibles y argumentos requeridos ausentes antes de ejecutar la herramienta. Los campos `author` en las dos listas son filtros de lectura. `metadata` admite claves JSON propias.
- Los argumentos sin valor por defecto son obligatorios. Los valores `null` indicados pueden omitirse. `limit` acepta enteros de 1 a 100. Las listas con `offset` empiezan en 0 y devuelven `next_offset` o `null`. Conserva los filtros entre páginas. Una consulta nueva lee el estado actual y cambios entre páginas pueden desplazar resultados.
- Cada mutación que acepte `request_id=null` puede recibir un ID de reintento no vacío. Repetirlo con el mismo actor, operación y argumentos devuelve el resultado original. Reutilizarlo con otros argumentos da error. Una respuesta histórica de reserva no acredita su vigencia. Usa un ID nuevo para volver a evaluar una tarea.
- Los IDs generados son cadenas y las fechas son UTC. Los roles de consulta de metadatos y memoria son compartidos por los dos actores. La bandeja y las operaciones de escritura bajo reserva tienen controles específicos.

## Mensajes

| Herramienta | Argumentos | Respuesta y permisos | Errores específicos |
| --- | --- | --- | --- |
| `send_message` | `recipient`, `content`, `conversation_id=null`, `request_id=null` | Objeto Mensaje. El servidor firma con el actor del proceso. Si se omite la conversación, crea un ID. | Destinatario distinto de `codex` o `gemini`, o contenido, conversación explícita o ID de reintento en blanco. |
| `read_inbox` | `limit=20`, `unread_only=true`, `after=0`, `conversation_id=null`, `acknowledge_ids=null` | `{messages, next_cursor}` en orden de secuencia. El cursor se pasa como `after`. Selección y acuses se limitan a mensajes del destinatario del proceso. Un ID ajeno, desconocido o ya acusado no altera filas. Los acuses se aplican por ID antes del listado. | Cursor negativo o más de 100 IDs de acuse. |

**Mensaje** incluye `id`, `sequence`, `sender`, `recipient`, `created_at`, `content`, `conversation_id`, `read_at` e `is_read`.

| Herramienta | Ejemplo |
| --- | --- |
| `send_message` | `{"recipient":"gemini","content":"Revisa la entrega 🎬","request_id":"entrega-01"}` |
| `read_inbox` | `{"acknowledge_ids":["id-mensaje"],"unread_only":false,"conversation_id":"id-hilo","limit":10}` |

## Tareas y reservas

| Herramienta | Argumentos | Respuesta y permisos | Errores específicos |
| --- | --- | --- | --- |
| `create_task` | `title`, `description=""`, `priority=0`, `dependencies=null`, `scope_paths=null`, `worktree_ref=null`, `conversation_id=null`, `request_id=null` | Objeto Tarea en `pending` y revisión 1. Cualquiera de los actores puede crear. El servidor fija el autor. `worktree_ref` es un directorio relativo a la raíz y, si se indica, los ámbitos son relativos a ese directorio. | Título o conversación explícita en blanco, prioridad fuera de entero de 32 bits, dependencia inexistente, ruta o worktree inválido. |
| `claim_task` | `task_id=null`, `lease_seconds=900`, `expected_revision=null`, `request_id=null` | `{task, lease_token}`. Sin ID elige por mayor prioridad, fecha de creación e ID. Recupera reservas vencidas. Cualquiera puede reclamar una tarea elegible. Si ninguna procede ambos valores son `null`. Un reclamo explícito bloqueado por ruta incluye `path_issue`. | ID desconocido, revisión obsoleta, revisión sin ID o duración fuera de 1–86400 s. Una dependencia pendiente o un ámbito activo impiden el reclamo. |
| `renew_task` | `task_id`, `lease_token`, `expected_revision`, `lease_seconds=900`, `request_id=null` | `{task, lease_token}`. Solo el titular vigente puede renovar. Conserva el token, incrementa la revisión y fija el vencimiento al mayor entre el actual y la hora del servidor más la duración solicitada. | Reserva ajena, vencida o con token incorrecto, revisión obsoleta, duración fuera de 1–86400 s, ámbito inválido o ID desconocido. |
| `complete_task` | `task_id`, `lease_token`, `expected_revision`, `summary`, `request_id=null` | Objeto Tarea completado. Solo el titular vigente. Publica el resumen al autor de la tarea, o al otro actor si el titular también es autor, en la misma transacción. | Reserva, revisión, ID o ámbito inválido, o resumen en blanco. |
| `release_task` | `task_id`, `lease_token`, `expected_revision`, `request_id=null` | Objeto Tarea devuelto a `pending`. Solo el titular vigente. | Reserva, revisión o ID inválidos. |
| `get_task_status` | `task_id`, `include_events=false` | Objeto Tarea visible para ambos actores. `include_events=true` añade el historial en orden de revisión. | ID desconocido. |
| `list_tasks` | `status=null`, `author=null`, `claimed_by=null`, `conversation_id=null`, `limit=20`, `offset=0` | `{tasks, next_offset}`. Vista compartida, ordenada por prioridad descendente, fecha de creación e ID. Todos los filtros son exactos. | Estado, actor de filtro o paginación inválidos. |

**Tarea** incluye `id`, `title`, `description`, `priority`, `status`, `revision`, `author`, `created_at`, `updated_at`, `conversation_id`, `worktree_ref`, `claimed_by`, `expires_at`, `lease_expired`, `completion_message_id`, `dependencies`, `blocked_by`, `scope_paths` y `path_issue`. `blocked_by` enumera dependencias sin completar. Si se solicita el historial, cada `event` incluye `revision`, `actor`, `event`, `created_at` y `detail`.

El estado puede ser `pending`, `claimed`, `completed` o `blocked`. `blocked` indica la última incidencia de ruta detectada al reclamar. Tras reparar la ruta, un reclamo con un ID de reintento nuevo vuelve a comprobarla. Una reserva vencida aparece como `claimed` con `lease_expired=true` hasta el siguiente reclamo, que recupera las reservas vencidas. Al renovar, usa la revisión devuelta para las operaciones siguientes. El token se devuelve únicamente al reservar o renovar con éxito y mediante la repetición idempotente por ese mismo actor.

| Herramienta | Ejemplo |
| --- | --- |
| `create_task` | `{"title":"Revisar tokens","priority":20,"worktree_ref":"arbol-a","scope_paths":["design/tokens.json"]}` |
| `claim_task` | `{"task_id":"id-tarea","expected_revision":1}` |
| `renew_task` | `{"task_id":"id-tarea","lease_token":"token","expected_revision":2,"lease_seconds":1800}` |
| `complete_task` | `{"task_id":"id-tarea","lease_token":"token","expected_revision":3,"summary":"Verificado. Artefacto id-artefacto."}` |
| `release_task` | `{"task_id":"id-tarea","lease_token":"token","expected_revision":3}` |
| `get_task_status` | `{"task_id":"id-tarea","include_events":true}` |
| `list_tasks` | `{"status":"claimed","claimed_by":"gemini","limit":10,"offset":0}` |

## Memoria

| Herramienta | Argumentos | Respuesta y permisos | Errores específicos |
| --- | --- | --- | --- |
| `save_memory` | `content`, `category`, `source`, `request_id=null` | Objeto Memoria. Ambos actores pueden agregar entradas y el servidor fija el autor. | Contenido, categoría o fuente vacíos. |
| `search_memory` | `query`, `category=null`, `limit=20`, `offset=0` | `{results, next_offset}`. Consulta compartida. Categoría exacta si se indica. | Consulta en blanco, mayor de 256 caracteres, con más de 16 términos o grupos, con controles no espaciales o sustitutos Unicode, o página fuera de rango. El desplazamiento máximo es 10 000. |

**Memoria** incluye `id`, `author`, `category`, `created_at`, `source` y `content`.

La búsqueda separa términos de texto y grupos de símbolos. Todos deben coincidir en cualquiera de los campos indexados, `content`, `category` y `source`. El orden y la proximidad de las palabras son libres. FTS5 usa `unicode61` con búsqueda insensible a mayúsculas y con eliminación de diacríticos latinos. Las palabras se tratan como texto literal para FTS5. Los símbolos se comparan como subcadenas exactas con `instr` parametrizado. Para consultas con símbolos se comprueban hasta 1 000 candidatos recientes según el filtro de categoría y los términos FTS, si los hay. Una coincidencia anterior a esa ventana puede quedar fuera. Los resultados se ordenan por relevancia FTS y, en empates o búsquedas de solo símbolos, por recencia.

| Herramienta | Ejemplo |
| --- | --- |
| `save_memory` | `{"content":"Guión aprobado 🎬","category":"editorial","source":"acta 42"}` |
| `search_memory` | `{"query":"guion 42 🎬","category":"editorial","limit":5}` |

## Artefactos

| Herramienta | Argumentos | Respuesta y permisos | Errores específicos |
| --- | --- | --- | --- |
| `register_artifact` | `task_id`, `path`, `version`, `file_type`, `lease_token`, `expected_revision`, `metadata=null`, `sha256=null`, `request_id=null` | Objeto Artefacto. Solo el titular vigente y dentro del ámbito reservado. La ruta es relativa a la raíz del proyecto. El servidor comprueba el archivo y calcula SHA-256. Si se indica la huella, compara sin distinguir mayúsculas. `metadata` predetermina a un objeto vacío. | Ruta fuera de raíz o ámbito, archivo inexistente, irregular o cambiado durante el registro, huella distinta, versión ya registrada con otros datos, versión fuera de 1–2⁶³−1, `file_type` en blanco o reserva/revisión inválida. |
| `get_artifact` | `artifact_id` | Objeto Artefacto. Ambos actores pueden consultar metadatos registrados por cualquiera. La consulta usa el registro persistido. | ID desconocido. |
| `list_artifacts` | `task_id=null`, `author=null`, `file_type=null`, `limit=20`, `offset=0` | `{artifacts, next_offset}` para ambos actores, por fecha descendente e ID. Filtros exactos. Un filtro sin coincidencias devuelve una lista vacía. | Paginación o actor de filtro inválido. |

**Artefacto** incluye `id`, `task_id`, `task_revision`, `path`, `sha256`, `version`, `author`, `file_type`, `metadata`, `size_bytes` y `created_at`. Los medios permanecen en disco. Consultar los metadatos no abre el archivo.

| Herramienta | Ejemplo |
| --- | --- |
| `register_artifact` | `{"task_id":"id-tarea","path":"arbol-a/design/tokens.json","version":1,"file_type":"application/json","lease_token":"token","expected_revision":3,"metadata":{"revision_editorial":7}}` |
| `get_artifact` | `{"artifact_id":"id-artefacto"}` |
| `list_artifacts` | `{"task_id":"id-tarea","author":"codex","file_type":"application/json","limit":10}` |

## Resumen del proyecto

`get_project_digest` admite `{}`. Devuelve `{actor, unread, tasks, next_tasks}` dentro de 4 KiB de JSON UTF-8 compacto. `unread` corresponde al actor. `tasks` cuenta estados presentes y trata las reservas vencidas como pendientes. `next_tasks` devuelve candidatos pendientes o vencidos, sin dependencias pendientes ni incidencias de ruta registradas. Los ámbitos activos se comprueban durante el reclamo. Los argumentos extra producen el error de validación común.

## Referencias

- [Guía de operación](COLLABORATION_MCP.md)
- [Especificación MCP de herramientas](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)
- [Validación de llamadas en el SDK Python MCP 1.30.0](https://github.com/modelcontextprotocol/python-sdk/blob/v1.30.0/src/mcp/server/lowlevel/server.py)
- [Registro de herramientas FastMCP 1.30.0](https://github.com/modelcontextprotocol/python-sdk/blob/v1.30.0/src/mcp/server/fastmcp/server.py)
