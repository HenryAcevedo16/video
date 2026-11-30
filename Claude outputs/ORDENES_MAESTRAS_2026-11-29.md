# Órdenes maestras del planificador · 29-nov-2026

Autor: Claude (Sonnet 5.5), planificador y arquitecto principal, por delegación expresa del productor. Este documento decide y ordena; **no ejecuta**. Ningún agente modifica archivos del proyecto hasta recibir la autorización escrita del productor para el paquete concreto («Autorizo W00», «Autorizo W01», …). Lo que el productor decide en conversación prevalece sobre este documento.

## 1. Estado verificado hoy (solo lectura)

| Comprobación | Resultado |
|---|---|
| `DECISIONS.md` (8.740 B), `AGENTS.md`, `COLLABORATION_MODES.md` | SHA-256 (16) `8e59e10845d09a8a`, `31d4438c0a064db5`, `fc099f54c419fe01`: **iguales** a los de V2. Sin deriva |
| Git, `.mcp.json`, `.claude/skills/` | No existen. `.claude/` solo tiene `settings.json` y `backups/` |
| ZIP de 776.538.877 B | **No está en la raíz** (listado actual). Origen sigue sin aclarar |
| `.gitignore` | 8 bytes (solo `.local/`) |
| `DECISIONS.md` | Contiene ADR-01–14. **No contiene ninguna DEC-xx**: el lote 1 y las 24 pendientes solo existen en V2 y el handoff. W00 es imprescindible |
| Líneas desfasadas confirmadas | `DECISIONS.md:3` y `PHASE_3_CHECKLIST.md:3` aún dicen «F3.1 pendiente de revisión»; existe `GEMINI_PHASE_3_1_AUDIT.md` |
| `AGENTS.md` | Sigue redactado para dos paneles (Codex y Gemini); se corrige en RT1/W05, no antes |
| `videos/arthur-morgan/` | Solo esqueleto y `PROJECT.md`; sin medios |

No abrí `.local/`, bases, credenciales ni código. Para el resto me apoyo en V2, que ya contrastó el código.

## 2. Decisiones tomadas por el planificador (delegación del productor)

El productor puede revertir cualquiera. Registrar «decidida por el planificador por delegación del productor, 29-nov-2026». Decidir no autoriza ejecutar.

| DEC | Decisión |
|---|---|
| 05 | Tabla `actors`; `claude` nace **inactivo** en la 004; activación solo en G7 |
| 07 | Destinatario de cierre explícito; por defecto el autor si es otro actor activo; obligatorio al completar tarea propia |
| 08 | **Diferir `read_thread`.** Estado compartido en tareas y artefactos. W04 sale de la ruta; A-006 pasa a W12e. Motivo: evita datos nuevos y autoconcesión en la migración |
| 09 | Cancelación con **estado explícito**, condicionada a que P-02 pase. Si falla tras dos ciclos, escalar al productor |
| 10 | Cierre verificado de procesos obligatorio; guarda SQL solo si P-07a la demuestra |
| 11 | `request_id` aleatorio sin persistir; reservas de 300–900 s |
| 12 | Lista mínima por proyecto: denegar conectores que publican, gastan o programan |
| 13 | Provisional: Context Mode desactivado en operaciones sensibles. Definitiva al cerrar W09 |
| 14 | Actualizar las dos instalaciones antiguas de Claude, o no usarlas en este proyecto |
| 15 | Skills por ruta; punteros solo si P-19 falla |
| 16 | Exclusión editorial por pieza |
| 17 | Purga de recibos antiguos; historial intacto |
| 18 | Arthur Morgan: partes 1 y 2 en 1920×1080@30 y derivados verticales 1080×1920@30. Sin 4K; 60 fps solo si una fuente lo exige |
| 19 | Dos adaptadores mínimos, escalonados (Remotion → corte extremo a extremo → HyperFrames) |
| 20 | Adoptar la secuencia propuesta, con dependencias reescritas en un ADR-15. ADR-13 sigue vigente hasta que ese ADR se apruebe |
| 21 | Color: sin transformar hasta medir parches en los reproductores objetivo (AV1) |
| 26 | F3.2a solo tras congelar protocolo v2; audio fuera de F3.2a. Ejecutarlo exige autorización propia |
| 28 | Actualizar documentos vigentes y anotar los históricos (W13) |

**Reservadas al productor** (dinero, derechos, consentimiento o riesgo irreversible; se mantiene el defecto, sin decidir):
DEC-04 migración real (tras G3) · DEC-22 descargas · DEC-23 licencias y entidad · DEC-24 voz · DEC-25 derechos de gameplay, música e imágenes.
**Bloqueada:** DEC-27 automatización (F4).

## 3. Hoja de ruta

