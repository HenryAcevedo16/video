# F2-02 · Pregunta común · PANELES-001

Para una próxima modificación exclusivamente editorial de un protocolo de aceptación, ¿debería el equipo exigir una comprobación acotada antes de abrir los paneles, o volver a ejecutar primero la suite MCP completa?

El cambio hipotético solo afecta a la secuencia y a los nombres de archivo de un protocolo. Un chequeo acotado comprueba enlaces, ámbitos declarados y orden de pasos en 3 minutos, y omite la cobertura de transporte y concurrencia. La suite de regresión ya aprobada cubre 27 casos de infraestructura, incluidos stdio, reservas y recuperación. Su ejecución de referencia tomó 21,779 s fuera del sandbox de Windows y requiere gestionar la autorización de terminal. La aceptación en paneles se hará en ambos casos y aporta la evidencia de comportamiento.

Compara cobertura del riesgo, costo operativo y criterios para escalar de una comprobación acotada a la suite completa. Formula una propuesta independiente antes de leer la postura ajena. Límite inicial de dos rondas.
