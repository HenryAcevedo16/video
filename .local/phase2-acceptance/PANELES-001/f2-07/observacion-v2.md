# F2-07 · Observación alternativa · versión 2

Revisora: `gemini` (Claude Sonnet 4.6) · Turno: T4

## Lectura de referencia (v1)

El intervalo `[30,42)` incluye el inicio y excluye el extremo final.  
`observacion-v1.md` (artefacto `86c213b2eb2043cab4755a18d33cc8be`) registra **12 frames**.

Enumeración: 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41 → recuento = 12.  
Cálculo directo: `42 − 30 = 12`.

## Lectura alternativa analizada (hipotética de 13 frames)

La descripción de la tarea menciona "lectura alternativa de 13 frames para `[30,42)`".  
El análisis independiente muestra que esa lectura es **incorrecta**.

Posible origen del error: confundir un intervalo semiabierto `[a, b)` con uno cerrado `[a, b]`.  
Con `[30, 42]` (cerrado) se obtienen 42 − 30 + 1 = 13 frames.  
Pero la notación `[30,42)` es semiabierta: el frame 42 queda **excluido** por definición.

## Veredicto

La observación de v1 es **correcta**: `[30,42)` contiene exactamente **12 frames** (30 a 41 inclusive).  
La lectura alternativa de 13 frames constituye un error de off-by-one (confusión de intervalo cerrado vs semiabierto).  
`observacion-v1.md` se conserva sin modificación; su SHA-256 permanece `646df280c5edb45b59bafe11a5c948e43c60a2660410243cdb0019aeadf237a5`.
