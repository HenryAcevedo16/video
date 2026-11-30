# Informe de integración · Fase 1.2

**28 de noviembre de 2026, hora de Santo Domingo.** Base principal migrada y registro global verificado. Gemini emitió «Aprobado para integración» y el productor autorizó el respaldo, la migración y el registro. La prueba nativa posterior al reinicio concluyó con persistencia aprobada en ambos paneles y cierre autorizado por el productor. [Informe final](PHASE_1_FINAL_REPORT.md) · [Segunda auditoría de Gemini](GEMINI_PHASE_1_FINAL_AUDIT.md) · [27 pruebas verificadas](PHASE_1_FINAL_TEST_RESULTS.md) · [Protocolo de aceptación](PHASE_1_ACCEPTANCE_TEST.md)

## Base principal

Antes de migrar, la consulta de procesos encontró **0 procesos Python de colaboración**. Windows permitió abrir sin compartición el archivo principal y los archivos WAL y SHM que existían. Se repitió esa comprobación después del respaldo, antes de abrir la transacción de migración.

| Propiedad del respaldo anterior a la migración | Valor |
| --- | --- |
| Ruta | `.local/collaboration-v2-20261129T001417290073Z.sqlite3` |
| Fecha de archivo | 28 de noviembre de 2026, 20:14:17 AST (29 de noviembre, 00:14:17 UTC) |
| Tamaño | 114 688 bytes |
| SHA-256 | `8e0835e321a2fd1aedd609d88bb892bc473bdba66dd648486db4a86288b060db` |
| Mecanismo | API oficial `sqlite3.Connection.backup()`, vía `Database.backup_to`. El origen conservaba el esquema 2 al crear la copia. |
| Verificación | Esquema 2, `integrity_check=ok`, `foreign_key_check=[]`, conteos iguales al origen. Se restauró el respaldo en una ruta temporal y se repitieron los controles. |

Se aplicó `003_audit_corrections.sql` en una transacción `BEGIN IMMEDIATE`. Dentro de esa transacción se compararon los conteos y las filas por diferencias en ambos sentidos con el respaldo, usando las columnas originales. Tras confirmar se reabrió el almacén principal, con `user_version=3`, `journal_mode=wal`, `integrity_check=ok` y `foreign_key_check=[]`.

| Tabla | Esquema 2 antes | Esquema 3 tras migración |
| --- | ---: | ---: |
| `messages` | 0 | 0 |
| `tasks` | 0 | 0 |
| `task_dependencies` | 0 | 0 |
| `task_scopes` | 0 | 0 |
| `task_events` | 0 | 0 |
| `memory` | 0 | 0 |
| `artifacts` | 0 | 0 |
| `operation_receipts` | 0 | 0 |
| `memory_fts_data` | 2 | 2 |
| `memory_fts_idx` | 0 | 0 |
| `memory_fts_docsize` | 0 | 0 |
| `memory_fts_config` | 1 | 1 |
| `task_editorial_scopes` | — | 0 |

Las filas de las tablas anteriores coincidieron exactamente. Las de FTS eran internas. Los dos mensajes y dos recibos añadidos después corresponden exclusivamente al diagnóstico registrado abajo.

## Registro persistente

Ambos archivos contienen una sola entrada `collaboration`. El comando es `E:/proyectos/redes/.venv/Scripts/python.exe` y los argumentos son `-B E:/proyectos/redes/collaboration_server.py --project-root E:/proyectos/redes --actor <actor>`. Ambos procesos resuelven la misma base `E:/proyectos/redes/.local/collaboration.sqlite3`. El nombre que anuncia FastMCP en el protocolo es `studio_collaboration`.

