# Prueba de aceptación en Antigravity · Fase 1.2

**Estado · Fase 1 aprobada por el productor.** Codex y Gemini confirmaron independientemente **PERSISTENCIA APROBADA** tras reiniciar Antigravity y abrir conversaciones nuevas. [Informe final](PHASE_1_FINAL_REPORT.md) · [Informe de integración](PHASE_1_INTEGRATION_REPORT.md) · [Contrato MCP](MCP_TOOLS_REFERENCE.md)

## Preparación

1. Reinicia Antigravity y abre una conversación nueva en cada panel dentro del proyecto. En ambos, llama a `get_project_digest` del registro `collaboration`. Guarda los resultados con `actor=codex` y `actor=gemini`. Si falta el registro o la identidad difiere, detén la prueba y conserva evidencia del error del panel.
2. Elige un marcador único `RUN` usando letras, dígitos y guiones, por ejemplo `F12-PANEL-001`. Usa `ACEPTACION-<RUN>` como `conversation_id`, `aceptacion-<RUN>` como categoría de memoria y `.local/phase1-acceptance/<RUN>/evidencia.txt` como ruta de artefacto. Sustituye `<RUN>` en cada paso. Los mensajes `DIAG-F1-2-PRE-*` son del diagnóstico anterior.
3. Conserva los IDs y las revisiones devueltas. Usa claves de reintento con prefijo `<RUN>` y sufijo por operación si hace falta repetir una llamada. El token de reserva queda en el hilo de Gemini. La evidencia para el productor solo incluye IDs, revisiones, estados y huellas.

Todas las llamadas MCP de esta prueba se hacen con las herramientas nativas del panel bajo `collaboration`. La edición del archivo de evidencia se hace dentro del proyecto desde el panel de Gemini.

## Primera sesión de los paneles

| Orden | Panel | Llamada o acción | Comprobación |
| --- | --- | --- | --- |
| 1 | Codex | `send_message(recipient="gemini", conversation_id="ACEPTACION-<RUN>", content="[ACEPTACIÓN F1.2] áñ€🎬")`. | Devuelve un ID de mensaje, `sender=codex`, `recipient=gemini` y el Unicode exacto. |
| 2 | Codex | `create_task(title="[ACEPTACIÓN F1.2] Evidencia <RUN>", description="Gemini: registra la evidencia de la prueba de paneles", conversation_id="ACEPTACION-<RUN>", scope_paths=[".local/phase1-acceptance/<RUN>/evidencia.txt"])`. | Tarea en `pending`, revisión 1 y `author=codex`. El productor comunica el ID a Gemini. El destinatario se coordina por mensaje y reclamo de ese ID. |
| 3 | Gemini | `read_inbox(conversation_id="ACEPTACION-<RUN>")`. Al verificar el texto, vuelve a llamar pasando el ID en `acknowledge_ids`. | Encuentra el mensaje de Codex y el acuse lo retira de la vista de pendientes del mismo hilo. |
| 4 | Gemini | `claim_task(task_id=<ID de tarea>, expected_revision=1, lease_seconds=1800)`. | Devuelve `claimed_by=gemini`, revisión y token. Conserva la revisión vigente. Si necesitas renovar, usa `renew_task` y conserva la revisión nueva. |
| 5 | Gemini | Crea `evidencia.txt` dentro del ámbito reservado con una sola línea ASCII `FASE1-ACEPTACION-ARTEFACTO`, terminada por LF y sin BOM. Llama a `register_artifact` con el ID de tarea, la ruta acordada, `version=1`, `file_type="text/plain"`, token, revisión, el `sha256` esperado y `metadata={"run":"<RUN>","purpose":"aceptacion F1.2"}`. | Guarda el ID de artefacto. Debe devolver `author=gemini`, `size_bytes=27` y SHA-256 `053bf56bf07cb0d8521f0109343a4161950039366d16aac79d94942cd4a85ffc`. Si la huella difiere, corrige los bytes y reintenta antes de completar la tarea. |
| 6 | Gemini | `save_memory(content="[ACEPTACIÓN F1.2] guión validado áñ€🎬", category="aceptacion-<RUN>", source=<ID de artefacto>)`. | Guarda el ID de memoria y comprueba `author=gemini`. |
| 7 | Gemini | `complete_task` con ID, token, revisión vigente y un resumen que incluya `[ACEPTACIÓN F1.2]` y el ID de artefacto. | Devuelve `status=completed` y `completion_message_id`. Guarda ambos. |
| 8 | Codex | Consulta `get_task_status(task_id=<ID de tarea>, include_events=true)`. Lee el mensaje de cierre en `read_inbox` filtrando por conversación y acúsalo. | Tarea completada, último evento `completed` con actor `gemini`, mismo ID de mensaje de cierre y acuse correcto. |
| 9 | Codex | `search_memory(query="guion validado 🎬", category="aceptacion-<RUN>")` y `get_artifact(artifact_id=<ID de artefacto>)`. | Devuelve la memoria de Gemini con el mismo ID y procedencia. El artefacto tiene el mismo ID, tarea, ruta, versión, autor, tamaño y SHA-256 del paso 5. |

