# 🏐 Pipeline ETL de Datos de Voleibol

Un pipeline completo de **Extract, Transform, Load (ETL)** para analizar datos de voleibol obtenidos de la API de API-Sports.

## 📋 Descripción del Proyecto

Este proyecto implementa un sistema ETL robusto y escalable que:

- **Extrae** datos de voleibol desde la API de API-Sports
- **Transforma** y limpia los datos para análisis
- **Carga** los datos procesados en formatos CSV y Excel
- **Visualiza** insights clave con gráficas de seaborn

## 🎯 Objetivos

1. Demostrar buenas prácticas de ETL con Python
2. Implementar control de versiones con Git (múltiples ramas)
3. Crear visualizaciones informativas de datos deportivos
4. Desarrollar código modular y escalable

## 🏗️ Arquitectura del Proyecto

```
volleyball-etl/
├── 📁 config/           # Configuración centralizada
├── 📁 extract/          # Módulos de extracción
├── 📁 transform/        # Módulos de transformación
├── 📁 load/             # Módulos de carga
├── 📁 src/              # Visualizaciones y utilidades
├── 📁 data/
│   ├── 📁 raw/          # Datos crudos de la API
│   └── 📁 processed/    # Datos transformados
├── 📁 visualizations/   # Gráficas generadas
├── 🔧 main.py           # Pipeline principal
├── 📦 requirements.txt  # Dependencias
├── ⚙️ .env              # Variables de entorno
└── 📖 README.md         # Documentación
```

## 🔄 Flujo ETL

```mermaid
graph LR
    A[API Voleibol] --> B[Extract]
    B --> C[Transform]
    C --> D[Load]
    D --> E[Visualize]

    B -.-> F[JSON Raw]
    C -.-> G[DataFrames]
    D -.-> H[CSV/Excel]
    E -.-> I[PNG Gráficas]
```

### 🔍 Fase 1: Extract

- Conexión a API-Sports de voleibol
- Extracción de países, ligas, equipos, partidos y posiciones
- Almacenamiento en formato JSON crudo
- Manejo de errores y reintentos

### 🔧 Fase 2: Transform

- Limpieza y normalización de datos
- Validación de tipos de datos
- Creación de campos calculados
- Eliminación de duplicados y valores nulos

### 💾 Fase 3: Load

- Exportación a CSV y Excel
- Generación de reportes de calidad
- Creación de diccionario de datos
- Metadatos del proceso

### 📊 Fase 4: Visualize

- 3 gráficas principales con seaborn
- Análisis de distribuciones y tendencias
- Interpretación de insights

## 🚀 Instalación y Configuración

### Prerrequisitos

- Python 3.8+
- Git
- Conexión a internet (para API)

### 1. Clonar el repositorio

```bash
git clone <URL_DEL_REPOSITORIO>
cd volleyball-etl
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar variables de entorno

Editar el archivo `.env`:

```bash
# API Configuration
API_KEY=tu_api_key_aqui
API_BASE_URL=https://v1.volleyball.api-sports.io
API_HOST=v1.volleyball.api-sports.io

# Data Configuration
RAW_DATA_PATH=data/raw
PROCESSED_DATA_PATH=data/processed
VISUALIZATIONS_PATH=visualizations

