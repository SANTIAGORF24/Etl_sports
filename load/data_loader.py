"""
Módulo de carga de datos de voleibol
Este módulo se encarga de guardar los datos transformados en formato CSV
"""
import pandas as pd
import os
import sys
from datetime import datetime
from typing import Dict, List, Optional, Any
import json

# Agregar el directorio padre al path para importar config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config

class VolleyballDataLoader:
    """Cargador de datos de voleibol"""
    
    def __init__(self):
        """Inicializar el cargador con configuración"""
        self.config = Config()
        
    def save_to_csv(self, df: pd.DataFrame, filename: str, index: bool = False) -> bool:
        """
        Guardar DataFrame en formato CSV
        
        Args:
            df: DataFrame a guardar
            filename: Nombre del archivo CSV
            index: Si incluir el índice en el archivo
            
        Returns:
            True si se guardó correctamente, False si no
        """
        try:
            self.config.create_directories()
            filepath = os.path.join(self.config.PROCESSED_DATA_PATH, filename)
            
            # Crear directorio si no existe
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            
            # Guardar CSV con encoding UTF-8
            df.to_csv(filepath, index=index, encoding='utf-8-sig', sep=',')
            
            print(f"✓ Datos guardados en {filepath} ({len(df)} registros)")
            return True
            
        except Exception as e:
            print(f"✗ Error guardando CSV {filename}: {e}")
            return False
            
    def save_to_excel(self, dataframes_dict: Dict[str, pd.DataFrame], filename: str) -> bool:
        """
        Guardar múltiples DataFrames en un archivo Excel con pestañas
        
        Args:
            dataframes_dict: Diccionario con nombre_pestaña: DataFrame
            filename: Nombre del archivo Excel
            
        Returns:
            True si se guardó correctamente, False si no
        """
        try:
            self.config.create_directories()
            filepath = os.path.join(self.config.PROCESSED_DATA_PATH, filename)
            
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                for sheet_name, df in dataframes_dict.items():
                    if not df.empty:
                        # Limitar nombres de pestañas a 31 caracteres (límite de Excel)
                        safe_sheet_name = sheet_name[:31]
                        df.to_excel(writer, sheet_name=safe_sheet_name, index=False)
                        print(f"  ✓ Pestaña '{safe_sheet_name}': {len(df)} registros")
            
            print(f"✓ Archivo Excel guardado en {filepath}")
            return True
            
        except Exception as e:
            print(f"✗ Error guardando Excel {filename}: {e}")
            return False
            
    def create_data_quality_report(self, dataframes_dict: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """
        Crear reporte de calidad de datos
        
        Args:
            dataframes_dict: Diccionario con DataFrames a analizar
            
        Returns:
            DataFrame con métricas de calidad
        """
        print("Creando reporte de calidad de datos...")
        
        quality_metrics = []
        
        for table_name, df in dataframes_dict.items():
            if df.empty:
                continue
                
            # Calcular métricas de calidad
            total_cells = df.shape[0] * df.shape[1]
            null_cells = df.isnull().sum().sum()
            duplicate_rows = df.duplicated().sum()
            
            metrics = {
                'tabla': table_name,
                'total_registros': len(df),
                'total_columnas': len(df.columns),
                'total_celdas': total_cells,
                'celdas_nulas': null_cells,
                'porcentaje_nulos': round((null_cells / total_cells) * 100, 2) if total_cells > 0 else 0,
                'filas_duplicadas': duplicate_rows,
                'porcentaje_duplicados': round((duplicate_rows / len(df)) * 100, 2) if len(df) > 0 else 0,
                'memoria_mb': round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2)
            }
            
            # Agregar métricas por columna para identificar problemas
            numeric_columns = df.select_dtypes(include=['number']).columns
            if len(numeric_columns) > 0:
                metrics['columnas_numericas'] = len(numeric_columns)
                metrics['valores_negativos'] = (df[numeric_columns] < 0).sum().sum()
            else:
                metrics['columnas_numericas'] = 0
                metrics['valores_negativos'] = 0
                
            text_columns = df.select_dtypes(include=['object']).columns
            if len(text_columns) > 0:
                metrics['columnas_texto'] = len(text_columns)
                metrics['celdas_vacias_texto'] = (df[text_columns] == '').sum().sum()
            else:
                metrics['columnas_texto'] = 0
                metrics['celdas_vacias_texto'] = 0
            
            quality_metrics.append(metrics)
        
        quality_df = pd.DataFrame(quality_metrics)
        print(f"✓ Reporte de calidad creado para {len(quality_metrics)} tablas")
        
        return quality_df
        
    def create_summary_statistics(self, dataframes_dict: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """
        Crear estadísticas resumen para el reporte final
        
        Args:
            dataframes_dict: Diccionario con DataFrames
            
        Returns:
            Diccionario con estadísticas
        """
        print("Creando estadísticas resumen...")
        
        summary = {
            'load_date': datetime.now().isoformat(),
            'total_tables': len(dataframes_dict),
            'total_records': sum(len(df) for df in dataframes_dict.values()),
            'tables_summary': {}
        }
        
        for name, df in dataframes_dict.items():
            if not df.empty:
                summary['tables_summary'][name] = {
                    'records': len(df),
                    'columns': len(df.columns),
                    'column_names': list(df.columns),
                    'data_types': df.dtypes.astype(str).to_dict(),
                    'null_counts': df.isnull().sum().to_dict(),
                    'memory_usage_mb': round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2)
                }
                
                # Estadísticas específicas por tipo de datos
                if name == 'games' and 'date' in df.columns:
                    date_col = pd.to_datetime(df['date'], errors='coerce')
                    summary['tables_summary'][name]['date_range'] = {
                        'min_date': date_col.min().isoformat() if date_col.notna().any() else None,
                        'max_date': date_col.max().isoformat() if date_col.notna().any() else None
                    }
                    
                if name == 'teams' and 'country_name' in df.columns:
                    summary['tables_summary'][name]['countries_count'] = df['country_name'].nunique()
                    summary['tables_summary'][name]['top_countries'] = df['country_name'].value_counts().head(5).to_dict()
        
        print("✓ Estadísticas resumen creadas")
        return summary
        
    def save_metadata(self, summary_stats: Dict[str, Any], filename: str = 'load_metadata.json') -> bool:
        """
        Guardar metadatos del proceso de carga
        
        Args:
            summary_stats: Estadísticas resumen
            filename: Nombre del archivo de metadatos
            
        Returns:
            True si se guardó correctamente, False si no
        """
        try:
            filepath = os.path.join(self.config.PROCESSED_DATA_PATH, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(summary_stats, f, indent=2, ensure_ascii=False, default=str)
                
            print(f"✓ Metadatos guardados en {filepath}")
            return True
            
        except Exception as e:
            print(f"✗ Error guardando metadatos: {e}")
            return False
            
    def load_all_data(self, dataframes_dict: Dict[str, pd.DataFrame], 
                     save_excel: bool = True, save_quality_report: bool = True) -> bool:
        """
        Cargar todos los datos transformados en archivos finales
        
        Args:
            dataframes_dict: Diccionario con DataFrames transformados
            save_excel: Si guardar también en formato Excel
            save_quality_report: Si crear reporte de calidad
            
        Returns:
            True si todo se cargó correctamente, False si hubo errores
        """
        print("=== INICIANDO CARGA DE DATOS TRANSFORMADOS ===")
        
        success = True
        loaded_files = []
        
        # Guardar cada DataFrame como CSV individual
        for name, df in dataframes_dict.items():
            if not df.empty:
                csv_filename = f"{name}.csv"
                if self.save_to_csv(df, csv_filename):
                    loaded_files.append(csv_filename)
                else:
                    success = False
        
        # Guardar todos los DataFrames en un Excel con pestañas
        if save_excel and dataframes_dict:
            non_empty_dfs = {name: df for name, df in dataframes_dict.items() if not df.empty}
            if non_empty_dfs:
                excel_filename = f"volleyball_data_complete_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                if self.save_to_excel(non_empty_dfs, excel_filename):
                    loaded_files.append(excel_filename)
                else:
                    success = False
        
        # Crear y guardar reporte de calidad
        if save_quality_report and dataframes_dict:
            quality_report = self.create_data_quality_report(dataframes_dict)
            if not quality_report.empty:
                quality_filename = f"data_quality_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                if self.save_to_csv(quality_report, quality_filename):
                    loaded_files.append(quality_filename)
                else:
                    success = False
        
        # Crear y guardar estadísticas resumen
        summary_stats = self.create_summary_statistics(dataframes_dict)
        summary_stats['loaded_files'] = loaded_files
        summary_stats['load_success'] = success
        
        if self.save_metadata(summary_stats):
            loaded_files.append('load_metadata.json')
        else:
            success = False
        
        # Mostrar resumen final
        print("=== CARGA DE DATOS FINALIZADA ===")
        print(f"Estado: {'✓ EXITOSO' if success else '✗ CON ERRORES'}")
        print(f"Archivos generados: {len(loaded_files)}")
        for file in loaded_files:
            print(f"  - {file}")
        
        # Mostrar estadísticas de datos
        total_records = sum(len(df) for df in dataframes_dict.values())
        print(f"\nEstadísticas de datos:")
        print(f"  - Total de registros cargados: {total_records:,}")
        print(f"  - Total de tablas: {len(dataframes_dict)}")
        
        for name, df in dataframes_dict.items():
            if not df.empty:
                print(f"  - {name.capitalize()}: {len(df):,} registros")
        
        return success
        
    def create_data_dictionary(self, dataframes_dict: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """
        Crear diccionario de datos con descripción de columnas
        
        Args:
            dataframes_dict: Diccionario con DataFrames
            
        Returns:
            DataFrame con el diccionario de datos
        """
        print("Creando diccionario de datos...")
        
        # Definir descripciones de campos
        field_descriptions = {
            # Países
            'country_id': 'Identificador único del país',
            'country_name': 'Nombre del país',
            'country_code': 'Código ISO del país',
            'flag_url': 'URL de la bandera del país',
            
            # Ligas
            'league_id': 'Identificador único de la liga',
            'league_name': 'Nombre de la liga',
            'league_type': 'Tipo de competición (liga/copa)',
            'league_type_es': 'Tipo de competición en español',
            'league_logo': 'URL del logo de la liga',
            'seasons_available': 'Número de temporadas disponibles',
            
            # Equipos
            'team_id': 'Identificador único del equipo',
            'team_name': 'Nombre del equipo',
            'team_code': 'Código/abreviatura del equipo',
            'team_logo': 'URL del logo del equipo',
            'founded_year': 'Año de fundación del equipo',
            
            # Partidos
            'game_id': 'Identificador único del partido',
            'date': 'Fecha del partido',
            'time': 'Hora del partido',
            'timestamp': 'Timestamp Unix del partido',
            'status': 'Estado completo del partido',
            'status_short': 'Estado abreviado del partido',
            'status_es': 'Estado del partido en español',
            'season': 'Temporada del partido',
            'home_team_id': 'ID del equipo local',
            'home_team_name': 'Nombre del equipo local',
            'away_team_id': 'ID del equipo visitante',
            'away_team_name': 'Nombre del equipo visitante',
            'home_sets': 'Sets ganados por el equipo local',
            'away_sets': 'Sets ganados por el equipo visitante',
            'winner': 'Ganador del partido (home/away/draw)',
            'total_sets': 'Total de sets jugados',
            'year': 'Año del partido',
            'month': 'Mes del partido',
            'day_of_week': 'Día de la semana del partido',
            
            # Posiciones
            'position': 'Posición en la tabla',
            'points': 'Puntos acumulados',
            'games_played': 'Partidos jugados',
            'games_won': 'Partidos ganados',
            'games_lost': 'Partidos perdidos',
            'sets_for': 'Sets a favor',
            'sets_against': 'Sets en contra',
            'sets_difference': 'Diferencia de sets',
            'form': 'Forma reciente (W/L)',
            'win_percentage': 'Porcentaje de victorias',
            'recent_form_wins': 'Victorias en forma reciente',
            'recent_form_losses': 'Derrotas en forma reciente',
        }
        
        dictionary_data = []
        
        for table_name, df in dataframes_dict.items():
            if df.empty:
                continue
                
            for column in df.columns:
                data_type = str(df[column].dtype)
                null_count = df[column].isnull().sum()
                null_percentage = round((null_count / len(df)) * 100, 2) if len(df) > 0 else 0
                
                dictionary_entry = {
                    'tabla': table_name,
                    'columna': column,
                    'tipo_dato': data_type,
                    'descripcion': field_descriptions.get(column, 'Sin descripción disponible'),
                    'valores_nulos': null_count,
                    'porcentaje_nulos': null_percentage,
                    'valores_unicos': df[column].nunique() if df[column].dtype == 'object' else 'N/A',
                    'ejemplo_valor': str(df[column].dropna().iloc[0]) if not df[column].dropna().empty else 'N/A'
                }
                dictionary_data.append(dictionary_entry)
        
        dictionary_df = pd.DataFrame(dictionary_data)
        
        # Guardar diccionario de datos
        if not dictionary_df.empty:
            dict_filename = f"data_dictionary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            self.save_to_csv(dictionary_df, dict_filename)
        
        print(f"✓ Diccionario de datos creado con {len(dictionary_df)} campos")
        return dictionary_df

def main():
    """Función principal para pruebas"""
    # Esta función necesitaría datos transformados para funcionar
    # En el pipeline principal se llamará después de la transformación
    loader = VolleyballDataLoader()
    print("Módulo de carga inicializado correctamente")
    print("Para usar este módulo, proporcione DataFrames transformados a load_all_data()")

if __name__ == "__main__":
    main()