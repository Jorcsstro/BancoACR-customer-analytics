# Banco ACR — Pipeline de Analítica y Segmentación de Clientes

Proyecto de portafolio que convierte una cartera bancaria en información útil para decisiones comerciales. El flujo automatiza la generación o carga de datos, los controles de calidad, la transformación, la segmentación de clientes, la priorización mediante scoring y la publicación de resultados para reportería.

El caso se originó en un proyecto académico de Inteligencia de Negocios desarrollado en **INACAP** por BJM Solutions. Esta versión amplía el flujo original de Orange con Python, pandas, scikit-learn, SQLite, pruebas automatizadas y un dashboard interactivo de consulta.

## Resultados demostrados

- Procesamiento reproducible de 45.200 registros con 13 variables de cliente.
- Controles automáticos de duplicados, nulos, dominio y rangos.
- Segmentación K-Means con evaluación de k entre 2 y 7 mediante inercia y Silhouette.
- Scoring explicable para seleccionar 200 clientes de referencia.
- Persistencia en SQLite y vistas SQL para análisis operativo.
- Exportación de CSV, JSON, gráficos y un resumen ejecutivo.
- Pruebas unitarias y validación continua con GitHub Actions.

![Distribución de clientes por segmento](outputs/cluster_distribution.png)

![Validación de K-Means](outputs/k_validation.png)

## Arquitectura

\`\`\`mermaid
flowchart TD
    A[Datos CSV o generador] --> B[Controles de calidad]
    B --> C[Transformación e ingeniería]
    C --> D[Evaluación de K]
    D --> E[Segmentación K-Means]
    E --> F[Scoring Top 200]
    F --> G[(SQLite)]
    G --> H[CSV JSON y gráficos]
    G --> I[Dashboard Streamlit]
\`\`\`

## Inicio rápido

Requiere Python 3.11 o superior.

\`\`\`bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux o macOS
source .venv/bin/activate

pip install -r requirements.txt
python scripts/run_pipeline.py
\`\`\`

La ejecución genera una base sintética determinista con el mismo esquema del caso académico. Esto permite mostrar el proyecto públicamente sin compartir información bancaria ni depender del archivo original.

Para abrir el dashboard:

\`\`\`bash
streamlit run dashboard/app.py
\`\`\`

## Uso con un archivo propio

\`\`\`bash
python scripts/run_pipeline.py --input ruta/clientes.csv
\`\`\`

El archivo debe respetar el esquema descrito en [docs/data_dictionary.md](docs/data_dictionary.md). El pipeline acepta los encabezados originales en español y los convierte al modelo interno.

## Salidas

| Archivo | Propósito |
| --- | --- |
| \`data/processed/customers_segmented.csv\` | Clientes con cluster y score |
| \`data/processed/top_200_customers.csv\` | Clientes priorizados |
| \`outputs/cluster_summary.csv\` | Perfil consolidado por segmento |
| \`outputs/k_validation.csv\` | Comparación de inercia y Silhouette |
| \`outputs/run_summary.json\` | Indicadores técnicos de la ejecución |
| \`outputs/executive_summary.md\` | Resumen legible para negocio |
| \`outputs/*.png\` | Gráficos listos para README o presentación |
| \`data/acr_analytics.db\` | Base SQLite con tablas y vistas analíticas |

## Decisiones metodológicas

- El identificador y la fecha de nacimiento se conservan para trazabilidad, pero no forman parte de las distancias de K-Means.
- Las variables categóricas se codifican con one-hot encoding para evitar imponer un orden artificial.
- Los valores extremos de saldo se limitan solo en la matriz del modelo mediante winsorización entre los percentiles 1 y 99. El dato original permanece sin cambios.
- La selección de cuatro clusters conserva la decisión del proyecto original por interpretabilidad comercial, mientras \`k_validation.csv\` documenta alternativas.
- El scoring es una regla de priorización comercial explicable. No se presenta como modelo de riesgo crediticio.

## Calidad y pruebas

\`\`\`bash
python -m unittest discover -s tests -v
python -m compileall src dashboard scripts
\`\`\`

La automatización de GitHub ejecuta estas verificaciones en cada push y pull request.

## Tecnologías

Python, pandas, NumPy, scikit-learn, SQLite, SQL, Matplotlib, Seaborn, Streamlit, PyYAML, pytest y GitHub Actions.

## Autoría

Proyecto académico original desarrollado en **INACAP** por Mayra Riquelme, Benjamín Arriagada y Jorge Castro. Profesionalización técnica y adaptación para portafolio realizada sobre el caso Banco ACR.

## Uso responsable

Los datos incluidos son sintéticos. Los resultados y reglas de scoring tienen fines académicos y de portafolio; no deben utilizarse para aprobar, rechazar o limitar productos financieros reales.