# Default Parameters
DEFAULT_SEASON=2023
DEFAULT_LEAGUE_ID=1
```

## 🎮 Uso del Sistema

### Ejecutar Pipeline Completo

```bash
python main.py
```

### Opciones Avanzadas

#### Filtrar por países específicos

```bash
python main.py --countries Brazil Italy Poland
```

#### Solo extracción

```bash
python main.py --extract-only
```

#### Solo transformación

```bash
python main.py --transform-only
```

#### Solo carga

```bash
python main.py --load-only
```

#### Solo visualizaciones

```bash
python main.py --visualizations-only
```

#### Sin archivo Excel

```bash
python main.py --no-excel
```

#### Sin visualizaciones

```bash
python main.py --no-visualizations
```

### Ayuda

```bash
python main.py --help
```

## 📊 Datos Extraídos

### Entidades Principales

| Entidad        | Descripción                  | Campos Clave                   |
| -------------- | ---------------------------- | ------------------------------ |
| **Países**     | Países con ligas de voleibol | id, nombre, código             |
| **Ligas**      | Competiciones de voleibol    | id, nombre, tipo, país         |
| **Equipos**    | Clubes participantes         | id, nombre, año fundación      |
| **Partidos**   | Encuentros deportivos        | fecha, equipos, resultado      |
| **Posiciones** | Tabla de standings           | posición, puntos, estadísticas |

### Métricas Calculadas

- Porcentaje de victorias
- Diferencia de sets
- Tendencias temporales
- Distribuciones geográficas

## 📈 Visualizaciones Generadas

### 1. 🌍 Distribución de Partidos por País

- **Tipo**: Gráfica de barras horizontales
- **Insight**: Países con mayor actividad de voleibol
- **Interpretación**: Identificar mercados principales

### 2. 📅 Línea de Tiempo de Fundación de Equipos

- **Tipo**: Histograma + línea acumulativa
- **Insight**: Evolución histórica del voleibol
- **Interpretación**: Décadas de mayor crecimiento

### 3. 🏆 Análisis de Resultados de Partidos

- **Tipo**: Gráfica combinada (pie + barras + línea)
- **Insight**: Patrones en resultados deportivos
- **Interpretación**: Competitividad y tendencias

## 🔧 Configuración Técnica

### Dependencias Principales

```
requests==2.31.0      # Llamadas HTTP a API
pandas==2.1.4         # Manipulación de datos
seaborn==0.13.0       # Visualizaciones
matplotlib==3.8.2     # Gráficas base
python-dotenv==1.0.0  # Variables de entorno
openpyxl==3.1.2       # Archivos Excel
```

### Variables de Entorno

- `API_KEY`: Clave de acceso a API-Sports
- `API_BASE_URL`: URL base de la API
- Rutas de datos configurables
- Parámetros por defecto

## 📂 Archivos Generados

### Datos Crudos (`data/raw/`)

- `countries.json` - Países disponibles
- `leagues.json` - Ligas extraídas
- `teams.json` - Equipos participantes
- `games.json` - Partidos registrados
- `standings.json` - Tablas de posiciones

### Datos Procesados (`data/processed/`)

- `countries.csv` - Países normalizados
- `leagues.csv` - Ligas limpias
- `teams.csv` - Equipos transformados
- `games.csv` - Partidos procesados
- `standings.csv` - Posiciones calculadas
- `volleyball_data_complete_[timestamp].xlsx` - Archivo Excel completo
- `data_quality_report_[timestamp].csv` - Reporte de calidad
- `data_dictionary_[timestamp].csv` - Diccionario de datos
- `load_metadata.json` - Metadatos del proceso

### Visualizaciones (`visualizations/`)

- `01_partidos_por_pais_[timestamp].png`
- `02_fundacion_equipos_[timestamp].png`
- `03_analisis_resultados_[timestamp].png`

## 🌿 Estrategia de Ramas Git

Este proyecto utiliza las siguientes ramas:

### `main`

- Rama principal estable
- Código de producción
- README principal

### `development`

- Rama de desarrollo activo
- Integración de features
- README específico para desarrollo

### `feature/visualizations`

- Rama para implementar gráficas
- Código de seaborn y matplotlib
- README de visualizaciones

### `release/v1.0`

- Rama de release
- Preparación para producción
- README de release

## 🚨 Manejo de Errores

El sistema incluye manejo robusto de errores:

- **Conexión API**: Reintentos automáticos con backoff exponencial
- **Datos faltantes**: Validación y limpieza automática
- **Archivos**: Verificación de permisos y espacio
- **Formatos**: Conversión segura de tipos de datos

## 📝 Logs y Monitoreo

- Logs detallados de cada fase
- Métricas de tiempo de ejecución
- Reportes de calidad de datos
- Estadísticas de registros procesados

## 🔍 Calidad de Datos

### Validaciones Implementadas

- ✅ Eliminación de duplicados
- ✅ Validación de tipos de datos
- ✅ Normalización de formatos
- ✅ Verificación de rangos válidos
- ✅ Limpieza de caracteres especiales

### Métricas de Calidad

- Porcentaje de valores nulos
- Registros duplicados
- Distribución de tipos de datos
- Uso de memoria

## 🤝 Contribución

1. Fork del repositorio
2. Crear rama feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit cambios (`git commit -am 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crear Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver archivo `LICENSE` para detalles.

## 👥 Autores

- **Proyecto ETL Voleibol** - Implementación inicial

## 🙏 Agradecimientos

- **API-Sports** por proporcionar datos de voleibol
- **Pandas** por las herramientas de manipulación de datos
- **Seaborn** por las capacidades de visualización

## 📞 Soporte

Para reportar problemas o solicitar features:

1. Crear un Issue en GitHub
2. Incluir logs relevantes
3. Describir pasos para reproducir

---

⭐ **¡No olvides dar una estrella al proyecto si te resultó útil!** ⭐