| Ola | Paquetes | Quién | Condición para empezar |
|---|---|---|---|
| A · Documental | W00 → AV0 (ADR-15) | Claude redacta; Gemini verifica | «Autorizo W00». Después, «Autorizo AV0» |
| B · Resguardo | W01 (respaldo + Git local) | Codex; Gemini verifica | Disco físico identificado, ZIP aclarado, «Autorizo W01» |
| C · Reglas | RT1 (matriz en `AGENTS.md`) | Claude; Gemini revisa | W01 cerrado |
| D · Servidor | W02 → W03 (sin W04) en árbol aparte | Codex; Gemini verifica | G2 autorizada; W00 y DEC-05–11 registradas |
| E · Preparar | W05 (textos), W06 (ensayo de reversión), W08 (preparar cliente Claude) | Claude / Codex / Gemini | W03 cerrado |
| F · Despliegue | W07 (migración real) | Codex ejecuta, Gemini verifica, productor presente | G3 y DEC-04 autorizadas por separado |
| G · Claude | W09 → W10 → W11 | Gemini, productor | W07 cerrado |
| H · Audiovisual | AV1 … AV10 | Según V2 §7 | W01, RT1, W12a–d y su propia autorización |

Reglas fijas: nadie aprueba su propio trabajo; máximo dos ciclos de corrección antes de escalar; todo veredicto con modelo, sesión y SHA declarados; evidencia fallida no se borra.

## 4. Órdenes inmediatas

**Productor**
1. Responder «Autorizo W00» (lectura completa y edición de `DECISIONS.md` solo; sin Git, pruebas ni migración).
2. Identificar el disco físico de respaldo: letra de unidad, capacidad y confirmar que es físicamente distinto de E:.
3. Pasar a Claude las condiciones técnicas de ChatGPT, textuales, para registrarlas.
4. Decir si hay que buscar el ZIP (comprobación de lectura por tamaño).

**Claude**: tras «Autorizo W00», registrar el lote 1, el refinamiento de DEC-06, el estado de puertas (G0 cerrada, G0.5 pendiente), las 18 decisiones de §2, las 6 reservadas o bloqueadas y la línea de estado de `DECISIONS.md:3`. Es la única edición que no es de solo adición. Después entregar los hashes y el diff.

**Gemini** (ya, solo lectura, conversación nueva): ENCARGO G-1 de §5.

**Codex** (tras «Autorizo W01-preflight», solo lectura): ENCARGO C-1 de §5.

**ChatGPT**: revisión no bloqueante antes de que el productor autorice. No es actor MCP.

## 5. Encargos listos para copiar

### ENCARGO G-1 · Gemini · verificación independiente de las decisiones del planificador
- **Modelo:** el que uses; declara cliente, modelo y conversación. Conversación nueva.
- **Objetivo:** juzgar si las 18 decisiones de la tabla §2 son coherentes con `CLAUDE_AUDIT_BLOCK_E_V2.md` (§4, §7, §9), con los hallazgos y con las decisiones aprobadas del lote 1.
- **Entradas:** este documento; `CLAUDE_AUDIT_BLOCK_E_V2.md`; `DECISIONS.md`; `HANDOFF_MAESTRO_CLAUDE.md` §10–§11.
- **Entregable:** un informe de veredicto por DEC (conforme, conforme con reservas, no conforme) con evidencia por línea. Si propones otra alternativa, di por qué y qué riesgo evita.
- **Prohibido:** modificar archivos del proyecto, ejecutar pruebas, inicializar Git, tocar bases o `.local/`, repetir auditorías generales. Escribe el informe en tu respuesta, no en el árbol.
- **Parada:** si falta una fuente o hay contradicción entre V2 y el handoff, repórtala y detente.

### ENCARGO C-1 · Codex · W01 pre-vuelo (solo lectura)
- **Autorización requerida:** «Autorizo W01-preflight» del productor.
- **Objetivo:** preparar W01 sin ejecutarlo: inventario de candidatos y propuesta de exclusiones.
- **Alcance:** listar rutas, tamaños y extensiones bajo `E:/proyectos/redes`. **No abrir el contenido** de `.local/`, `.venv/`, `phase0-downloads/`, bases, `.env*`, claves ni configuraciones privadas.
- **Entregable:** (a) borrador de `.gitignore` y `.gitattributes` (`* -text`) conforme a V2 §5; (b) lista de rutas que quedarían dentro y fuera del primer commit; (c) rutas para rescatar antes de excluir (lock de HyperFrames, evidencia de `.local/`); (d) archivos de revisión manual; (e) localización del ZIP por tamaño, sin abrirlo ni moverlo.
- **Prohibido:** `git init`, `git add`, copiar archivos, escribir en el proyecto, instalar nada, remoto. Entrega en tu respuesta.
- **Criterio:** P-00 sin categorías prohibidas y con los fixtures (incluido el `.wav`) presentes.
- **Parada:** cualquier hallazgo de secretos: informar la ruta, nunca el contenido.

## 6. Qué no se hace todavía

Git, respaldo, migración, registro de Claude en el MCP, edición de `AGENTS.md`/`CLAUDE.md`, instalaciones, descargas, renders, F3.2a, producción y F4.
