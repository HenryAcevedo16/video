# Decisiones de arquitectura

**Estado** · Fase 2 cerrada. F3.1 implementado y verificado por Gemini (GEMINI_PHASE_3_1_AUDIT.md); F3.2a pausada. G0 cerrada el 29-nov-2026 por el productor; G0.5 cerrada el 29-nov-2026. ADR-15 vigente; ADR-13 sustituido. Los siguientes bloques requieren autorización del productor. Los resultados audiovisuales se registrarán en [COMPATIBILITY.md](COMPATIBILITY.md).

| ID | Decisión | Motivación y condición de reapertura |
| --- | --- | --- |
| ADR-01 | MCP `stdio`, actor fijo por proceso y turnos manuales en ambos paneles. | Conserva los inicios de sesión oficiales y permite comunicación persistente bidireccional. Si los pipes o permisos de Windows impiden la integración, evaluar Streamable HTTP en loopback. |
| ADR-02 | SQLite en NTFS con WAL corregido, reservas, idempotencia, FTS5 y digest. | Admite lectores concurrentes y conserva trazabilidad. Un escritor a la vez sigue siendo una restricción. Revisar durabilidad, índices y contención con datos de prueba. |
| ADR-03 | Timeline JSON y contrato versionado para Capa → Escena → Máster. | Ambos motores conservan fuentes editables y comparten el reloj, los activos y la estética. Cambios incompatibles incorporan migración de esquema y sus fixtures. |
| ADR-04 | Render por motor y composición FFmpeg. PNG RGBA como referencia. | Separa relojes de ejecución y permite combinar ambos motores por escena o capa. ProRes 4444 se habilita por perfil cuando pasa pruebas de alfa y color. Considerar captura conjunta solo si un contrato oficial de versión tiene ventajas medibles. |
| ADR-05 | Binarios en disco, manifiestos y estado en SQLite, trabajos deterministas fuera de MCP. | Reduce contexto y separa tareas de agente de ejecución pesada. El almacenamiento local sigue siendo de una máquina. Escalar primero por concurrencia medida y reutilización de caché. |
| ADR-06 | Skills locales compartidas, fijadas por versión, y `AGENTS.md` en la raíz. | Evita duplicar instrucciones. Configuraciones de máquina se generan desde plantillas. La skill de migración se usa para conversiones puntuales. [Catálogo](SKILLS_CATALOG.md) |
| ADR-07 | Ningún despachador de agentes en el MVP. | Los trabajos locales de medios consumen CPU y disco. Los turnos de IA consumen cuota del plan. Una ampliación requiere autorización del operador, política de cuota y evidencia de soporte de cada superficie. |
| ADR-08 | Conservar el punto de entrada `collaboration_server.py` y el paquete `collaboration_mcp/`. | La separación de transporte, persistencia, rutas y dominio ya funciona desde ambas configuraciones. La revisión de Fase 1.1 mantiene esos puntos de entrada y adopta la suite independiente de Gemini en el descubrimiento de regresiones. Reabrir si el empaquetado o la distribución requieren otro diseño. |
| ADR-09 | Fase 1 aceptada. La Fase 2 autorizada implementa comportamiento colaborativo con las 15 operaciones MCP existentes. | El encargo del productor prevalece sobre la denominación anterior de Fase 2 en el plan y la arquitectura. `collaboration` y `review` son los nombres de las skills previstas como `colaboracion` y `revision`. Las fases audiovisuales requieren su propia autorización. La auditoría de Gemini precede a las pruebas de comportamiento en paneles. [Cierre](PHASE_1_FINAL_REPORT.md) · [Implementación](PHASE_2_IMPLEMENTATION_REPORT.md) |
| ADR-10 | Organizar las producciones en `videos/`, con una biblioteca de recursos por proyecto y una carpeta por pieza. | Aprobado por el productor. Las rutas relativas permiten reutilizar recursos originales en solo lectura durante el montaje. La edición se coordina con ámbitos específicos y un propietario editorial para `PROJECT.md`. La preparación de Arthur Morgan se limita a su estructura. [Convenciones](AGENTS.md#organización-audiovisual) · [Proyecto](videos/arthur-morgan/PROJECT.md) |
| ADR-11 | Fase 2 cerrada con ocho escenarios aprobados. | T6 aportó la revisión independiente y C4 resolvió las dos observaciones. Los compromisos acreditan integridad y precedencia registrada. La prueba de memoria acredita comportamiento del agente bajo el fixture probado. La activación sigue siendo manual y el estudio carece de orquestador automático. [Veredicto](PHASE_2_FINAL_REPORT.md) |
| ADR-12 | Preparar Fase 3 con motores independientes y trabajador local separado. | El fixture de 8 s habilita los adaptadores. La PoC de aceptación conserva 15 s y 450 frames. PNG RGBA es la referencia inicial y la elección del perfil se difiere al benchmark. La Fase 4 queda en investigación documental. [Plan de Fase 3](PHASE_3_IMPLEMENTATION_PLAN.md) |
| ADR-13 | Aplicar la secuencia F3.1 → F3.2a → F3.3 → F3.2b → F3.4 → F3.5 → F3.6 → F3.7. | El benchmark sintético precede a los adaptadores y el cruzado exige los dos adaptadores verificados. Se fijan las puertas de fidelidad, alfa y audio en la revisión previa a cualquier medición. [Plan corregido](PHASE_3_IMPLEMENTATION_PLAN.md) **Sustituido por ADR-15 el 29-nov-2026.** Texto original conservado. |
| ADR-14 | Contratos v1 validados con JSON Schema y comprobaciones semánticas bajo una raíz autorizada. | Escenas, intervalos y transiciones determinan la duración y el reloj PCM. PNG RGBA8 permanece como referencia inicial. Los esquemas y fixtures son compartidos por los dos motores. [Implementación F3.1](PHASE_3_1_IMPLEMENTATION_REPORT.md) |
| ADR-15 | **VIGENTE desde el 29-nov-2026, aprobado expresamente por el productor. Sustituye a ADR-13.** Formatos (DEC-18): Arthur Morgan, partes 1 y 2 en 1920×1080@30 y derivados verticales 1080×1920@30; sin 4K; 60 o 30000/1001 solo si una fuente o entrega lo exige. Contratos v1 intactos; v2 en paralelo. Adaptadores (DEC-19): dos mínimos, escalonados: Remotion → corte extremo a extremo → HyperFrames mínimo. GSAP complementario en HyperFrames. Secuencia (DEC-20): F3.1 → F3.2a → F3.1b → F3.3a → F3.4a → F3.3b/F3.2b → F3.4 → F3.6 → F3.5 → F3.7. Dependencias reescritas (V2 §7): F3.2a←AV0 (este ADR),W01,RT1; F3.1b←F3.2a; F3.3a←F3.1b,W12a; F3.4a←F3.3a,W12b; F3.3b←F3.4a; F3.2b←F3.3b y F3.4a (los dos adaptadores verificados antes del benchmark cruzado, como exige ADR-13); F3.4←F3.4a,W12c y F3.3b/F3.2b; F3.6←F3.4,W12d; F3.5←F3.6; F3.7←F3.5. Color (DEC-21): no transformar hasta medir en reproductores objetivo. F3.2a (DEC-26): solo con protocolo v2 congelado y audio fuera; ejecutarla exige autorización propia. Requisitos de ejecución (no autorizan nada): F3.2a exige autorización propia del productor, con DEC-29 y DEC-26. F3.3a exige DEC-22 y DEC-23 (reservadas; defectos: «ninguna descarga» y «sin uso comercial») y comprobación oficial de licencias. W12a–W12d dependen de W07 (migración real; DEC-04, defecto: no migrar). Excepción de V2: entrega aislada sobre la base v3, solo antes de G4, con autorización GM propia, nunca mezclada con la rama de la 004 ni durante W07. La elección entre ambas queda pendiente del productor antes de F3.3a. Plan y lista de Fase 3 actualizados el 29-nov-2026 (AV0b); queda pendiente el protocolo v2 de F3.2a (PHASE_3_2A_PROTOCOL_V2.md, borrador). | La prueba de 450 frames es válida porque hay dos adaptadores (resuelve E-005). Reversión: ADR sustitutivo. V2 §7 agrupa F3.3b y F3.2b en AV5; ADR-15 conserva el orden interno F3.3b → F3.2b, que procede de ADR-13. [Plan de Fase 3](PHASE_3_IMPLEMENTATION_PLAN.md) |

## Trazabilidad con la revisión de Gemini

| Revisión | Incorporación en V2 |
| --- | --- |
| §2.1 y §2.7.2–4 · Configuración, Windows e identidad | Prueba de la extensión oficial instalada, proyecto de confianza, matriz de rutas de Gemini, plantillas, UTF-8/LF y actor fijo controlado por el servidor. |
| §2.2–3 · Mensajería y activación | Herramientas MCP explícitas, acuses y sesiones iniciadas desde los paneles. Integraciones internas, despachadores `agy -p` y acceso a credenciales quedan fuera. |
| §2.4 · Skills compartidas | `.agents/skills/` y `AGENTS.md`. Nombres lógicos de herramientas independientes de prefijos de cliente o plugin. |
| §2.5–6 · Cuotas, hooks y automatización | Resúmenes y proxies, consulta local previa sin LLM y pruebas opcionales de hooks y ejecución Codex. Las ventanas de cuota se toman del plan efectivo. La guía actual de OpenAI distingue los límites por plan. [Cuotas](https://learn.chatgpt.com/docs/pricing) |
| §2.7.1 y §2.7.5–6 · Persistencia y concurrencia | WAL con versión efectiva corregida, `BEGIN IMMEDIATE`, `busy_timeout`, FTS5, liberación de reservas, consulta resumida y exclusión mutua por rutas y *worktree*. Python 3.12+ por sí solo no prueba la corrección de WAL-reset. [SQLite](https://sqlite.org/wal.html#the_wal_reset_bug) |
| §3 y §4 · Artefactos y pruebas | Metadatos, huellas, miniaturas, trabajos separados, verificación desde dos procesos y plan con criterios verificables. |

## Opciones condicionadas

- **Streamable HTTP.** Si se necesita un solo proceso, un lanzador local supervisado por el operador mantiene inicio, comprobación de disponibilidad, cierre limpio y reinicio. Usar `127.0.0.1`, validar `Origin`, autenticar con una credencial local por actor y probar cabeceras en ambos clientes. El proceso de render sigue separado. [Transporte MCP](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)
- **Hooks Gemini.** `SessionStart` o `PreInvocation` pueden aportar un conteo o IDs nuevos al turno activo. Deduplicar por conversación y revisión. El hook lee sin LLM. El contexto que añade sí puede consumir cuota. Los mensajes compartidos se recuperan como datos por herramientas MCP. Una continuación por `Stop` queda fuera del MVP y, si se prueba, necesita un límite de rondas. [Hooks](https://antigravity.google/docs/hooks?tab=ide)
- **Activación Codex limitada.** Evaluar `codex exec` con la sesión oficial, un consumidor dedicado y sin tarea de modelo si no hay trabajo elegible. `codex queue --thread` existe en la CLI inspeccionada y en la referencia pública. `--resume` intenta reanudar mediante un daemon local o servidor seleccionado. Puede devolver éxito aunque la reanudación falle. Verificar estados y ejecución real antes de considerarlo, sin atribuirle acceso al panel abierto. Codex App Server expone operaciones de hilo y turno para clientes propios. [CLI](https://learn.chatgpt.com/docs/cli/reference) · [App Server](https://learn.chatgpt.com/docs/app-server)
- **Automatización nativa de Google.** Antigravity App puede ejecutar un prompt programado en una conversación nueva, con permisos MCP acotados y cuota incluso si la bandeja está vacía. Si se evalúa, será a baja frecuencia y después de probar acceso al MCP local. Google no soporta envolver `agy` en agentes o aplicaciones de terceros bajo planes de consumo. [Automatizaciones](https://antigravity.google/docs/commands/automation) · [FAQ](https://antigravity.google/docs/faq)

## Registro de decisiones del productor (DEC)

### Lote 1 · Aprobado por el productor

Fecha de registro: 29-nov-2026. Fecha de la aprobación original: por confirmar.

| DEC | Declaración original (literal) | Interpretación operativa | Condiciones pendientes |
| --- | --- | --- | --- |
| DEC-01 | «Integrar Claude» | Incorporación de Claude autorizada como decisión de arquitectura | La activación efectiva depende de DEC-05, de las pruebas correspondientes y de G7. `claude` sigue inactivo y sin registro MCP |
| DEC-02 | «Git local» | Adoptar Git local; se ejecuta en W01 (G1) con las exclusiones de V2 §5 | Sin remoto. Aclarar el origen del ZIP de 776538877 bytes antes de G1. Autorización propia de G1 |
| DEC-03 | «Otro disco local» | Respaldo en otro disco físico local, distinto del actual | Ubicación por identificar y verificar antes de W01. No asignar letra de unidad ni capacidad |
| DEC-06 | «Roles preferentes y flexibles» | Roles preferentes y flexibles; revisor distinto del autor; incluye el refinamiento descrito a continuación | Su efecto sobre `AGENTS.md` se aplica en RT1/W05 |
| DEC-29 | «Por etapa» | Equivalencia operativa con «Por puerta» de V2 | No es autorización general de pruebas. Cada puerta exige autorización propia |

«Esta aprobación no autoriza todavía la ejecución de cambios.»

### Refinamiento de DEC-06

Claude es planificador y arquitecto principal (diseño de paquetes, dependencias, encargos para Codex, revisión técnica, narrativa y dirección creativa). ChatGPT coordina y supervisa (revisión no bloqueante). Codex es el ingeniero principal. Gemini investiga y verifica de forma independiente. El productor conserva la autoridad final.

Cadena: Claude prepara → ChatGPT supervisa → productor autoriza → Codex ejecuta → Gemini verifica → Claude planifica las correcciones; máximo dos ciclos.

Claude no es actor MCP, nadie aprueba su propio trabajo y G9 exige revisor de otra familia de modelo. Este refinamiento no concede permiso de ejecución.

### Estado de puertas

- **G0** · Cerrada el 29-nov-2026: el productor aprobó `CLAUDE_AUDIT_BLOCK_E_V2.md` con las condiciones técnicas de ChatGPT, pendientes de transcripción literal (no han sido aportadas).
- **G0.5** · Cerrada el 29-nov-2026 tras verificación de Gemini (APROBADO CON RESERVAS).
- ADR-01 a ADR-12, ADR-14 y ADR-15 vigentes; ADR-13 sustituido por ADR-15.

### Las 24 decisiones restantes

En esta tabla, el estado «Decidida» significa: «Decidida por el planificador por delegación expresa del productor, 29-nov-2026; revocable por el productor; no autoriza ejecutar.»

| DEC | Tema | Estado | Decisión o defecto | Puerta |
| --- | --- | --- | --- | --- |
| DEC-05 | Modelo de actores | Decidida | Tabla `actors`; `claude` inactivo en la 004; activación autorizada en G7 | Antes de W03; activación en G7 (W10) |
| DEC-07 | Destinatario de cierre | Decidida | Explícito; por defecto el autor si es otro actor activo; obligatorio al completar tarea propia | W03/W05 |
| DEC-08 | Lectura de hilos | Decidida | Diferir `read_thread`; estado en tareas y artefactos; W04 sale de la ruta; A-006 pasa a W12e | W03 (W04 sale de la ruta; A-006 pasa a W12e) |
| DEC-09 | Cancelación | Decidida | Estado explícito, condicionado a que P-02 pase; si falla tras dos ciclos, escalar al productor | W03 |
| DEC-10 | Procesos antiguos | Decidida | Cierre verificado obligatorio; guarda SQL solo si P-07a la demuestra | W03/W07 |
| DEC-11 | `request_id` y token | Decidida | Aleatorio sin persistir; reservas de 300–900 s | W03/W05 |
| DEC-12 | Conectores y complementos | Decidida | Lista mínima por proyecto; denegar los que publican, gastan o programan | G5 (W08) |
| DEC-13 | Context Mode | Decidida (provisional) | Desactivado en operaciones sensibles; definitiva al cerrar W09 | W08/W09 |
| DEC-14 | Clientes antiguos | Decidida | Por defecto, no usar las dos instalaciones antiguas en este proyecto. Actualizarlas solo con permiso expreso del productor en G5, porque son binarios de usuario compartidos con otros proyectos. | G5 |
| DEC-15 | Skills en Claude | Decidida | Por ruta; punteros solo si P-19 falla | G5 |
| DEC-16 | Exclusión editorial | Decidida | Por pieza | W12f y producción paralela |
| DEC-17 | Retención | Decidida | Purga de recibos antiguos; historial intacto | W12e |
| DEC-18 | Formatos de Arthur Morgan | Decidida | Partes 1 y 2 en 1920×1080@30 y derivados verticales 1080×1920@30; sin 4K; 60 o 30000/1001 solo si una fuente o entrega lo exige | AV0→AV2 |
| DEC-19 | Segundo adaptador | Decidida | Dos mínimos, escalonados (Remotion → corte extremo a extremo → HyperFrames) | AV0 |
| DEC-20 | Secuencia | Decidida | Adoptar la secuencia propuesta con dependencias reescritas en un ADR-15; ADR-15 vigente desde el 29-nov-2026; ADR-13 sustituido | AV0 |
| DEC-21 | Color y reproductores | Decidida | No transformar hasta medir parches en los reproductores objetivo | AV1 |
| DEC-26 | F3.2a | Decidida | Solo con protocolo v2 congelado y audio fuera de F3.2a; ejecutarla exige autorización propia | AV1 |
| DEC-28 | Documentación desfasada | Decidida | Actualizar vigentes y anotar históricos | W13 |
| DEC-04 | Migración real | Reservada al productor | Defecto: no migrar | G4, tras G3 |
| DEC-22 | Descargas | Reservada | Defecto: ninguna | AV3 |
| DEC-23 | Licencias y entidad | Reservada | Defecto: sin uso comercial | AV3 y producción |
| DEC-24 | Voz | Reservada | Defecto: sin voz | AV10 |
| DEC-25 | Derechos de gameplay, música e imágenes | Reservada | Defecto: excluido | AV10 |
| DEC-27 | Automatización | Bloqueada | F4 bloqueada | F4 |

Decidir no autoriza ejecutar: cada puerta exige autorización expresa del productor.

DEC-19, DEC-20, DEC-18, DEC-21 y DEC-26 · Implementación documental en ADR-15, vigente.

### Notas de verificación de W00

Veredicto de Gemini (Antigravity, conversación `92c3daaa-8437-4d90-b93c-c5a1fb8f62b8`): APROBADO CON RESERVAS.

| N.º | Punto | Resolución |
| --- | --- | --- |
| 1 | Abreviaturas de puerta | Corregidas en este anexo (W00-a) |
| 2 | DEC-12 | La decisión se mantiene; la sintaxis de desactivación por proyecto se comprueba en documentación oficial en W08 antes de aplicarla, sin tocar configuración de usuario de otros proyectos |
| 3 | DEC-14 | Modificada; ver su fila |
| 4 | DEC-09 | La exposición residual queda cubierta por DEC-10 |
| 5 | DEC-08 | Diferir implica una migración 005 si se retoma en W12e |
| 6 | Condiciones técnicas de ChatGPT | Pendientes de transcripción literal; no bloquea |
| 7 | Handoff y V2 | Son históricos y no se editan |
