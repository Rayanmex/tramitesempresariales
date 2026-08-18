import os
import sys

# Configurar Django ANTES de importar cualquier modelo
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ventanilla_digital.settings')

# Agregar el directorio actual al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Ahora importar Django y configurar
import django
django.setup()

# Importar modelos después de setup
from apps.tramites.models import Tramite

def main():
    print("🚀 Iniciando importación...")
    print(f"📊 Trámites existentes: {Tramite.objects.count()}")
    
    # Crear un trámite de prueba si no hay
    if Tramite.objects.count() == 0:
        print("📝 Creando trámite de prueba...")
        tramite = Tramite.objects.create(
            homoclave='TEST-001',
            nombre='Licencia de Funcionamiento',
            descripcion='Licencia para operar un negocio',
            descripcion_ciudadana='Permiso para abrir tu negocio',
            nivel_gobierno='municipal',
            tipo_tramite='operacion',
            dependencia='Ayuntamiento Municipal',
            activo=True
        )
        print(f"✅ Creado: {tramite.nombre}")
    
    print(f"✅ Total trámites: {Tramite.objects.count()}")
    print("🎉 Importación completada!")

if __name__ == "__main__":
    main()