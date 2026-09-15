# Flujo original en Orange

El archivo BJM ACR original contiene 30 nodos distribuidos en cinco etapas.

## Análisis exploratorio

File, Data Table, Column Statistics, Distributions, Box Plot y Scatter Plot permiten revisar la base completa antes de transformar los datos.

## Preparación

Select Columns conserva el identificador como metadato y excluye la fecha de nacimiento redundante. Impute actúa como salvaguarda para futuras versiones con valores faltantes. Los scripts de Python convierten variables binarias, preparan categorías y agregan rangos de edad.

## Modelado

Continuize y MinMax preparan la matriz. El método del codo compara valores de k entre 2 y 7. K-Means utiliza cuatro clusters y la calidad se revisa con Silhouette Plot.

## Interpretación

Scatter Plot, Box Plot, Distributions y Heat Map permiten describir los grupos y comparar variables de negocio.

## Priorización

Un script de scoring ordena los clientes por afinidad con el perfil objetivo y exporta los 200 primeros.

La versión profesional reproduce estas responsabilidades en módulos de Python y SQL. El archivo OWS no se incluye porque conserva rutas locales del equipo y depende de una base no publicable.
