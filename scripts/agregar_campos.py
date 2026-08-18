import sqlite3
import os

print("=" * 70)
print("📝 AGREGANDO CAMPOS A LA BASE DE DATOS")
print("=" * 70)

# Ruta a tu base de datos
db_path = 'db.sqlite3'

# Verificar que la base de datos existe
if not os.path.exists(db_path):
    print(f"❌ Error: No se encontró la base de datos {db_path}")
    exit()

print(f"✅ Base de datos encontrada: {db_path}")

# Conectar a la base de datos
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # Verificar las columnas actuales
    cursor.execute("PRAGMA table_info(tramites_tramite)")
    columns = cursor.fetchall()
    column_names = [col[1] for col in columns]
    
    print("\n📋 Columnas actuales de tramites_tramite:")
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")
    
    # Agregar columna telefono si no existe
    if 'telefono' not in column_names:
        cursor.execute("ALTER TABLE tramites_tramite ADD COLUMN telefono varchar(100) NULL")
        print("\n✅ Columna 'telefono' agregada")
    else:
        print("\nℹ️ Columna 'telefono' ya existe")
    
    # Agregar columna direccion si no existe
    if 'direccion' not in column_names:
        cursor.execute("ALTER TABLE tramites_tramite ADD COLUMN direccion text NULL")
        print("✅ Columna 'direccion' agregada")
    else:
        print("ℹ️ Columna 'direccion' ya existe")
    
    conn.commit()
    
    # Verificar que se agregaron
    cursor.execute("PRAGMA table_info(tramites_tramite)")
    columns = cursor.fetchall()
    print("\n📋 Columnas actualizadas de tramites_tramite:")
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")
    
    print("\n✅ ¡Campos agregados exitosamente!")
    
except sqlite3.Error as e:
    print(f"\n❌ Error: {e}")
    
finally:
    conn.close()
    print("\n✅ Conexión cerrada")