# Resumen ejecutivo

El pipeline procesó 45,200 registros de clientes y superó todos los controles de calidad de datos configurados.

El algoritmo K-Means fue evaluado entre k=2 y k=7. El modelo seleccionado de cuatro clusters obtuvo un índice Silhouette muestral de 0.163. Este resultado se utiliza para segmentación comercial y no para decisiones de riesgo crediticio.

La etapa de scoring seleccionó 200 clientes de referencia. El 100.0% tiene menos de 45 años y el 100.0% no registra mora en el dataset sintético. Su saldo medio anual es de CLP 3,543,474.
