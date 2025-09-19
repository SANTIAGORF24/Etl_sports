"""
Pipeline Principal ETL de Voleibol

Este script ejecuta el pipeline completo de Extract, Transform y Load
para datos de voleibol obtenidos de la API de API-Sports.

Autor: Proyecto ETL Voleibol
Fecha: 2025
"""

import os
import sys
import time
import argparse
from datetime import datetime
from typing import Dict, List, Optional

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Importar módulos del proyecto
from config import Config
from extract import VolleyballAPIExtractor
from transform import VolleyballDataTransformer
from load import VolleyballDataLoader
from src import VolleyballDataVisualizer

def print_banner():
    """Mostrar banner de inicio del programa"""
    banner = """
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║        🏐 PIPELINE ETL DE DATOS DE VOLEIBOL 🏐          ║
    ║                                                          ║
    ║  Extract → Transform → Load                              ║
    ║  API-Sports → Pandas → CSV/Excel                        ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    """
    print(banner)

def print_phase_header(phase: str, description: str):
    """Mostrar header de fase"""
    print(f"\n{'='*60}")
    print(f"🔄 FASE {phase}: {description}")
    print(f"{'='*60}")

def print_success(message: str):
    """Mostrar mensaje de éxito"""
    print(f"✅ {message}")

def print_error(message: str):
    """Mostrar mensaje de error"""
    print(f"❌ {message}")

def print_info(message: str):
    """Mostrar mensaje informativo"""
    print(f"ℹ️  {message}")

