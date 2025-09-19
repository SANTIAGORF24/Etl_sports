"""
Script de prueba rápida del pipeline ETL
Ejecuta una versión simplificada para verificar funcionamiento
"""

import os
import sys

# Agregar el directorio actual al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Probar que todos los módulos se importan correctamente"""
    print("🔍 Probando importaciones...")
    
    try:
        from config import Config
        print("✅ Config importado correctamente")
        
        from extract import VolleyballAPIExtractor
        print("✅ Extractor importado correctamente")
        
        from transform import VolleyballDataTransformer
        print("✅ Transformer importado correctamente")
        
        from load import VolleyballDataLoader
        print("✅ Loader importado correctamente")
        
        from src import VolleyballDataVisualizer
        print("✅ Visualizer importado correctamente")
        
        return True
        
    except ImportError as e:
        print(f"❌ Error de importación: {e}")
        return False

def test_configuration():
    """Probar configuración del proyecto"""
    print("\n⚙️ Probando configuración...")
    
    try:
        from config import Config
        config = Config()
        
        print(f"✅ API URL: {config.API_BASE_URL}")
        print(f"✅ API Key configurada: {'Sí' if config.API_KEY else 'No'}")
        print(f"✅ Ruta datos crudos: {config.RAW_DATA_PATH}")
        print(f"✅ Ruta datos procesados: {config.PROCESSED_DATA_PATH}")
        
        # Crear directorios
        config.create_directories()
        print("✅ Directorios creados correctamente")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en configuración: {e}")
        return False

def test_dependencies():
    """Probar que las dependencias están instaladas"""
    print("\n📦 Probando dependencias...")
    
    dependencies = [
        'requests',
        'pandas', 
        'python-dotenv',
        'seaborn',
        'matplotlib',
        'numpy',
        'openpyxl'
    ]
    
    missing = []
    
    for dep in dependencies:
        try:
            __import__(dep.replace('-', '_'))
            print(f"✅ {dep}")
        except ImportError:
            print(f"❌ {dep} - NO INSTALADO")
            missing.append(dep)
    
    if missing:
        print(f"\n⚠️ Dependencias faltantes: {', '.join(missing)}")
        print("Ejecutar: pip install -r requirements.txt")
        return False
    
    return True

def test_api_connection():
    """Probar conexión básica a la API"""
    print("\n🌐 Probando conexión a API...")
    
    try:
        from extract import VolleyballAPIExtractor
        extractor = VolleyballAPIExtractor()
        
        # Probar endpoint simple
        data = extractor._make_request(extractor.config.ENDPOINTS['seasons'])
        
        if data and data.get('response'):
            print(f"✅ API responde correctamente - {len(data['response'])} temporadas disponibles")
            return True
        else:
            print("❌ API no responde correctamente")
            return False
            
    except Exception as e:
        print(f"❌ Error conectando a API: {e}")
        print("💡 Verificar API_KEY en archivo .env")
        return False

def run_quick_test():
    """Ejecutar prueba rápida completa"""
    print("🏐 PRUEBA RÁPIDA DEL PIPELINE ETL DE VOLEIBOL")
    print("=" * 50)
    
    tests = [
        ("Importaciones", test_imports),
        ("Configuración", test_configuration), 
        ("Dependencias", test_dependencies),
        ("Conexión API", test_api_connection)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🧪 Ejecutando: {test_name}")
        if test_func():
            passed += 1
        else:
            print(f"❌ {test_name} falló")
    
    print("\n" + "=" * 50)
    print(f"📊 RESULTADO: {passed}/{total} pruebas pasaron")
    
    if passed == total:
        print("🎉 ¡Todas las pruebas pasaron!")
        print("✅ El sistema está listo para ejecutar el pipeline completo")
        print("\n💡 Para ejecutar el pipeline completo:")
        print("   python main.py")
    else:
        print("⚠️ Algunas pruebas fallaron")
        print("🔧 Revisa los errores antes de ejecutar el pipeline completo")
    
    return passed == total

if __name__ == "__main__":
    success = run_quick_test()
    sys.exit(0 if success else 1)