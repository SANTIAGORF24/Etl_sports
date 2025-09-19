"""
Módulo de extracción de datos de la API de Voleibol
Este módulo se encarga de extraer datos de diferentes endpoints de la API
"""
import requests
import json
import os
import time
from datetime import datetime
from typing import Dict, List, Optional, Any
import sys

# Agregar el directorio padre al path para importar config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config

class VolleyballAPIExtractor:
    """Extractor de datos de la API de Voleibol"""
    
    def __init__(self):
        """Inicializar el extractor con configuración"""
        self.config = Config()
        self.session = requests.Session()
        self.session.headers.update(self.config.API_HEADERS)
        
    def _make_request(self, endpoint: str, params: Optional[Dict] = None, max_retries: int = 3) -> Optional[Dict]:
        """
        Realizar petición HTTP con manejo de errores y reintentos
        
        Args:
            endpoint: URL del endpoint
            params: Parámetros de consulta
            max_retries: Número máximo de reintentos
            
        Returns:
            Diccionario con la respuesta o None si falla
        """
        for attempt in range(max_retries):
            try:
                response = self.session.get(endpoint, params=params, timeout=30)
                response.raise_for_status()
                
                data = response.json()
                
                # Verificar si hay errores en la respuesta de la API
                if data.get('errors'):
                    print(f"Error en la API: {data['errors']}")
                    return None
                    
                return data
                
            except requests.exceptions.RequestException as e:
                print(f"Error en petición (intento {attempt + 1}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Backoff exponencial
                else:
                    print(f"Falló después de {max_retries} intentos")
                    return None
                    
    def extract_countries(self) -> Optional[List[Dict]]:
        """
        Extraer lista de países disponibles
        
        Returns:
            Lista de países o None si falla
        """
        print("Extrayendo países...")
        data = self._make_request(self.config.ENDPOINTS['countries'])
        
        if data and data.get('response'):
            print(f"✓ Extraídos {len(data['response'])} países")
            return data['response']
        
        print("✗ No se pudieron extraer países")
        return None
        
    def extract_seasons(self) -> Optional[List[int]]:
        """
        Extraer lista de temporadas disponibles
        
        Returns:
            Lista de temporadas o None si falla
        """
        print("Extrayendo temporadas...")
        data = self._make_request(self.config.ENDPOINTS['seasons'])
        
        if data and data.get('response'):
            print(f"✓ Extraídas {len(data['response'])} temporadas")
            return data['response']
        
        print("✗ No se pudieron extraer temporadas")
        return None
        
    def extract_leagues(self, country: Optional[str] = None, season: Optional[int] = None) -> Optional[List[Dict]]:
        """
        Extraer ligas de voleibol
        
        Args:
            country: Nombre del país (opcional)
            season: Temporada (opcional)
            
        Returns:
            Lista de ligas o None si falla
        """
        params = {}
        if country:
            params['country'] = country
        if season:
            params['season'] = season
            
        print(f"Extrayendo ligas{f' para {country}' if country else ''}{f' temporada {season}' if season else ''}...")
        data = self._make_request(self.config.ENDPOINTS['leagues'], params)
        
        if data and data.get('response'):
            print(f"✓ Extraídas {len(data['response'])} ligas")
            return data['response']
        
        print("✗ No se pudieron extraer ligas")
        return None
        
    def extract_teams(self, league_id: Optional[int] = None, season: Optional[int] = None, 
                     country: Optional[str] = None) -> Optional[List[Dict]]:
        """
        Extraer equipos de voleibol
        
        Args:
            league_id: ID de la liga (opcional)
            season: Temporada (opcional)
            country: País (opcional)
            
        Returns:
            Lista de equipos o None si falla
        """
        params = {}
        if league_id:
            params['league'] = league_id
        if season:
            params['season'] = season
        if country:
            params['country'] = country
            
        print(f"Extrayendo equipos{f' de liga {league_id}' if league_id else ''}{f' temporada {season}' if season else ''}...")
        data = self._make_request(self.config.ENDPOINTS['teams'], params)
        
        if data and data.get('response'):
            print(f"✓ Extraídos {len(data['response'])} equipos")
            return data['response']
        
        print("✗ No se pudieron extraer equipos")
        return None
        
    def extract_games(self, league_id: Optional[int] = None, season: Optional[int] = None,
                     team_id: Optional[int] = None, date: Optional[str] = None) -> Optional[List[Dict]]:
        """
        Extraer partidos de voleibol
        
        Args:
            league_id: ID de la liga (opcional)
            season: Temporada (opcional)
            team_id: ID del equipo (opcional)
            date: Fecha en formato YYYY-MM-DD (opcional)
            
        Returns:
            Lista de partidos o None si falla
        """
        params = {}
        if league_id:
            params['league'] = league_id
        if season:
            params['season'] = season
        if team_id:
            params['team'] = team_id
        if date:
            params['date'] = date
            
        print(f"Extrayendo partidos{f' de liga {league_id}' if league_id else ''}{f' temporada {season}' if season else ''}...")
        data = self._make_request(self.config.ENDPOINTS['games'], params)
        
        if data and data.get('response'):
            print(f"✓ Extraídos {len(data['response'])} partidos")
            return data['response']
        
        print("✗ No se pudieron extraer partidos")
        return None
        
    def extract_standings(self, league_id: int, season: int) -> Optional[List[Dict]]:
        """
        Extraer tabla de posiciones
        
        Args:
            league_id: ID de la liga (requerido)
            season: Temporada (requerido)
            
        Returns:
            Lista de posiciones o None si falla
        """
        params = {
            'league': league_id,
            'season': season
        }
        
        print(f"Extrayendo tabla de posiciones para liga {league_id} temporada {season}...")
        data = self._make_request(self.config.ENDPOINTS['standings'], params)
        
        if data and data.get('response'):
            print(f"✓ Extraída tabla de posiciones")
            return data['response']
        
        print("✗ No se pudo extraer tabla de posiciones")
        return None
        
    def save_raw_data(self, data: Any, filename: str) -> bool:
        """
        Guardar datos en formato JSON crudo
        
        Args:
            data: Datos a guardar
            filename: Nombre del archivo
            
        Returns:
            True si se guardó correctamente, False si no
        """
        try:
            self.config.create_directories()
            filepath = os.path.join(self.config.RAW_DATA_PATH, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                
            print(f"✓ Datos guardados en {filepath}")
            return True
            
        except Exception as e:
            print(f"✗ Error guardando datos: {e}")
            return False
            
    def extract_all_volleyball_data(self, countries_filter: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Extraer todos los datos principales de voleibol
        
        Args:
            countries_filter: Lista de países para filtrar (opcional)
            
        Returns:
            Diccionario con todos los datos extraídos
        """
        print("=== INICIANDO EXTRACCIÓN COMPLETA DE DATOS DE VOLEIBOL ===")
        
        extracted_data = {
            'extraction_date': datetime.now().isoformat(),
            'countries': [],
            'seasons': [],
            'leagues': [],
            'teams': [],
            'games': [],
            'standings': []
        }
        
        # 1. Extraer países
        countries = self.extract_countries()
        if countries:
            extracted_data['countries'] = countries
            self.save_raw_data(countries, 'countries.json')
        
        # 2. Extraer temporadas
        seasons = self.extract_seasons()
        if seasons:
            extracted_data['seasons'] = seasons
            self.save_raw_data(seasons, 'seasons.json')
        
        # 3. Extraer ligas (con filtro de países si se especifica)
        all_leagues = []
        if countries_filter:
            for country in countries_filter:
                leagues = self.extract_leagues(country=country, season=self.config.DEFAULT_SEASON)
                if leagues:
                    all_leagues.extend(leagues)
        else:
            # Extraer algunas ligas principales
            leagues = self.extract_leagues(season=self.config.DEFAULT_SEASON)
            if leagues:
                all_leagues = leagues[:10]  # Limitar a 10 ligas para no sobrecargar
                
        if all_leagues:
            extracted_data['leagues'] = all_leagues
            self.save_raw_data(all_leagues, 'leagues.json')
        
        # 4. Extraer equipos y partidos para las primeras ligas
        all_teams = []
        all_games = []
        
        for league in all_leagues[:3]:  # Solo las primeras 3 ligas para no sobrecargar
            league_id = league.get('id')
            if league_id:
                # Extraer equipos
                teams = self.extract_teams(league_id=league_id, season=self.config.DEFAULT_SEASON)
                if teams:
                    all_teams.extend(teams)
                
                # Extraer partidos
                games = self.extract_games(league_id=league_id, season=self.config.DEFAULT_SEASON)
                if games:
                    all_games.extend(games)
                
                # Extraer tabla de posiciones
                standings = self.extract_standings(league_id, self.config.DEFAULT_SEASON)
                if standings:
                    extracted_data['standings'].extend(standings)
        
        if all_teams:
            extracted_data['teams'] = all_teams
            self.save_raw_data(all_teams, 'teams.json')
            
        if all_games:
            extracted_data['games'] = all_games
            self.save_raw_data(all_games, 'games.json')
            
        if extracted_data['standings']:
            self.save_raw_data(extracted_data['standings'], 'standings.json')
        
        # Guardar resumen completo
        self.save_raw_data(extracted_data, 'volleyball_complete_data.json')
        
        print("=== EXTRACCIÓN COMPLETA FINALIZADA ===")
        print(f"Países: {len(extracted_data['countries'])}")
        print(f"Temporadas: {len(extracted_data['seasons'])}")
        print(f"Ligas: {len(extracted_data['leagues'])}")
        print(f"Equipos: {len(extracted_data['teams'])}")
        print(f"Partidos: {len(extracted_data['games'])}")
        print(f"Tablas de posiciones: {len(extracted_data['standings'])}")
        
        return extracted_data

def main():
    """Función principal para pruebas"""
    extractor = VolleyballAPIExtractor()
    
    # Extraer datos de algunos países específicos
    countries_filter = ['Brazil', 'Italy', 'Poland', 'USA']
    
    try:
        data = extractor.extract_all_volleyball_data(countries_filter)
        print("\n✓ Extracción completada exitosamente")
        
    except Exception as e:
        print(f"\n✗ Error durante la extracción: {e}")

if __name__ == "__main__":
    main()