class VolleyballETLPipeline:
    """Pipeline principal ETL para datos de voleibol"""
    
    def __init__(self):
        """Inicializar el pipeline"""
        self.config = Config()
        self.extractor = VolleyballAPIExtractor()
        self.transformer = VolleyballDataTransformer()
        self.loader = VolleyballDataLoader()
        self.visualizer = VolleyballDataVisualizer()
        
        self.start_time = None
        self.phase_times = {}
        
    def start_timer(self):
        """Iniciar cronómetro del pipeline"""
        self.start_time = time.time()
        
    def phase_timer(self, phase: str):
        """Marcar tiempo de una fase"""
        if self.start_time:
            self.phase_times[phase] = time.time() - self.start_time
            
    def print_timing_summary(self):
        """Mostrar resumen de tiempos"""
        if not self.start_time:
            return
            
        total_time = time.time() - self.start_time
        
        print(f"\n{'='*60}")
        print("⏱️  RESUMEN DE TIEMPOS DE EJECUCIÓN")
        print(f"{'='*60}")
        
        for phase, elapsed in self.phase_times.items():
            print(f"{phase:.<20} {elapsed:.2f} segundos")
            
        print(f"{'TOTAL':.<20} {total_time:.2f} segundos")
        print(f"{'='*60}")
        
    def extract_phase(self, countries_filter: Optional[List[str]] = None) -> bool:
        """
        Ejecutar fase de extracción
        
        Args:
            countries_filter: Lista de países para filtrar datos
            
        Returns:
            True si la extracción fue exitosa
        """
        print_phase_header("1", "EXTRACCIÓN DE DATOS")
        
        try:
            print_info("Iniciando extracción desde API de voleibol...")
            
            # Verificar configuración de API
            if not self.config.API_KEY:
                print_error("API_KEY no configurada en el archivo .env")
                return False
                
            print_info(f"Usando API: {self.config.API_BASE_URL}")
            print_info(f"Países a extraer: {countries_filter or 'Todos disponibles'}")
            
            # Extraer datos
            extracted_data = self.extractor.extract_all_volleyball_data(countries_filter)
            
            if not extracted_data:
                print_error("No se pudieron extraer datos de la API")
                return False
                
            # Verificar que se extrajeron datos útiles
            total_records = sum(len(data) for data in extracted_data.values() if isinstance(data, list))
            
            if total_records == 0:
                print_error("No se extrajeron registros de datos")
                return False
                
            print_success(f"Extracción completada: {total_records} registros totales")
            self.phase_timer("Extracción")
            return True
            
        except Exception as e:
            print_error(f"Error durante la extracción: {str(e)}")
            return False
            
    def transform_phase(self) -> bool:
        """
        Ejecutar fase de transformación
        
        Returns:
            True si la transformación fue exitosa
        """
        print_phase_header("2", "TRANSFORMACIÓN DE DATOS")
        
        try:
            print_info("Iniciando transformación y limpieza de datos...")
            
            # Transformar datos
            transformed_data = self.transformer.transform_all_data()
            
            if not transformed_data:
                print_error("No se pudieron transformar los datos")
                return False
                
            # Verificar que hay datos transformados
            total_records = sum(len(df) for df in transformed_data.values())
            
            if total_records == 0:
                print_error("No se generaron registros transformados")
                return False
                
            print_success(f"Transformación completada: {total_records} registros procesados")
            
            # Mostrar resumen por tabla
            for name, df in transformed_data.items():
                if not df.empty:
                    print_info(f"  - {name.capitalize()}: {len(df)} registros, {len(df.columns)} columnas")
                    
            self.phase_timer("Transformación")
            return True
            
        except Exception as e:
            print_error(f"Error durante la transformación: {str(e)}")
            return False
            
    def load_phase(self, save_excel: bool = True, save_quality_report: bool = True) -> bool:
        """
        Ejecutar fase de carga
        
        Args:
            save_excel: Si guardar en formato Excel
            save_quality_report: Si crear reporte de calidad
            
        Returns:
            True si la carga fue exitosa
        """
        print_phase_header("3", "CARGA DE DATOS")
        
        try:
            print_info("Iniciando carga de datos transformados...")
            
            # Cargar datos transformados desde archivos temporales
            # (En una implementación real, pasaríamos los DataFrames directamente)
            transformed_data = self.transformer.transform_all_data()
            
            if not transformed_data:
                print_error("No hay datos transformados para cargar")
                return False
                
            # Crear diccionario de datos
            data_dictionary = self.loader.create_data_dictionary(transformed_data)
            
            # Cargar datos
            success = self.loader.load_all_data(
                transformed_data,
                save_excel=save_excel,
                save_quality_report=save_quality_report
            )
            
            if not success:
                print_error("Error durante la carga de datos")
                return False
                
            print_success("Carga completada exitosamente")
            print_info(f"Archivos generados en: {self.config.PROCESSED_DATA_PATH}")
            
            self.phase_timer("Carga")
            return True
            
        except Exception as e:
            print_error(f"Error durante la carga: {str(e)}")
            return False
            
    def run_full_pipeline(self, countries_filter: Optional[List[str]] = None,
                         save_excel: bool = True, save_quality_report: bool = True,
                         create_visualizations: bool = True) -> bool:
        """
        Ejecutar pipeline completo ETL
        
        Args:
            countries_filter: Lista de países para filtrar
            save_excel: Si guardar en formato Excel
            save_quality_report: Si crear reporte de calidad
            create_visualizations: Si crear gráficas con seaborn
            
        Returns:
            True si todo el pipeline fue exitoso
        """
        print_banner()
        print_info(f"Iniciando pipeline ETL - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        self.start_timer()
        
        # Crear directorios necesarios
        self.config.create_directories()
        
        # Fase 1: Extract
        if not self.extract_phase(countries_filter):
            print_error("Pipeline detenido en fase de extracción")
            return False
            
        # Fase 2: Transform
        if not self.transform_phase():
            print_error("Pipeline detenido en fase de transformación")
            return False
            
        # Fase 3: Load
        if not self.load_phase(save_excel, save_quality_report):
            print_error("Pipeline detenido en fase de carga")
            return False
            
        # Fase 4: Visualizations (opcional)
        if create_visualizations:
            print_phase_header("4", "CREACIÓN DE VISUALIZACIONES")
            try:
                print_info("Creando gráficas con seaborn...")
                generated_files = self.visualizer.create_all_visualizations()
                if generated_files:
                    print_success(f"Visualizaciones creadas: {len(generated_files)} gráficas")
                    self.phase_timer("Visualizaciones")
                else:
                    print_error("No se pudieron crear visualizaciones")
            except Exception as e:
                print_error(f"Error en visualizaciones: {e}")
                # No fallar el pipeline por errores en visualizaciones
        
        # Resumen final
        self.print_timing_summary()
        print_success("🎉 PIPELINE ETL COMPLETADO EXITOSAMENTE 🎉")
        
        return True

def create_visualizations():
    """Crear visualizaciones de los datos"""
    print_info("Creando visualizaciones con seaborn...")
    try:
        visualizer = VolleyballDataVisualizer()
        generated_files = visualizer.create_all_visualizations()
        if generated_files:
            print_success(f"Visualizaciones creadas: {len(generated_files)} gráficas")
        else:
            print_error("No se pudieron crear visualizaciones")
    except Exception as e:
        print_error(f"Error creando visualizaciones: {e}")

def main():
    """Función principal del programa"""
    parser = argparse.ArgumentParser(description='Pipeline ETL de Datos de Voleibol')
    
    parser.add_argument(
        '--countries',
        nargs='+',
        help='Países específicos para extraer datos (ej: --countries Brazil Italy)',
        default=None
    )
    
    parser.add_argument(
        '--no-excel',
        action='store_true',
        help='No guardar archivo Excel (solo CSV)'
    )
    
    parser.add_argument(
        '--no-quality-report',
        action='store_true',
        help='No crear reporte de calidad de datos'
    )
    
    parser.add_argument(
        '--extract-only',
        action='store_true',
        help='Solo ejecutar fase de extracción'
    )
    
    parser.add_argument(
        '--transform-only',
        action='store_true',
        help='Solo ejecutar fase de transformación'
    )
    
    parser.add_argument(
        '--load-only',
        action='store_true',
        help='Solo ejecutar fase de carga'
    )
    
    parser.add_argument(
        '--no-visualizations',
        action='store_true',
        help='No crear visualizaciones con seaborn'
    )
    
    parser.add_argument(
        '--visualizations-only',
        action='store_true',
        help='Solo crear visualizaciones (requiere datos ya procesados)'
    )
    
    args = parser.parse_args()
    
    # Crear instancia del pipeline
    pipeline = VolleyballETLPipeline()
    
    try:
        # Ejecutar según argumentos
        if args.extract_only:
            print_banner()
            pipeline.start_timer()
            success = pipeline.extract_phase(args.countries)
            pipeline.print_timing_summary()
            
        elif args.transform_only:
            print_banner()
            pipeline.start_timer()
            success = pipeline.transform_phase()
            pipeline.print_timing_summary()
            
        elif args.load_only:
            print_banner()
            pipeline.start_timer()
            success = pipeline.load_phase(
                save_excel=not args.no_excel,
                save_quality_report=not args.no_quality_report
            )
            pipeline.print_timing_summary()
            
        elif args.visualizations_only:
            print_banner()
            pipeline.start_timer()
            create_visualizations()
            pipeline.print_timing_summary()
            success = True
            
        else:
            # Pipeline completo
            success = pipeline.run_full_pipeline(
                countries_filter=args.countries,
                save_excel=not args.no_excel,
                save_quality_report=not args.no_quality_report,
                create_visualizations=not args.no_visualizations
            )
        
        # Código de salida
        sys.exit(0 if success else 1)
        
    except KeyboardInterrupt:
        print_error("\n⏹️  Pipeline interrumpido por el usuario")
        sys.exit(130)
        
    except Exception as e:
        print_error(f"Error inesperado: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()