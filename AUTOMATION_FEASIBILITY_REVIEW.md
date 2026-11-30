# Revisión de viabilidad de automatización · Fase 4 (Anticipada)

- **Revisor:** `actor=gemini` (**Gemini Hydrogen**)
- **Objetivo evaluado:** permitir que el productor dé una única instrucción inicial y los agentes continúen automáticamente sin intervención manual entre tareas, respetando suscripciones actuales, autenticación oficial, cuotas y control de bucles.
- **Estado:** investigación documental previa. **No se autoriza ni implementa el orquestador en Fase 3.**

---

## Matriz de clasificación por capacidad

| Capacidad evaluada | Clasificación | Evidencia contrastada (documentación oficial y plan) | Impacto para Fase 4 |
| --- | --- | --- | --- |
| **Ejecución no interactiva de Codex (`codex exec --json`)** | **Confirmada** | Documentado oficialmente en `learn.chatgpt.com` para scripting/CI con salida JSONL. En planes ChatGPT (Plus/Pro) comparte límites de 5 h/semanales; en API key usa facturación por tokens. | Viable como consumidor dedicado fuera del panel IDE si la cuenta/plan del productor lo permite. |
| **Ejecución headless de Antigravity (`agy -p --output-format json\|stream-json`)** | **Confirmada (con restricción de plan)** | Documentado en `antigravity.google/docs/cli/headless/` para scripts propios/CI con credenciales cacheadas. **Restricción expresa:** Google prohíbe envolver `agy -p` desde otro agente LLM o framework externo bajo planes de consumo (requiere `GEMINI_API_KEY` o Gemini Enterprise). | No puede usarse como worker invocado por Codex ni por un orquestador agéntico externo bajo suscripción de consumo. |
| **Activar programáticamente la sesión abierta actual del panel IDE desde otro agente o script** | **No documentada oficialmente** *(y **No compatible** entre paneles)* | Ni `codex app-server` ni `agy -p` documentan una interfaz oficial externa para inyectar turnos en la conversación interactiva abierta del panel contrario en Antigravity IDE. | No asumir que un CLI puede controlar o despertar el panel gráfico ya abierto. |
| **Detección local de tareas disponibles sin inferencia (MCP read-only)** | **Confirmada** | `get_project_digest`, `list_tasks` y `get_task_status` pueden consultarse desde un cliente MCP local determinista con `0` llamadas a modelos cuando la cola está vacía. | Requisito obligatorio previo antes de disparar cualquier turno automatizado. |
| **Automatización nativa de Antigravity (`/automation`, `/schedule`)** | **Confirmada (para uso interno acotado)** | Ejecuta prompts programados en una conversación nueva. Consume cuota al dispararse aunque la bandeja MCP esté vacía si no hay un filtro previo sin LLM. | Solo utilizable como alternativa semiautomática de baja frecuencia tras verificar acceso a MCP local y presupuesto. |
| **`codex queue --resume` para reanudación fiable** | **Pendiente de comprobación** | El comando existe en la CLI local (`0.172.0`), pero `PHASE_3_IMPLEMENTATION_PLAN.md` advierte que puede devolver éxito aunque la reanudación falle. | Requiere prueba aislada verificando eventos reales antes de depender de ello. |
| **Continuidad tras agotamiento de cuota entre modelos (Claude → Hydrogen)** | **Confirmada solo en modo manual** | Comprobada en Fase 2 (T6/C2/C4) mediante cambio manual de modelo por el productor manteniendo `actor=gemini`. | El cambio automático de modelo, la rotación de cuentas o la extracción de credenciales son **No compatibles**. |
| **Uso de API keys o cuotas de suscripción para orquestación externa sin autorización** | **No compatible** | OpenAI y Google separan explícitamente las cuotas de suscripción de IDE/chat de la facturación programática por API o Enterprise. | Cualquier prueba de Fase 4 exige verificar primero términos vigentes y presupuesto del productor. |
| **Límites de iteraciones, prevención de bucles y paradas humanas** | **Confirmada (diseño)** | El protocolo de Fase 3 §7 fija presupuesto de turnos/tiempo, concurrencia `1`, deduplicación por revisión, parada ante aprobación humana y prohibición de auto-generar tareas por eventos de memoria/cierre. | Necesario implementar en el futuro orquestador cuando se autorice Fase 4. |

---

## Alternativas semiautomáticas viables sin violar restricciones

1. **Pre-comprobador local sin LLM (`0` inferencia):** script local que consulta `list_tasks` / `get_project_digest` vía MCP y notifica al productor únicamente cuando hay tareas elegibles (eliminando turnos vacíos y sondeo con IA).
2. **Despacho manual por lotes (estado actual):** mantener turnos manuales en ambos paneles para decisiones y revisiones, delegando todo el trabajo pesado de render, composición y QA al trabajador audiovisual determinista fuera del IDE (que consume `0` cuota de IA).
3. **Consumidor CLI dedicado (solo si se autoriza en Fase 4):** evaluar `codex exec` por separado en un hilo aislado con presupuesto fijo, y mantener a Antigravity en `/automation` interna o turno manual si el plan de consumo impide envolver `agy -p`.