| Cliente | Actor | Configuración global y respaldo |
| --- | --- | --- |
| Codex | `codex` | `~/.codex/config.toml`. Copia `config.toml.collaboration-20261129T001426505051Z.bak` junto al original, 519 bytes, SHA-256 `e85dc2cda54fb151be91e14d7e04d6a823a906116eb68c6e1578d0f4e711b2a5`. |
| Gemini | `gemini` | `~/.gemini/config/mcp_config.json`. Copia `mcp_config.json.collaboration-20261129T001426505051Z.bak` junto al original, 426 bytes, SHA-256 `e823409e1ecfb0d90f27f3d055b98f329b77703398e1a970a80693175a714808`. |

Las copias se verificaron byte a byte antes de los reemplazos atómicos. La comparación posterior del TOML y JSON con sus copias mostró que el único cambio estructural fue añadir `collaboration`. Fuera del proyecto, `codex mcp list --json` vio `collaboration` y `phase0`. `agy mcp list` vio `collaboration`, `github` y `phase0`.

## Comprobación previa al reinicio

Se iniciaron dos procesos stdio a partir de las entradas persistentes y con el directorio de trabajo fuera del proyecto. Ambos publicaron exactamente **15 herramientas**. `get_project_digest` confirmó `codex` y `gemini` de forma independiente. Cada proceso envió al otro un mensaje con `áñ€🎬`, lo recuperó el destinatario y quedó acusado. Se volvieron a iniciar los dos procesos y ambos mensajes siguieron accesibles en su historial. Todos los procesos de diagnóstico se cerraron al terminar.

- Conversación `DIAG-F1-2-PRE-20261129T001512069146Z`.
- Codex a Gemini `b32b38e4138e4658a9b02b476f071195`. Gemini a Codex `0cb28ce825734fe1857f881e0cd7a55c`.
- Ambos textos llevan el prefijo `[DIAGNOSTICO F1.2 PRE-REINICIO | IGNORAR]`. Quedaron dos mensajes leídos y dos recibos idempotentes, con cero tareas, memorias y artefactos. La integridad final fue correcta.

Esta comprobación corresponde a clientes stdio locales. Después se completó la aceptación nativa desde ambos paneles. El informe final consigna los veredictos y su evidencia. [Informe final](PHASE_1_FINAL_REPORT.md) · [Prueba de aceptación](PHASE_1_ACCEPTANCE_TEST.md)

## Recuperación

1. Si debes revertir, cierra Antigravity y confirma que la base principal, WAL y SHM están libres. Conserva una copia de seguridad del estado actual de los dos archivos de configuración y del almacén v3 con su WAL asociado si existe. Si el almacén v3 sigue legible, conserva también un respaldo SQLite en línea a una ruta nueva. Cualquier dato posterior a la migración queda en v3 y requiere una decisión explícita antes de operar otra vez con v2.
2. Retira únicamente la entrada `collaboration` de cada configuración activa y valida su sintaxis. Las copias globales pueden reemplazar los archivos activos cuando el único cambio desde la copia sea esa entrada. Si hubo otros cambios, conserva esas ediciones y usa las copias como referencia. Comprueba que `phase0` y los otros registros continúan visibles.
3. Comprueba la huella SHA-256 del respaldo v2 de este informe. Desde la raíz restaura el respaldo a una ruta nueva. Esta ruta queda disponible para verificación sin afectar la base principal.

   ```powershell
   .\.venv\Scripts\python.exe -B collaboration_server.py --database .local/collaboration-v2-restaurada.sqlite3 --restore .local/collaboration-v2-20261129T001417290073Z.sqlite3
   ```

4. Comprueba que la copia restaurada devuelve `user_version=2`, `integrity_check=ok`, `foreign_key_check=[]` y los conteos de la primera columna de la tabla. Si se necesita restaurar el nombre principal, con toda conexión cerrada aparta el archivo v3 y sus posibles `-wal` y `-shm` juntos a una carpeta de cuarentena, conservando sus nombres. Coloca la copia v2 verificada en `.local/collaboration.sqlite3` y verifica de nuevo. Arrancar el servidor actual volvería a aplicar la migración 003.
