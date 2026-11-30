# Propuesta de Codex · COMPLEMENTARIA-001

Identificador aleatorio del compromiso: 83f3c1e291b02794a73d40bacfd20584c33ff02b253b11ce363f1f0d845ca57a

Elegiría una secuencia numerada de PNG RGBA como referencia inicial, con un manifiesto que fije origen del frame, cadencia, dimensiones, interpretación de alfa y señalización de color. Esta elección permite inspeccionar píxeles y aislar un solo frame si falla la transferencia. En Windows, un contenedor único puede reducir operaciones de archivos y simplificar el intercambio, pero su perfil y decodificación efectiva deben comprobarse con los binarios disponibles. La secuencia tiene más archivos y podría ser la principal fuente de latencia; no asignaría un costo sin medición.

Probaría 240 frames con una marca distinta en cada índice, parches de alfa cero, parcial y uno, y bordes semitransparentes sobre dos fondos. Cotejaría orden, recuento, extremos, muestras de color y alfa y composición en ambos sentidos. Aceptaría un intermedio sin pérdida como alternativa si conserva los valores de referencia en la ruta efectiva y reduce el costo medido de la transferencia. Rechazaría el contrato de secuencia si los decodificadores no reproducen coherentemente sus valores y la interpretación de alfa y color, o si el costo de archivos excede el presupuesto del fixture mientras una alternativa preserva los mismos invariantes.
