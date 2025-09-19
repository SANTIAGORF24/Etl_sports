"""
Archivo de configuración centralizada para el proyecto ETL de Voleibol
"""
import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

class Config:
    """Configuración del proyecto"""
    
    # API Configuration
    API_KEY = os.getenv('API_KEY', 'fe241884d668882befbf2318e3e64766')
    API_BASE_URL = os.getenv('API_BASE_URL', 'https://v1.volleyball.api-sports.io')
    API_HOST = os.getenv('API_HOST', 'v1.volleyball.api-sports.io')
    
    # Headers para las peticiones API
    API_HEADERS = {
        'x-rapidapi-host': API_HOST,
        'x-rapidapi-key': API_KEY
    }
    
    # Rutas de datos
    RAW_DATA_PATH = os.getenv('RAW_DATA_PATH', 'data/raw')
    PROCESSED_DATA_PATH = os.getenv('PROCESSED_DATA_PATH', 'data/processed')
    VISUALIZATIONS_PATH = os.getenv('VISUALIZATIONS_PATH', 'visualizations')
    
    # Parámetros por defecto
    DEFAULT_SEASON = int(os.getenv('DEFAULT_SEASON', '2023'))
    DEFAULT_LEAGUE_ID = int(os.getenv('DEFAULT_LEAGUE_ID', '1'))
    
    # Endpoints de la API
    ENDPOINTS = {
        'countries': f'{API_BASE_URL}/countries',
        'leagues': f'{API_BASE_URL}/leagues',
        'teams': f'{API_BASE_URL}/teams',
        'games': f'{API_BASE_URL}/games',
        'standings': f'{API_BASE_URL}/standings',
        'seasons': f'{API_BASE_URL}/seasons'
    }
    
    @classmethod
    def create_directories(cls):
        """Crear directorios necesarios si no existen"""
        directories = [cls.RAW_DATA_PATH, cls.PROCESSED_DATA_PATH, cls.VISUALIZATIONS_PATH]
        for directory in directories:
            os.makedirs(directory, exist_ok=True)