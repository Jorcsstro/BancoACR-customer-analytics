# Metodología del proyecto ACR

## Origen

El flujo académico original se construyó en Orange y combinó análisis exploratorio, imputación preventiva, transformaciones, normalización MinMax, K-Means, método del codo, Silhouette, visualizaciones y scoring. El archivo examinado contiene 30 nodos y conserva la configuración de cuatro clusters, diez reinicios y 300 iteraciones.

## Mejoras de esta versión

1. Se eliminan rutas locales y dependencias manuales del flujo visual.
2. La ejecución completa se controla mediante un archivo YAML y una línea de comando.
3. Los datos se validan antes de modelar y los errores detienen la ejecución con mensajes claros.
4. La transformación usa one-hot encoding para categorías nominales.
5. Los resultados se almacenan en SQLite y en archivos de intercambio.
6. Las pruebas unitarias verifican calidad, transformación y scoring.
7. GitHub Actions ejecuta las verificaciones en cada cambio.

## Alcance analítico

El modelo agrupa clientes por similitud en variables sociodemográficas, comportamiento de saldo, tenencia de productos, mora y contacto. Los nombres de segmentos se asignan después del modelo para facilitar la interpretación.

El scoring pondera edad, ausencia de mora, formación, actividad laboral y saldo. Se mantiene separado del clustering para evitar que una regla comercial determine de antemano los grupos encontrados.

## Limitaciones

- Los datos públicos del repositorio son sintéticos y solo imitan la estructura del caso.
- La selección de cuatro clusters equilibra métricas e interpretabilidad; no implica que sea universalmente óptima.
- K-Means supone grupos aproximadamente convexos y es sensible a la escala.
- El scoring no estima probabilidad de pago, fraude ni riesgo crediticio.
- Antes de un uso real se requiere revisión de sesgos, privacidad, seguridad, gobierno de datos y validación con responsables del negocio.
