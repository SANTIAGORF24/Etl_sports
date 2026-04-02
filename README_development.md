# 🔧 Development Branch - ETL Sports Pipeline

## 🎯 Propósito de la Rama

Esta rama contiene el **desarrollo completo de los módulos ETL** con todas las funcionalidades implementadas para extracción, transformación y carga de datos de voleibol.

## 🚀 Cambios Principales y Decisiones Técnicas

### ✨ Módulos Implementados

1. **Extract Module (`extract/volleyball_extractor.py`)**
   - Integración completa con API-Sports Volleyball API
   - Manejo de rate limiting (10 requests/minute)
   - Sistema de retry automático para errores de red
   - Extracción de: países, ligas, equipos, partidos, standings

2. **Transform Module (`transform/data_transformer.py`)**
   - Limpieza y normalización de datos JSON
   - Manejo robusto de valores None/null
   - Conversión de tipos de datos seguros
   - Procesamiento de fechas y timestamps

3. **Load Module (`load/data_loader.py`)**
   - Exportación a múltiples formatos (CSV, Excel)
   - Generación de reportes de calidad de datos
   - Creación de diccionarios de datos
   - Manejo de timezone para compatibilidad Excel

### 🏗️ Arquitectura Técnica

- **Patrón de diseño**: Modular ETL con separación de responsabilidades
- **Manejo de errores**: Try-catch comprehensivo con logging detallado
- **Configuración**: Centralizada en `config/settings.py`
- **API Integration**: Rate limiting y retry logic profesional

### 🔧 Decisiones de Implementación

1. **Rate Limiting**: Implementado sleep de 6 segundos entre requests
2. **Error Handling**: Continuación del pipeline aunque fallen requests individuales
3. **Data Validation**: Verificación de None values antes de procesamiento
4. **Memory Management**: Procesamiento por chunks para datasets grandes

## 📋 Cómo Ejecutar esta Versión del ETL

### Prerequisitos
```bash
# Instalar dependencias específicas
pip install pandas==2.1.4 requests==2.31.0 python-dotenv==1.0.0 openpyxl==3.1.2
```

### Configuración
```bash
# Crear archivo .env (NO incluido en repo)
echo "API_SPORTS_KEY=tu_api_key_aqui" > .env
```

### Ejecución Completa
```bash
# Pipeline completo
python main.py

# Solo extracción (desarrollo/testing)
python main.py --extract-only

# Solo transformación
python main.py --transform-only

# Solo carga
python main.py --load-only
```

### Ejecución por Países Específicos
```bash
# Países específicos
python main.py --countries "Brazil,Italy,France"

# Un solo país
python main.py --countries "Brazil"
```

## 📊 Datos Procesados

### Tablas Generadas
- **Countries**: 55+ países con información de voleibol
- **Leagues**: Ligas y competiciones por temporada
- **Teams**: Equipos con detalles completos
- **Games**: Partidos con resultados y estadísticas
- **Standings**: Tablas de posiciones actualizadas

### Formatos de Salida
- `data/processed/*.csv` - Archivos CSV individuales
- `data/processed/volleyball_data_complete_*.xlsx` - Excel con múltiples pestañas
- `data/processed/data_quality_report_*.csv` - Reporte de calidad
- `data/processed/data_dictionary_*.csv` - Diccionario de campos

## 🧪 Testing y Validación

```bash
# Verificar configuración
python test_setup.py

# Probar conexión API
python -c "from extract.volleyball_extractor import VolleyballAPIExtractor; print('API OK')"

# Validar transformaciones
python -c "from transform.data_transformer import DataTransformer; print('Transform OK')"
```

## 🔍 Monitoring y Logs

- **Rate Limiting**: Monitoreo automático de límites API
- **Error Logging**: Registro detallado de errores y warnings
- **Progress Tracking**: Contadores de registros procesados
- **Performance Metrics**: Tiempos de ejecución por fase

## 🚧 Estado de Desarrollo

- ✅ **Extract**: Completamente funcional
- ✅ **Transform**: Robusto con manejo de edge cases
- ✅ **Load**: Múltiples formatos soportados
- ⚠️ **Visualizations**: Pendiente para rama feature/visualizations

## 🔄 Workflow de Desarrollo

```bash
# Trabajar en desarrollo
git checkout development

# Probar cambios
python main.py --extract-only

# Commit cambios
git add .
git commit -m "feat: nueva funcionalidad ETL"

# Push a development
git push origin development
```

---
**Rama**: development | **Versión**: 2.0.0-dev | **Estado**: ETL Core Completo