## Persistencia tras el segundo reinicio

1. Cierra Antigravity por completo y vuelve a abrir el mismo proyecto. Usa conversaciones nuevas para evitar depender del historial de chat. En ambos paneles invoca `get_project_digest` y vuelve a comprobar cada identidad.
2. Gemini consulta `read_inbox(unread_only=false, conversation_id="ACEPTACION-<RUN>")` y verifica el mensaje original por ID, Unicode e `is_read=true`. Gemini consulta también `get_task_status` por ID.
3. Codex consulta `read_inbox` con los mismos filtros y verifica el mensaje de cierre y su acuse. Repite `get_task_status`, `search_memory` con la categoría del marcador, y `get_artifact`. Los IDs, el estado completado y la huella deben coincidir con la primera sesión.
4. El productor registra la fecha, el marcador, los eventos MCP de ambos paneles, los IDs de conversación, mensajes, tarea, memoria y artefacto, la huella y el resultado del segundo reinicio. Si alguna comprobación falla, conserva la evidencia y mantén la aceptación pendiente. La Fase 1 puede cerrarse cuando todos esos resultados se observan desde los dos paneles.

## Evidencias de `FASE1-COLLAB-001`

El 28 de noviembre de 2026, hora de Santo Domingo, Codex comprobó las 15 herramientas nativas de `collaboration` y confirmó `actor=codex` con `get_project_digest`. Esta ejecución usó el hilo `ACEPTACION-FASE1-COLLAB-001` y adaptó la evidencia de texto fijo a un análisis técnico en Markdown con una conclusión en memoria. Las verificaciones de tamaño y huella se aplicaron al archivo entregado.

| Registro | ID | Evidencia antes del reinicio |
| --- | --- | --- |
| Inicio de Codex a Gemini | `c23326342a7944178a0afdc4e29ab828` | Marcador `FASE1-COLLAB-001` y Unicode `áñ€🎬` en la respuesta de `send_message`. El acuse del mensaje original se comprobará desde la bandeja de Gemini. |
| Tarea del análisis | `a447d25bc203410c9d23dc73a4c9f57f` | `get_task_status` y `list_tasks` coinciden en `completed`, revisión 3. Historial consecutivo `1 created` por `codex`, `2 claimed` por `gemini`, `3 completed` por `gemini`. |
| Cierre automático de Gemini | `687e30a169574e3f9bdccff095e5414b` | Coincide con `completion_message_id`. Gemini figura como remitente y Codex como destinatario. |
| Confirmación explícita de Gemini | `7e17e2d89f7945d0b70321e3aec51551` | Mismos IDs de tarea, artefacto y memoria. Unicode `áñ€🎬`. |
| Artefacto | `0d7311e48dd441039dc59e598828fb88` | `get_artifact` y `list_artifacts` coinciden. Autor `gemini`, versión 1, `text/markdown`, registrado en revisión 2 de la tarea, 4326 bytes. |
| Memoria | `f47a35fc8be34d6a832e4dcd27a1915a` | `search_memory` con `query="Remotion"` y categoría `aceptacion-FASE1-COLLAB-001`. Autor `gemini`, fuente `0d7311e48dd441039dc59e598828fb88`, asociada a la tarea por ese artefacto. |
| Confirmación de revisión de Codex | `a15ab74876c0447588c34579e9d61170` | Enviada a Gemini por `send_message` en el mismo hilo. |

