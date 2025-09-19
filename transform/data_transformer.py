"""
Módulo de transformación de datos de voleibol
Este módulo se encarga de limpiar, normalizar y seleccionar campos relevantes
"""
import pandas as pd
import json
import os
import sys
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
import numpy as np

# Agregar el directorio padre al path para importar config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config

class VolleyballDataTransformer:
    """Transformador de datos de voleibol"""
    
    def __init__(self):
        """Inicializar el transformador con configuración"""
        self.config = Config()
        
    def load_raw_data(self, filename: str) -> Optional[Union[Dict, List]]:
        """
        Cargar datos crudos desde archivo JSON
        
        Args:
            filename: Nombre del archivo JSON
            
        Returns:
            Datos cargados o None si falla
        """
        try:
            filepath = os.path.join(self.config.RAW_DATA_PATH, filename)
            
            if not os.path.exists(filepath):
                print(f"✗ Archivo no encontrado: {filepath}")
                return None
                
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            print(f"✓ Datos cargados desde {filepath}")
            return data
            
        except Exception as e:
            print(f"✗ Error cargando datos: {e}")
            return None
            
    def transform_countries(self, countries_data: List[Dict]) -> pd.DataFrame:
        """
        Transformar datos de países
        
        Args:
            countries_data: Lista de países de la API
            
        Returns:
            DataFrame con países transformados
        """
        print("Transformando datos de países...")
        
        if not countries_data:
            return pd.DataFrame()
            
        # Extraer campos relevantes
        transformed_countries = []
        
        for country in countries_data:
            if isinstance(country, dict):
                country_name = country.get('name') or ''
                country_code = country.get('code')
                
                transformed_country = {
                    'country_id': country.get('id'),
                    'country_name': country_name.strip() if country_name else '',
                    'country_code': country_code.upper() if country_code else None,
                    'flag_url': country.get('flag'),
                }
                transformed_countries.append(transformed_country)
        
        df = pd.DataFrame(transformed_countries)
        
        # Limpiar datos
        df = df.dropna(subset=['country_name'])  # Eliminar países sin nombre
        df = df.drop_duplicates(subset=['country_name'])  # Eliminar duplicados
        df['country_name'] = df['country_name'].str.title()  # Capitalizar nombres
        
        print(f"✓ {len(df)} países transformados")
        return df
        
    def transform_leagues(self, leagues_data: List[Dict]) -> pd.DataFrame:
        """
        Transformar datos de ligas
        
        Args:
            leagues_data: Lista de ligas de la API
            
        Returns:
            DataFrame con ligas transformadas
        """
        print("Transformando datos de ligas...")
        
        if not leagues_data:
            return pd.DataFrame()
            
        transformed_leagues = []
        
        for league in leagues_data:
            if isinstance(league, dict):
                # Extraer información del país anidado
                country_info = league.get('country', {})
                league_name = league.get('name') or ''
                league_type = league.get('type') or ''
                country_name = country_info.get('name') if isinstance(country_info, dict) else None
                country_code = country_info.get('code') if isinstance(country_info, dict) else None
                
                transformed_league = {
                    'league_id': league.get('id'),
                    'league_name': league_name.strip() if league_name else '',
                    'league_type': league_type.lower() if league_type else '',
                    'league_logo': league.get('logo'),
                    'country_id': country_info.get('id') if isinstance(country_info, dict) else None,
                    'country_name': country_name.strip() if country_name else '',
                    'country_code': country_code.upper() if country_code else None,
                    'seasons_available': len(league.get('seasons', [])) if league.get('seasons') else 0
                }
                transformed_leagues.append(transformed_league)
        
        df = pd.DataFrame(transformed_leagues)
        
        # Limpiar datos
        df = df.dropna(subset=['league_name'])
        df = df.drop_duplicates(subset=['league_id'])
        df['league_name'] = df['league_name'].str.title()
        df['country_name'] = df['country_name'].str.title()
        
        # Categorizar tipos de liga
        type_mapping = {
            'league': 'Liga Regular',
            'cup': 'Copa/Torneo',
            '': 'No Especificado'
        }
        df['league_type_es'] = df['league_type'].map(type_mapping).fillna('Otro')
        
        print(f"✓ {len(df)} ligas transformadas")
        return df
        
    def transform_teams(self, teams_data: List[Dict]) -> pd.DataFrame:
        """
        Transformar datos de equipos
        
        Args:
            teams_data: Lista de equipos de la API
            
        Returns:
            DataFrame con equipos transformados
        """
        print("Transformando datos de equipos...")
        
        if not teams_data:
            return pd.DataFrame()
            
        transformed_teams = []
        
        for team in teams_data:
            if isinstance(team, dict):
                country_info = team.get('country', {})
                
                # Manejar valores None de forma segura
                team_name = team.get('name') or ''
                team_code = team.get('code')
                country_name = country_info.get('name') if isinstance(country_info, dict) else None
                country_code = country_info.get('code') if isinstance(country_info, dict) else None
                
                transformed_team = {
                    'team_id': team.get('id'),
                    'team_name': team_name.strip() if team_name else '',
                    'team_code': team_code.upper() if team_code else None,
                    'team_logo': team.get('logo'),
                    'founded_year': team.get('founded'),
                    'country_id': country_info.get('id') if isinstance(country_info, dict) else None,
                    'country_name': country_name.strip() if country_name else '',
                    'country_code': country_code.upper() if country_code else None,
                }
                transformed_teams.append(transformed_team)
        
        df = pd.DataFrame(transformed_teams)
        
        # Limpiar datos
        df = df.dropna(subset=['team_name'])
        df = df.drop_duplicates(subset=['team_id'])
        df['team_name'] = df['team_name'].str.title()
        df['country_name'] = df['country_name'].str.title()
        
        # Validar año de fundación
        current_year = datetime.now().year
        df['founded_year'] = pd.to_numeric(df['founded_year'], errors='coerce')
        df.loc[(df['founded_year'] < 1800) | (df['founded_year'] > current_year), 'founded_year'] = None
        
        print(f"✓ {len(df)} equipos transformados")
        return df
        
    def transform_games(self, games_data: List[Dict]) -> pd.DataFrame:
        """
        Transformar datos de partidos
        
        Args:
            games_data: Lista de partidos de la API
            
        Returns:
            DataFrame con partidos transformados
        """
        print("Transformando datos de partidos...")
        
        if not games_data:
            return pd.DataFrame()
            
        transformed_games = []
        
        for game in games_data:
            if isinstance(game, dict):
                # Extraer información de equipos
                teams_info = game.get('teams', {})
                home_team = teams_info.get('home', {}) if isinstance(teams_info, dict) else {}
                away_team = teams_info.get('away', {}) if isinstance(teams_info, dict) else {}
                
                # Extraer información de league
                league_info = game.get('league', {})
                
                # Extraer resultados
                scores = game.get('scores', {})
                
                # Manejar nombres de forma segura
                league_name = league_info.get('name') if isinstance(league_info, dict) else None
                home_team_name = home_team.get('name') if isinstance(home_team, dict) else None
                away_team_name = away_team.get('name') if isinstance(away_team, dict) else None
                
                transformed_game = {
                    'game_id': game.get('id'),
                    'date': game.get('date'),
                    'time': game.get('time'),
                    'timestamp': game.get('timestamp'),
                    'status': game.get('status', {}).get('long') if isinstance(game.get('status'), dict) else None,
                    'status_short': game.get('status', {}).get('short') if isinstance(game.get('status'), dict) else None,
                    'league_id': league_info.get('id') if isinstance(league_info, dict) else None,
                    'league_name': league_name.strip() if league_name else '',
                    'season': league_info.get('season') if isinstance(league_info, dict) else None,
                    'home_team_id': home_team.get('id') if isinstance(home_team, dict) else None,
                    'home_team_name': home_team_name.strip() if home_team_name else '',
                    'away_team_id': away_team.get('id') if isinstance(away_team, dict) else None,
                    'away_team_name': away_team_name.strip() if away_team_name else '',
                    'home_sets': scores.get('home') if isinstance(scores, dict) else None,
                    'away_sets': scores.get('away') if isinstance(scores, dict) else None,
                }
                transformed_games.append(transformed_game)
        
        df = pd.DataFrame(transformed_games)
        
        if df.empty:
            print("✓ No hay partidos para transformar")
            return df
        
        # Limpiar datos
        df = df.dropna(subset=['game_id'])
        df = df.drop_duplicates(subset=['game_id'])
        
        # Procesar fechas - remover timezone para compatibilidad con Excel
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
        if df['date'].notna().any():
            # Remover timezone si existe
            if df['date'].dt.tz is not None:
                df['date'] = df['date'].dt.tz_localize(None)
        df['year'] = df['date'].dt.year
        df['month'] = df['date'].dt.month
        df['day_of_week'] = df['date'].dt.day_name()
        
        # Limpiar nombres
        df['home_team_name'] = df['home_team_name'].str.title()
        df['away_team_name'] = df['away_team_name'].str.title()
        df['league_name'] = df['league_name'].str.title()
        
        # Determinar ganador
        df['winner'] = None
        mask_finished = df['status_short'] == 'FT'
        df.loc[mask_finished & (df['home_sets'] > df['away_sets']), 'winner'] = 'home'
        df.loc[mask_finished & (df['away_sets'] > df['home_sets']), 'winner'] = 'away'
        df.loc[mask_finished & (df['home_sets'] == df['away_sets']), 'winner'] = 'draw'
        
        # Calcular total de sets
        df['total_sets'] = df['home_sets'].fillna(0) + df['away_sets'].fillna(0)
        
        # Categorizar estado del partido
        status_mapping = {
            'FT': 'Finalizado',
            'NS': 'No Iniciado',
            'LIVE': 'En Vivo',
            'POST': 'Pospuesto',
            'CANC': 'Cancelado',
            'ABD': 'Abandonado'
        }
        df['status_es'] = df['status_short'].map(status_mapping).fillna('Desconocido')
        
        print(f"✓ {len(df)} partidos transformados")
        return df
        
    def transform_standings(self, standings_data: List[Dict]) -> pd.DataFrame:
        """
        Transformar datos de tabla de posiciones
        
        Args:
            standings_data: Lista de posiciones de la API
            
        Returns:
            DataFrame con posiciones transformadas
        """
        print("Transformando datos de tabla de posiciones...")
        
        if not standings_data:
            return pd.DataFrame()
            
        transformed_standings = []
        
        for standing_group in standings_data:
            if isinstance(standing_group, list):
                # Cada grupo puede tener múltiples equipos
                for position in standing_group:
                    if isinstance(position, dict):
                        team_info = position.get('team', {})
                        stats = position.get('all', {}) or position.get('games', {})
                        
                        # Manejar nombre del equipo de forma segura
                        team_name = team_info.get('name') if isinstance(team_info, dict) else None
                        
                        transformed_position = {
                            'position': position.get('rank') or position.get('position'),
                            'team_id': team_info.get('id') if isinstance(team_info, dict) else None,
                            'team_name': team_name.strip() if team_name else '',
                            'points': position.get('points'),
                            'games_played': stats.get('played') if isinstance(stats, dict) else None,
                            'games_won': stats.get('win') if isinstance(stats, dict) else None,
                            'games_lost': stats.get('lose') if isinstance(stats, dict) else None,
                            'sets_for': stats.get('goals', {}).get('for') if isinstance(stats, dict) and isinstance(stats.get('goals'), dict) else None,
                            'sets_against': stats.get('goals', {}).get('against') if isinstance(stats, dict) and isinstance(stats.get('goals'), dict) else None,
                            'form': position.get('form'),
                            'status': position.get('status'),
                            'description': position.get('description'),
                        }
                        transformed_standings.append(transformed_position)
        
        df = pd.DataFrame(transformed_standings)
        
        if df.empty:
            print("✓ No hay tabla de posiciones para transformar")
            return df
        
        # Limpiar datos
        df = df.dropna(subset=['team_name'])
        df['team_name'] = df['team_name'].str.title()
        
        # Convertir columnas numéricas de forma segura
        numeric_columns = ['games_played', 'games_won', 'games_lost', 'sets_for', 'sets_against', 'points']
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Calcular estadísticas derivadas
        df['win_percentage'] = np.where(
            (df['games_played'].fillna(0) > 0) & (df['games_played'].notna()),
            (df['games_won'].fillna(0) / df['games_played'].fillna(1) * 100).round(2),
            0
        )
        
        df['sets_difference'] = df['sets_for'].fillna(0) - df['sets_against'].fillna(0)
        
        # Categorizar forma reciente (últimos 5 partidos) - manejar valores None
        df['recent_form_wins'] = df['form'].astype(str).str.count('W').fillna(0)
        df['recent_form_losses'] = df['form'].astype(str).str.count('L').fillna(0)
        
        print(f"✓ {len(df)} posiciones transformadas")
        return df
        
    def create_summary_statistics(self, games_df: pd.DataFrame, teams_df: pd.DataFrame, 
                                leagues_df: pd.DataFrame) -> Dict[str, Any]:
        """
        Crear estadísticas resumen de los datos transformados
        
        Args:
            games_df: DataFrame de partidos
            teams_df: DataFrame de equipos
            leagues_df: DataFrame de ligas
            
        Returns:
            Diccionario con estadísticas resumen
        """
        print("Creando estadísticas resumen...")
        
        summary = {
            'transformation_date': datetime.now().isoformat(),
            'total_records': {
                'games': len(games_df),
                'teams': len(teams_df),
                'leagues': len(leagues_df)
            },
            'games_statistics': {},
            'teams_statistics': {},
            'leagues_statistics': {}
        }
        
        # Estadísticas de partidos
        if not games_df.empty:
            finished_games = games_df[games_df['status_short'] == 'FT']
            
            summary['games_statistics'] = {
                'total_games': len(games_df),
                'finished_games': len(finished_games),
                'games_by_status': games_df['status_es'].value_counts().to_dict(),
                'games_by_month': games_df['month'].value_counts().to_dict() if 'month' in games_df.columns else {},
                'average_sets_per_game': finished_games['total_sets'].mean() if not finished_games.empty else 0,
                'most_active_league': games_df['league_name'].value_counts().index[0] if not games_df.empty else None
            }
        
        # Estadísticas de equipos
        if not teams_df.empty:
            summary['teams_statistics'] = {
                'total_teams': len(teams_df),
                'teams_by_country': teams_df['country_name'].value_counts().head(10).to_dict(),
                'teams_with_founding_year': teams_df['founded_year'].notna().sum(),
                'oldest_team_year': int(teams_df['founded_year'].min()) if teams_df['founded_year'].notna().any() else None,
                'newest_team_year': int(teams_df['founded_year'].max()) if teams_df['founded_year'].notna().any() else None
            }
        
        # Estadísticas de ligas
        if not leagues_df.empty:
            summary['leagues_statistics'] = {
                'total_leagues': len(leagues_df),
                'leagues_by_type': leagues_df['league_type_es'].value_counts().to_dict(),
                'leagues_by_country': leagues_df['country_name'].value_counts().head(10).to_dict(),
                'average_seasons_per_league': leagues_df['seasons_available'].mean()
            }
        
        print("✓ Estadísticas resumen creadas")
        return summary
        
    def transform_all_data(self) -> Dict[str, pd.DataFrame]:
        """
        Transformar todos los datos disponibles
        
        Returns:
            Diccionario con todos los DataFrames transformados
        """
        print("=== INICIANDO TRANSFORMACIÓN COMPLETA DE DATOS ===")
        
        transformed_data = {}
        
        # Cargar y transformar países
        countries_raw = self.load_raw_data('countries.json')
        if countries_raw:
            transformed_data['countries'] = self.transform_countries(countries_raw)
        
        # Cargar y transformar ligas
        leagues_raw = self.load_raw_data('leagues.json')
        if leagues_raw:
            transformed_data['leagues'] = self.transform_leagues(leagues_raw)
        
        # Cargar y transformar equipos
        teams_raw = self.load_raw_data('teams.json')
        if teams_raw:
            transformed_data['teams'] = self.transform_teams(teams_raw)
        
        # Cargar y transformar partidos
        games_raw = self.load_raw_data('games.json')
        if games_raw:
            transformed_data['games'] = self.transform_games(games_raw)
        
        # Cargar y transformar tabla de posiciones
        standings_raw = self.load_raw_data('standings.json')
        if standings_raw:
            transformed_data['standings'] = self.transform_standings(standings_raw)
        
        # Crear estadísticas resumen
        games_df = transformed_data.get('games', pd.DataFrame())
        teams_df = transformed_data.get('teams', pd.DataFrame())
        leagues_df = transformed_data.get('leagues', pd.DataFrame())
        
        summary_stats = self.create_summary_statistics(games_df, teams_df, leagues_df)
        
        # Guardar estadísticas resumen
        try:
            summary_path = os.path.join(self.config.RAW_DATA_PATH, 'transformation_summary.json')
            with open(summary_path, 'w', encoding='utf-8') as f:
                json.dump(summary_stats, f, indent=2, ensure_ascii=False, default=str)
            print(f"✓ Resumen de transformación guardado en {summary_path}")
        except Exception as e:
            print(f"✗ Error guardando resumen: {e}")
        
        print("=== TRANSFORMACIÓN COMPLETA FINALIZADA ===")
        for name, df in transformed_data.items():
            print(f"{name.capitalize()}: {len(df)} registros")
            
        return transformed_data

def main():
    """Función principal para pruebas"""
    transformer = VolleyballDataTransformer()
    
    try:
        transformed_data = transformer.transform_all_data()
        print("\n✓ Transformación completada exitosamente")
        
        # Mostrar algunas estadísticas
        for name, df in transformed_data.items():
            if not df.empty:
                print(f"\n{name.upper()}:")
                print(f"  - Registros: {len(df)}")
                print(f"  - Columnas: {list(df.columns)}")
                
    except Exception as e:
        print(f"\n✗ Error durante la transformación: {e}")

if __name__ == "__main__":
    main()