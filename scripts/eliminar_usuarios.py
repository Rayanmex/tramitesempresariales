# eliminar_usuarios.py
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ventanilla_digital.settings')
django.setup()

from django.contrib.auth.models import User

def eliminar_todos_usuarios():
    print("=" * 60)
    print("🗑️  ELIMINACIÓN DE USUARIOS")
    print("=" * 60)
    
    total = User.objects.count()
    print(f"\n📊 Usuarios encontrados: {total}")
    
    if total == 0:
        print("ℹ️ No hay usuarios para eliminar")
        return
    
    print("\n👤 Usuarios a eliminar:")
    for user in User.objects.all():
        superuser_text = "🔑 SUPERUSER" if user.is_superuser else "👤 usuario"
        print(f"  - {user.username} (ID: {user.id}) - {superuser_text}")
    
    print("\n" + "=" * 60)
    confirmar = input("⚠️ ¿Eliminar TODOS los usuarios? (escribe 'ELIMINAR'): ")
    
    if confirmar == "ELIMINAR":
        User.objects.all().delete()
        print(f"\n✅ {total} usuarios eliminados correctamente")
        print(f"📊 Usuarios restantes: {User.objects.count()}")
    else:
        print("\n❌ Operación cancelada")

if __name__ == "__main__":
    eliminar_todos_usuarios()