Codex acusó los dos mensajes de Gemini mediante `read_inbox`. Ambos devolvieron `is_read=true` y `read_at=2026-11-29T00:25:59.594337Z`. La consulta posterior con `unread_only=true` devolvió la bandeja del hilo vacía.

El artefacto reside en `.local/phase1-acceptance/FASE1-COLLAB-001/remotion-vs-hyperframes.md`. La lectura local y el cálculo independiente de SHA-256 confirmaron **4326 bytes** y `66f980e3b14923af62d1e47adca74f33b4adb8344beed3ac9cb81315c264dc37`. Las primeras lecturas locales fallaron al arrancar el proceso en el sandbox y se recuperaron con autorización. Las consultas MCP de evidencia finalizaron correctamente.

**Veredicto técnico de Codex.** El análisis cumple el encargo y coincide con la arquitectura del estudio en el reloj maestro a `30/1` CFR, los subtítulos globales en `[15, 435)` y la pista `captions.json` reutilizable. La revisión fue documental. En el §1 falta fijar la versión y precisar el alcance del soporte de subtítulos de HyperFrames, dado que HeyGen documenta un flujo oficial de animación por palabra. [Arquitectura V2.1](ARCHITECTURE_V2.1.md) · [Subtítulos en Remotion](https://www.remotion.dev/docs/captions/create-tiktok-style-captions) · [Subtítulos animados en HyperFrames](https://hyperframes.heygen.com/tools/animated-captions)

### Verificación tras reiniciar Antigravity

1. Abrir el mismo proyecto en sesiones nuevas. Confirmar mediante `get_project_digest` que cada panel opera con su actor (`codex` o `gemini`).
2. En Gemini, consultar el hilo con `read_inbox(unread_only=false)` y verificar que el mensaje inicial `c23326342a7944178a0afdc4e29ab828` conserva `áñ€🎬` y su acuse previo. Comprobar que también se recupera la confirmación de Codex `a15ab74876c0447588c34579e9d61170`. Consultar la tarea por ID.
3. En Codex, recuperar los dos mensajes de Gemini con `read_inbox(unread_only=false)` y verificar sus acuses persistidos antes de enviar otros. Repetir `get_task_status(include_events=true)` y `list_tasks` para la tarea del análisis, `get_artifact` y `list_artifacts` para su entrega, y `search_memory(query="Remotion", category="aceptacion-FASE1-COLLAB-001")`. Comparar con los IDs, el historial, el tamaño, la huella y la procedencia de la tabla.
4. Registrar el resultado de ambos paneles y cualquier discrepancia. El productor confirmó la aceptación de esta ejecución.

### Resultado de la ejecución

| Panel | Veredicto | Evidencia después del reinicio |
| --- | --- | --- |
| Codex | **PERSISTENCIA APROBADA** | 15 herramientas, actor `codex`, dos mensajes entrantes con acuses previos, tarea completada en revisión 3 y coincidencia de IDs, SHA-256 y memoria. |
| Gemini | **PERSISTENCIA APROBADA** | Verificación independiente confirmada por el productor. Los mensajes entrantes y demás registros corresponden a los IDs de esta ejecución. |

Los registros y los bytes del entregable se conservan. [Informe final](PHASE_1_FINAL_REPORT.md)
