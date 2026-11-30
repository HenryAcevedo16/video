# Encargo — verificación final del bloque E

## Condiciones
Gemini Hydrogen en Antigravity, conversación nueva. Declara modelo efectivo, cliente, ID de conversación, fecha y actor si existe. No usar Claude como verificador. Si Hydrogen no está disponible, detenerse y comunicarlo. Leer este encargo y CLAUDE_AUDIT_BLOCK_E.md íntegramente por rangos; comprobar 761 líneas, 76194 bytes y SHA-256 11e31f71873f9769d254bde6e492438190412d20e431367a893ab68af00121ec. Contrastar selectivamente las ocho auditorías A–D y código/documentos originales; declarar cobertura real. No repetir auditorías completas sin necesidad.

## V1 — Trazabilidad
Verificar los 77 IDs originales, 26 grupos K01–K26, cinco nuevos E-001–005, 82 entradas, prioridades originales y consolidadas, 26 paquetes, 43 pruebas y 29 decisiones. Distinguir recuentos de verificadores 71/6 de ajuste ChatGPT 70/7. Detectar duplicidades, omisiones y criterios sin destino. No considerar los cinco nuevos confirmados sin evidencia. Revisar independencia de D y lagunas B V8–V10.

## V2 — Migración y seguridad de datos
Contrastar E-001, cancelación explícita frente a aditiva, reconstrucción de messages/tasks/task_events, FK, índices, secuencias, eventos system y dependencias. Un CHECK de estado no impone por sí solo terminalidad. Separar proceso v3 ya abierto de arranque antiguo y de guardas futuras; evaluar guarda SQL como propuesta no probada. Revisar backup antes de migrar, snapshot consistente sin checkpoint obligatorio, cierre de todos los clientes, rollback sobre copia, conservación de WAL/SHM y datos posteriores. Distinguir UUID de linaje de identidad de instancia y evitar que pruebas alcancen producción. Evaluar activación de actor claude antes de G7 y controles reales frente a atribución declarativa.

## V3 — Colaboración y cliente Claude
Revisar read_thread: no conceder acceso amplio por reclamar libremente; proponer participación explícita y acceso mínimo, sin acuses ajenos. Revisar destinatario explícito, revisión no propia, cancelación, reservas, idempotencia y replay entre sesiones (ID aleatorio no es autenticación), memoria y autoridad. Contrastar E-002/E-003: despliegue conjunto y ensayo aislado antes de registro. Revisar permisos, conectores, subagente, Context Mode 2.2.4, canarios de varios tamaños y persistencia, sin secretos reales. Distinguir bloqueo cliente, regla cooperativa y aislamiento OS. Evaluar desactivación verificable del complemento en sesiones sensibles. No asumir que ausencia de canario demuestra confidencialidad. Mantener automatización bloqueada.

## V4 — Plan y dependencias
Verificar grafo W00–W13, AV0–AV10, G0–G9 y G0.5, F4. Identificar ciclos, dependencias omitidas, paquetes opcionales y ruta crítica. Revisar W05 como requisito de AV1 frente a independencia audiovisual; W08 paralelo frente a cambios de archivos compartidos; W04 opcional frente a W06; separar autorización de migración real de aprobación de diseño. Evaluar si A-008, A-012, A-018 y otros cambios MCP repartidos en AV deben ser infraestructura transversal. Revisar orden de pruebas y criterios de salida, incluida regresión completa y reversión. Proponer correcciones mínimas, no rediseño innecesario.

## V5 — Audiovisual
Contrastar E-004/E-005, protocolo versionado antes de medir, 240 frames/384000 muestras y marcas válidas, v1 intacto/v2 paralelo, perfiles horizontal/vertical, color/alpha/PCM/AAC, segmentación y espacio, cache receta/contenido. Igualdad binaria solo si demostrada; definir tolerancias y entorno. Evaluar dos adaptadores mínimos escalonados frente a segundo condicionado, dependencias y PoC. CLI manual antes de MCP worker, límites y derechos. Verificar fuentes oficiales solo donde una afirmación externa sea determinante; citar URL exacta, versión y fecha, distinguir documentación de prueba local. No declarar derechos comerciales ni elegibilidad sin evidencia.

## V6 — Pruebas y decisiones
Evaluar P-00–P-42 (incluidas subpruebas) y DEC-01–29: cobertura, precondiciones, resultado observable, limpieza, responsable y puerta. Identificar decisiones que pueden aprobarse juntas y las que requieren autorización separada (Git, respaldo externo, migración real, instalaciones, configuración, descargas, renders, registro, automatización). Proponer orden práctico de aprobación sin aprobar por el productor. Verificar que ningún P0 de cliente se confunda con bloqueo de migración y que controles transversales sí precedan su uso.

## Entregable
Crear únicamente GEMINI_AUDIT_BLOCK_E_VERIFICATION.md. Incluir identidad, integridad, fuentes y cobertura, veredictos V1–V6, tabla de E-001–005 confirmado/parcial/refutado/no verificable, discrepancias con evidencia de archivo y línea, correcciones propuestas, ruta crítica corregida, pruebas faltantes, decisiones agrupadas, limitaciones y veredicto G0 (listo para aprobación del productor o requiere correcciones). Informar tamaño y SHA-256. No dar por aprobada G0.5.

## Límites
Solo lectura salvo el informe. No ejecutar pruebas, sondas de comportamiento, migraciones, renders, instalaciones, Git, cambios de configuración, registro MCP, mensajes de colaboración, automatización ni acceso a .local, credenciales, bases reales o sesiones privadas. Se permiten lecturas y cálculos de integridad estáticos. No abrir ZIP inesperado. No usar servicios de pago. No iniciar implementación ni F3.2a. Detenerse al entregar. Codex y Claude Code esperan.

FIN DEL ENCARGO — VERIFICACIÓN BLOQUE E COMPLETA.
