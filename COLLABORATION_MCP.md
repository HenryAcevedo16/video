# Servidor MCP de colaboración

La Fase 1 usa Python 3.13.14, FastMCP 1.30.0 y SQLite de la `.venv` validada. La base principal está en el esquema 3 y el registro global `collaboration` está instalado en Codex y Gemini. La prueba nativa de aceptación empieza tras reiniciar Antigravity. [Informe de integración](PHASE_1_INTEGRATION_REPORT.md) · [Protocolo de aceptación](PHASE_1_ACCEPTANCE_TEST.md) · [Referencia de herramientas](MCP_TOOLS_REFERENCE.md)

Para una base temporal dentro del proyecto, elige una ruta nueva bajo `.local`.

```powershell
.\.venv\Scripts\python.exe -B collaboration_server.py --database .local/auditoria.sqlite3 --init
```

El servidor usa `.local/collaboration.sqlite3` dentro de la raíz del proyecto e independientemente del directorio de arranque del cliente. Ambos registros globales fijan la misma raíz absoluta con `--project-root`, el intérprete de `.venv` y su propio `--actor`. `--database` permite seleccionar otro archivo por ruta relativa a la raíz. El registro en el cliente se llama `collaboration` y el servidor anuncia `studio_collaboration` en MCP. Las plantillas usan `PROJECT_ROOT` como marcador para una ruta absoluta con barras `/`. [Codex](config/examples/codex-collaboration.toml) · [Gemini](config/examples/gemini-collaboration.json)

## Flujo de trabajo

- `send_message` toma `recipient`, `content` y, para una respuesta, el `conversation_id` existente. `read_inbox` devuelve mensajes sin leer por defecto, en orden de recepción. Usa `next_cursor` como `after` para continuar una página. Envía los IDs procesados en `acknowledge_ids` para marcarlos como leídos. `unread_only=false` recupera el historial.
- `create_task` acepta prioridad, dependencias ya existentes, conversación y ámbitos de escritura. `scope_paths` declara archivos o directorios, incluso si están por crearse. Cuando se usa `worktree_ref`, debe ser una carpeta relativa dentro del proyecto y los ámbitos se interpretan relativos a ella.
- `claim_task` elige por mayor prioridad y luego por antigüedad. También acepta un ID explícito y su revisión esperada. Devuelve la tarea y un token de reserva. Una respuesta con `task=null` indica que no hay una candidata disponible para esa llamada. Las reservas vencidas se recuperan al reclamar. Una tarea con rutas inválidas queda en `blocked` con motivo e historial. Repara la ruta original y vuelve a reclamarla.
- `list_tasks` permite consultar páginas por estado, autor, titular o conversación. `get_task_status` muestra si la reserva venció y puede incluir su historial. `renew_task` solo acepta una reserva vigente del titular. Usa la nueva revisión para registrar, renovar, liberar o completar. Completar publica el resumen dentro de la misma transacción.
- `save_memory` guarda contenido, categoría y fuente. `search_memory` combina términos literales con FTS5, aunque aparezcan en campos distintos, y aplica una comprobación literal acotada para símbolos y emojis.
- `register_artifact` recibe una ruta relativa a la raíz del proyecto, incluso si el archivo pertenece a un worktree. Debe existir y quedar dentro del ámbito de una tarea reservada. El servidor calcula SHA-256 desde el archivo. Si el cliente suministra una huella, la compara antes de registrar. Incrementa la versión al publicar contenido diferente. Mantén en disco el archivo correspondiente a cada versión. Ambos actores pueden consultar esos metadatos mediante `get_artifact` y `list_artifacts`.
- Para reintentar una mutación tras perder la respuesta, usa el mismo `request_id` y los mismos argumentos. Usa otro ID para una nueva operación, incluida una nueva búsqueda de tarea después de una respuesta vacía. Una repetición devuelve la respuesta original. Consulta el estado antes de seguir usando una reserva recuperada.
- `get_project_digest` reúne contadores y candidatos en hasta 4 KiB de JSON UTF-8 compacto. Una candidata puede quedar bloqueada por un ámbito activo al reclamarla.

## Respaldo y verificación

Con el directorio de destino existente, el respaldo en línea genera un archivo nuevo y comprueba integridad y claves foráneas. La restauración requiere una ruta de destino nueva. Estos comandos usan el almacén de auditoría. Para abrir una restauración, arranca ambos procesos con esa misma ruta.

```powershell
.\.venv\Scripts\python.exe -B collaboration_server.py --database .local/auditoria.sqlite3 --backup .local/auditoria-respaldo.sqlite3
.\.venv\Scripts\python.exe -B collaboration_server.py --database .local/auditoria-restaurada.sqlite3 --restore .local/auditoria-respaldo.sqlite3
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

La aceptación nativa comprueba mensajería Unicode, una tarea de Codex completada por Gemini, memoria y artefacto de Gemini revisados por Codex y persistencia en ambos paneles después de reiniciar Antigravity. Las conversaciones `DIAG-F1-2-PRE-*` pertenecen al diagnóstico previo. El respaldo exacto del esquema 2 y el procedimiento de recuperación figuran en el informe. [Protocolo de aceptación](PHASE_1_ACCEPTANCE_TEST.md) · [Recuperación](PHASE_1_INTEGRATION_REPORT.md#recuperación)
