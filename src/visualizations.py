"""
Módulo de visualización de datos de voleibol
Este módulo crea gráficas con seaborn sobre los datos del ETL
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import sys
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import warnings

# Suprimir warnings de matplotlib
warnings.filterwarnings('ignore')

# Agregar el directorio padre al path para importar config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config

# Configurar estilo de matplotlib/seaborn
plt.style.use('default')
sns.set_palette("husl")
sns.set_context("notebook", font_scale=1.1)

class VolleyballDataVisualizer:
    """Visualizador de datos de voleibol"""
    
    def __init__(self):
        """Inicializar el visualizador"""
        self.config = Config()
        self.config.create_directories()
        
        # Configurar matplotlib para mejor calidad
        plt.rcParams['figure.dpi'] = 300
        plt.rcParams['savefig.dpi'] = 300
        plt.rcParams['font.family'] = 'sans-serif'
        plt.rcParams['axes.grid'] = True
        plt.rcParams['grid.alpha'] = 0.3
        
    def load_processed_data(self) -> Dict[str, pd.DataFrame]:
        """
        Cargar datos procesados desde archivos CSV
        
        Returns:
            Diccionario con DataFrames cargados
        """
        data = {}
        csv_files = {
            'countries': 'countries.csv',
            'leagues': 'leagues.csv',
            'teams': 'teams.csv',
            'games': 'games.csv',
            'standings': 'standings.csv'
        }
        
        for name, filename in csv_files.items():
            filepath = os.path.join(self.config.PROCESSED_DATA_PATH, filename)
            if os.path.exists(filepath):
                try:
                    df = pd.read_csv(filepath, encoding='utf-8-sig')
                    data[name] = df
                    print(f"✓ Cargado {name}: {len(df)} registros")
                except Exception as e:
                    print(f"✗ Error cargando {filename}: {e}")
            else:
                print(f"⚠️ Archivo no encontrado: {filename}")
                
        return data
        
    def save_plot(self, fig, filename: str, title: str = "") -> str:
        """
        Guardar gráfica en archivo
        
        Args:
            fig: Figura de matplotlib
            filename: Nombre del archivo
            title: Título para logging
            
        Returns:
            Ruta completa del archivo guardado
        """
        filepath = os.path.join(self.config.VISUALIZATIONS_PATH, filename)
        
        try:
            fig.savefig(filepath, bbox_inches='tight', facecolor='white', edgecolor='none')
            print(f"✓ Gráfica guardada: {filename}")
            if title:
                print(f"  📊 {title}")
            return filepath
        except Exception as e:
            print(f"✗ Error guardando gráfica {filename}: {e}")
            return ""
            
    def create_games_by_country_chart(self, data: Dict[str, pd.DataFrame]) -> Optional[str]:
        """
        Gráfica 1: Distribución de partidos por país
        
        Args:
            data: Diccionario con DataFrames
            
        Returns:
            Ruta del archivo guardado o None si falla
        """
        print("\n📊 Creando Gráfica 1: Distribución de Partidos por País")
        
        # Verificar datos necesarios
        if 'games' not in data or 'leagues' not in data:
            print("✗ Datos insuficientes para crear la gráfica")
            return None
            
        games_df = data['games']
        leagues_df = data['leagues']
        
        if games_df.empty or leagues_df.empty:
            print("✗ DataFrames vacíos")
            return None
            
        try:
            # Unir datos de partidos con ligas para obtener países
            games_with_countries = games_df.merge(
                leagues_df[['league_id', 'country_name']],
                on='league_id',
                how='left'
            )
            
            # Contar partidos por país
            games_by_country = games_with_countries['country_name'].value_counts().head(15)
            
            if games_by_country.empty:
                print("✗ No hay datos de países para graficar")
                return None
            
            # Crear la gráfica
            fig, ax = plt.subplots(figsize=(12, 8))
            
            # Gráfica de barras horizontales
            bars = ax.barh(range(len(games_by_country)), games_by_country.values, 
                          color=sns.color_palette("viridis", len(games_by_country)))
            
            # Personalizar la gráfica
            ax.set_yticks(range(len(games_by_country)))
            ax.set_yticklabels(games_by_country.index)
            ax.set_xlabel('Número de Partidos', fontsize=12, fontweight='bold')
            ax.set_ylabel('País', fontsize=12, fontweight='bold')
            ax.set_title('Distribución de Partidos de Voleibol por País\n(Top 15 países con más partidos)', 
                        fontsize=14, fontweight='bold', pad=20)
            
            # Agregar valores en las barras
            for i, bar in enumerate(bars):
                width = bar.get_width()
                ax.text(width + 0.5, bar.get_y() + bar.get_height()/2, 
                       f'{int(width)}', ha='left', va='center', fontsize=10)
            
            # Mejorar diseño
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.grid(True, axis='x', alpha=0.3)
            
            plt.tight_layout()
            
            # Interpretación
            interpretation = f"""
            INTERPRETACIÓN:
            • {games_by_country.index[0]} lidera con {games_by_country.iloc[0]} partidos registrados
            • Los primeros 5 países concentran {games_by_country.head(5).sum()} partidos ({(games_by_country.head(5).sum()/games_by_country.sum()*100):.1f}% del total)
            • Total de países con partidos: {len(games_by_country)}
            """
            print(interpretation)
            
            filename = f"01_partidos_por_pais_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            return self.save_plot(fig, filename, "Distribución de Partidos por País")
            
        except Exception as e:
            print(f"✗ Error creando gráfica de partidos por país: {e}")
            return None
        finally:
            plt.close('all')
            
    def create_teams_foundation_timeline(self, data: Dict[str, pd.DataFrame]) -> Optional[str]:
        """
        Gráfica 2: Línea de tiempo de fundación de equipos
        
        Args:
            data: Diccionario con DataFrames
            
        Returns:
            Ruta del archivo guardado o None si falla
        """
        print("\n📊 Creando Gráfica 2: Línea de Tiempo de Fundación de Equipos")
        
        if 'teams' not in data:
            print("✗ Datos de equipos no disponibles")
            return None
            
        teams_df = data['teams']
        
        if teams_df.empty:
            print("✗ DataFrame de equipos vacío")
            return None
            
        try:
            # Filtrar equipos con año de fundación válido
            teams_with_year = teams_df.dropna(subset=['founded_year'])
            teams_with_year = teams_with_year[
                (teams_with_year['founded_year'] >= 1850) & 
                (teams_with_year['founded_year'] <= datetime.now().year)
            ]
            
            if teams_with_year.empty:
                print("✗ No hay datos válidos de años de fundación")
                return None
            
            # Agrupar por década
            teams_with_year['decade'] = (teams_with_year['founded_year'] // 10) * 10
            teams_by_decade = teams_with_year['decade'].value_counts().sort_index()
            
            # Crear la gráfica
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
            
            # Subplot 1: Histograma por década
            ax1.bar(teams_by_decade.index, teams_by_decade.values, 
                   color=sns.color_palette("coolwarm", len(teams_by_decade)), 
                   width=8, alpha=0.8)
            
            ax1.set_xlabel('Década de Fundación', fontsize=12, fontweight='bold')
            ax1.set_ylabel('Número de Equipos', fontsize=12, fontweight='bold')
            ax1.set_title('Equipos de Voleibol Fundados por Década', 
                         fontsize=14, fontweight='bold')
            ax1.grid(True, alpha=0.3)
            
            # Agregar valores en las barras
            for i, (decade, count) in enumerate(teams_by_decade.items()):
                ax1.text(decade, count + 0.1, str(count), ha='center', va='bottom', fontsize=10)
            
            # Subplot 2: Distribución acumulativa
            cumulative = teams_by_decade.cumsum()
            ax2.plot(cumulative.index, cumulative.values, 
                    marker='o', linewidth=3, markersize=8, color='navy')
            ax2.fill_between(cumulative.index, cumulative.values, alpha=0.3, color='lightblue')
            
            ax2.set_xlabel('Década', fontsize=12, fontweight='bold')
            ax2.set_ylabel('Equipos Acumulados', fontsize=12, fontweight='bold')
            ax2.set_title('Evolución Acumulativa de Fundación de Equipos', 
                         fontsize=14, fontweight='bold')
            ax2.grid(True, alpha=0.3)
            
            # Mejorar diseño
            for ax in [ax1, ax2]:
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
            
            plt.tight_layout()
            
            # Interpretación
            most_active_decade = teams_by_decade.idxmax()
            interpretation = f"""
            INTERPRETACIÓN:
            • Década más activa en fundaciones: {most_active_decade}s con {teams_by_decade.max()} equipos
            • Equipos más antiguos: {int(teams_with_year['founded_year'].min())}
            • Equipos más recientes: {int(teams_with_year['founded_year'].max())}
            • Total de equipos con fecha conocida: {len(teams_with_year)}
            """
            print(interpretation)
            
            filename = f"02_fundacion_equipos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            return self.save_plot(fig, filename, "Línea de Tiempo de Fundación de Equipos")
            
        except Exception as e:
            print(f"✗ Error creando gráfica de fundación de equipos: {e}")
            return None
        finally:
            plt.close('all')
            
    def create_game_results_analysis(self, data: Dict[str, pd.DataFrame]) -> Optional[str]:
        """
        Gráfica 3: Análisis de resultados de partidos
        
        Args:
            data: Diccionario con DataFrames
            
        Returns:
            Ruta del archivo guardado o None si falla
        """
        print("\n📊 Creando Gráfica 3: Análisis de Resultados de Partidos")
        
        if 'games' not in data:
            print("✗ Datos de partidos no disponibles")
            return None
            
        games_df = data['games']
        
        if games_df.empty:
            print("✗ DataFrame de partidos vacío")
            return None
            
        try:
            # Filtrar solo partidos finalizados con resultados
            finished_games = games_df[
                (games_df['status_short'] == 'FT') & 
                (games_df['home_sets'].notna()) & 
                (games_df['away_sets'].notna())
            ]
            
            if finished_games.empty:
                print("✗ No hay partidos finalizados con resultados")
                return None
            
            # Crear la figura con subplots
            fig = plt.figure(figsize=(15, 10))
            gs = fig.add_gridspec(2, 2, height_ratios=[1, 1], width_ratios=[1, 1])
            
            # Subplot 1: Distribución de sets totales por partido
            ax1 = fig.add_subplot(gs[0, 0])
            sets_distribution = finished_games['total_sets'].value_counts().sort_index()
            
            colors = sns.color_palette("Set2", len(sets_distribution))
            wedges, texts, autotexts = ax1.pie(sets_distribution.values, 
                                              labels=[f'{int(sets)} sets' for sets in sets_distribution.index],
                                              autopct='%1.1f%%', 
                                              colors=colors,
                                              startangle=90)
            
            ax1.set_title('Distribución de Sets Totales por Partido', 
                         fontsize=12, fontweight='bold')
            
            # Subplot 2: Victorias por margen de sets
            ax2 = fig.add_subplot(gs[0, 1])
            finished_games['set_difference'] = abs(finished_games['home_sets'] - finished_games['away_sets'])
            margin_counts = finished_games['set_difference'].value_counts().sort_index()
            
            bars = ax2.bar(margin_counts.index, margin_counts.values, 
                          color=sns.color_palette("viridis", len(margin_counts)))
            
            ax2.set_xlabel('Diferencia de Sets', fontsize=10, fontweight='bold')
            ax2.set_ylabel('Número de Partidos', fontsize=10, fontweight='bold')
            ax2.set_title('Distribución por Margen de Victoria', fontsize=12, fontweight='bold')
            ax2.grid(True, alpha=0.3)
            
            # Agregar valores en las barras
            for bar in bars:
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                        f'{int(height)}', ha='center', va='bottom', fontsize=9)
            
            # Subplot 3: Tendencia temporal de partidos (si hay datos de fecha)
            ax3 = fig.add_subplot(gs[1, :])
            
            if 'date' in finished_games.columns:
                finished_games['date'] = pd.to_datetime(finished_games['date'], errors='coerce')
                games_with_date = finished_games.dropna(subset=['date'])
                
                if not games_with_date.empty:
                    # Agrupar por mes
                    games_with_date['year_month'] = games_with_date['date'].dt.to_period('M')
                    monthly_games = games_with_date['year_month'].value_counts().sort_index()
                    
                    if len(monthly_games) > 1:
                        ax3.plot(range(len(monthly_games)), monthly_games.values, 
                                marker='o', linewidth=2, markersize=6, color='darkred')
                        ax3.fill_between(range(len(monthly_games)), monthly_games.values, 
                                       alpha=0.3, color='lightcoral')
                        
                        ax3.set_xlabel('Período de Tiempo', fontsize=12, fontweight='bold')
                        ax3.set_ylabel('Partidos por Mes', fontsize=12, fontweight='bold')
                        ax3.set_title('Actividad de Partidos a lo Largo del Tiempo', 
                                     fontsize=12, fontweight='bold')
                        ax3.grid(True, alpha=0.3)
                        
                        # Personalizar etiquetas del eje x
                        tick_positions = range(0, len(monthly_games), max(1, len(monthly_games)//6))
                        ax3.set_xticks(tick_positions)
                        ax3.set_xticklabels([str(monthly_games.index[i]) for i in tick_positions], 
                                          rotation=45)
                    else:
                        ax3.text(0.5, 0.5, 'Datos insuficientes para mostrar tendencia temporal', 
                                ha='center', va='center', transform=ax3.transAxes, fontsize=12)
                else:
                    ax3.text(0.5, 0.5, 'No hay datos de fecha válidos', 
                            ha='center', va='center', transform=ax3.transAxes, fontsize=12)
            else:
                ax3.text(0.5, 0.5, 'Columna de fecha no disponible', 
                        ha='center', va='center', transform=ax3.transAxes, fontsize=12)
            
            # Mejorar diseño general
            plt.tight_layout()
            
            # Interpretación
            avg_sets = finished_games['total_sets'].mean()
            most_common_sets = finished_games['total_sets'].mode().iloc[0] if not finished_games['total_sets'].mode().empty else 'N/A'
            close_games = len(finished_games[finished_games['set_difference'] <= 1])
            
            interpretation = f"""
            INTERPRETACIÓN:
            • Promedio de sets por partido: {avg_sets:.1f}
            • Número de sets más común: {most_common_sets}
            • Partidos reñidos (diferencia ≤1 set): {close_games} ({close_games/len(finished_games)*100:.1f}% del total)
            • Total de partidos analizados: {len(finished_games)}
            """
            print(interpretation)
            
            filename = f"03_analisis_resultados_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            return self.save_plot(fig, filename, "Análisis de Resultados de Partidos")
            
        except Exception as e:
            print(f"✗ Error creando gráfica de análisis de resultados: {e}")
            return None
        finally:
            plt.close('all')
            
    def create_all_visualizations(self) -> List[str]:
        """
        Crear todas las visualizaciones del proyecto
        
        Returns:
            Lista con rutas de archivos generados
        """
        print("\n" + "="*60)
        print("🎨 INICIANDO CREACIÓN DE VISUALIZACIONES")
        print("="*60)
        
        # Cargar datos procesados
        data = self.load_processed_data()
        
        if not data:
            print("✗ No se pudieron cargar datos procesados")
            return []
        
        generated_files = []
        
        # Crear las 3 gráficas principales
        visualizations = [
            ("Partidos por País", self.create_games_by_country_chart),
            ("Fundación de Equipos", self.create_teams_foundation_timeline),
            ("Análisis de Resultados", self.create_game_results_analysis)
        ]
        
        for viz_name, viz_function in visualizations:
            try:
                print(f"\n🔄 Creando visualización: {viz_name}")
                file_path = viz_function(data)
                if file_path:
                    generated_files.append(file_path)
                    print(f"✅ {viz_name} completada")
                else:
                    print(f"❌ Error en {viz_name}")
            except Exception as e:
                print(f"❌ Error inesperado en {viz_name}: {e}")
        
        # Resumen final
        print("\n" + "="*60)
        print("📊 RESUMEN DE VISUALIZACIONES GENERADAS")
        print("="*60)
        print(f"✅ Visualizaciones exitosas: {len(generated_files)}/3")
        print(f"📁 Ubicación: {self.config.VISUALIZATIONS_PATH}")
        
        if generated_files:
            print("\n📋 Archivos generados:")
            for i, file_path in enumerate(generated_files, 1):
                filename = os.path.basename(file_path)
                print(f"  {i}. {filename}")
        
        return generated_files

def main():
    """Función principal para pruebas"""
    visualizer = VolleyballDataVisualizer()
    
    try:
        generated_files = visualizer.create_all_visualizations()
        
        if generated_files:
            print(f"\n🎉 ¡Visualizaciones completadas exitosamente!")
            print(f"📊 {len(generated_files)} gráficas generadas")
        else:
            print(f"\n⚠️ No se pudieron generar visualizaciones")
            print("Verifique que el ETL haya sido ejecutado y los datos estén disponibles")
            
    except Exception as e:
        print(f"\n❌ Error durante la creación de visualizaciones: {e}")

if __name__ == "__main__":
    main()