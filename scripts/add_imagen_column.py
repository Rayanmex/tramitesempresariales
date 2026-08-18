import sqlite3
import os

# Ruta a tu base de datos
db_path = 'db.sqlite3'

# Verificar que la base de datos existe
if not os.path.exists(db_path):
    print(f"Error: No se encontró la base de datos {db_path}")
    exit()

# Conectar a la base de datos
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # Verificar si la columna ya existe
    cursor.execute("PRAGMA table_info(municipios_municipio)")
    columns = cursor.fetchall()
    column_names = [col[1] for col in columns]
    
    print("Columnas actuales:", column_names)
    
    if 'imagen' in column_names:
        print("✅ La columna 'imagen' ya existe")
    else:
        # Agregar la columna
        cursor.execute("ALTER TABLE municipios_municipio ADD COLUMN imagen varchar(100) NULL")
        conn.commit()
        print("✅ Columna 'imagen' agregada correctamente")
        
        # Verificar que se agregó
        cursor.execute("PRAGMA table_info(municipios_municipio)")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]
        print("Columnas actualizadas:", column_names)
        
except sqlite3.Error as e:
    print(f"❌ Error: {e}")
    
finally:
    conn.close()
    print("✅ Conexión cerrada")