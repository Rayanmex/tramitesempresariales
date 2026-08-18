#!/usr/bin/env python
import os
import sys
import pandas as pd
from datetime import datetime

# Limpiar variables de entorno
if 'DJANGO_SETTINGS_MODULE' in os.environ:
    del os.environ['DJANGO_SETTINGS_MODULE']

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ventanilla_digital.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Importar Django y configurar
import django
django.setup()

# Importar modelos
from apps.tramites.models import Tramite

def importar_tramites_excel(ruta_excel):
    """Importa trámites desde el archivo Excel"""
    
    print(f"📂 Leyendo archivo: {ruta_excel}")
    
    if not os.path.exists(ruta_excel):
        print(f"❌ ERROR: No se encuentra el archivo")
        return 0
    
    try:
        df = pd.read_excel(ruta_excel)
        print(f"📊 Archivo cargado: {len(df)} registros")
        print("="*60)
    except Exception as e:
        print(f"❌ Error al leer: {e}")
        return 0
    
    contador = 0
    errores = []
    
    # Mapeo de tipos
    tipo_map = {
        'Constancia': 'constitucion',
        'Inscripción': 'operacion',
        'Convenio': 'operacion',
        'Certificación': 'operacion',
        'Permiso': 'operacion',
        'Licencia': 'operacion',
        'Asesoría': 'operacion',
        'Otro': 'otros',
        'Social': 'social',
        'Fiscal': 'fiscal',
        'Ambiental': 'ambiental',
        'Construcción': 'construccion',
    }
    
    for index, row in df.iterrows():
        try:
            # Obtener homoclave
            homoclave = row.get('TraHomoclave', '')
            if pd.isna(homoclave) or homoclave == '':
                homoclave = f'TEMP-{index:04d}'
            
            # Tipo de trámite
            tipo_tramite_valor = row.get('TipoTramite', '')
            if pd.isna(tipo_tramite_valor):
                tipo_tramite_valor = ''
            tipo_tramite = tipo_map.get(str(tipo_tramite_valor), 'otros')
            
            # Nivel de gobierno
            dep_nombre = str(row.get('DepNombre', ''))
            if 'Federal' in dep_nombre:
                nivel_gobierno = 'federal'
            elif 'Municipal' in dep_nombre:
                nivel_gobierno = 'municipal'
            else:
                nivel_gobierno = 'estatal'
            
            # Costo
            tiene_costo = str(row.get('TraCosto', '')).upper() == 'VERDADERO'
            costo_promedio = None
            if pd.notna(row.get('Monto')):
                try:
                    costo_promedio = float(row['Monto'])
                except:
                    costo_promedio = None
            
            # Requisitos
            num_requisitos = 0
            if pd.notna(row.get('NumRequisitos')):
                try:
                    num_requisitos = int(row['NumRequisitos'])
                except:
                    num_requisitos = 0
            
            # Porcentaje digital
            porcentaje_digital = 0
            if str(row.get('CompletamenteLinea', '')).upper() == 'VERDADERO':
                porcentaje_digital = 100
            elif str(row.get('ExisteWebTramite', '')).upper() == 'VERDADERO':
                porcentaje_digital = 50
            
            # Vigencia
            vigencia = str(row.get('Vigencia', 'Indefinido'))
            if pd.isna(vigencia) or vigencia == 'nan':
                vigencia = 'Indefinido'
            
            # Plazo máximo
            plazo_maximo = str(row.get('PlazoMaximo', ''))
            if pd.isna(plazo_maximo) or plazo_maximo == 'nan':
                plazo_maximo = ''
            
            # Requisitos texto
            requisitos_texto = str(row.get('ListRequisitos', ''))
            if pd.isna(requisitos_texto) or requisitos_texto == 'nan':
                requisitos_texto = ''
            
            # URL
            url_tramite = str(row.get('CnUrl', ''))
            if pd.isna(url_tramite) or url_tramite == 'nan':
                url_tramite = ''
            
            # Frecuencia anual
            frecuencia_anual = None
            if pd.notna(row.get('FrecAnual')):
                try:
                    frecuencia_anual = int(row['FrecAnual'])
                except:
                    frecuencia_anual = None
            
            # Crear o actualizar trámite
            tramite, created = Tramite.objects.update_or_create(
                homoclave=str(homoclave),
                defaults={
                    'nombre': str(row.get('TraNombre', 'Sin nombre'))[:500],
                    'descripcion': str(row.get('TraDescripcionCiudadana', ''))[:2000],
                    'descripcion_ciudadana': str(row.get('TraDescripcionCiudadana', ''))[:2000],
                    'nivel_gobierno': nivel_gobierno,
                    'entidad': str(row.get('Entidad', 'Tabasco'))[:100] if pd.notna(row.get('Entidad')) else 'Tabasco',
                    'municipio': str(row.get('Municipio', ''))[:100] if pd.notna(row.get('Municipio')) and row.get('Municipio') != 'No aplica' else '',
                    'dependencia': str(row.get('DepNombre', ''))[:300] if pd.notna(row.get('DepNombre')) else '',
                    'unidad_administrativa': str(row.get('UniNombre', ''))[:300] if pd.notna(row.get('UniNombre')) else '',
                    'siglas_dependencia': str(row.get('DepSiglas', ''))[:50] if pd.notna(row.get('DepSiglas')) else '',
                    'tipo_tramite': tipo_tramite,
                    'tiene_costo': tiene_costo,
                    'costo_promedio': costo_promedio,
                    'descripcion_costo': str(row.get('MontoMetodo', ''))[:500] if pd.notna(row.get('MontoMetodo')) else '',
                    'tiempo_promedio_resolucion': plazo_maximo[:100],
                    'vigencia': vigencia[:100],
                    'num_requisitos': num_requisitos,
                    'requisitos_texto': requisitos_texto[:2000],
                    'es_en_linea': str(row.get('ExisteWebTramite', '')).upper() == 'VERDADERO',
                    'url_tramite': url_tramite[:500],
                    'es_presencial': str(row.get('CanalesAtencion', '')).upper() == 'PRESENCIAL',
                    'porcentaje_digital': porcentaje_digital,
                    'frecuencia_anual': frecuencia_anual,
                    'resoluciones_favorables': int(row['TraResolucionesFavorables']) if pd.notna(row.get('TraResolucionesFavorables')) else 0,
                    'resoluciones_negativas': int(row['TraResolucionesNegativas']) if pd.notna(row.get('TraResolucionesNegativas')) else 0,
                    'activo': True,
                }
            )
            
            contador += 1
            estado = "🆕 NUEVO" if created else "🔄 ACTUALIZADO"
            print(f"{estado} [{contador}] {tramite.homoclave}")
            
        except Exception as e:
            error_msg = f"❌ Error fila {index + 1}: {str(e)[:100]}"
            print(error_msg)
            errores.append(error_msg)
    
    print("\n" + "="*60)
    print("📊 RESUMEN")
    print("="*60)
    print(f"✅ Procesados: {contador}")
    print(f"❌ Errores: {len(errores)}")
    
    return contador

def main():
    print("="*60)
    print("🚀 IMPORTACIÓN DE TRÁMITES")
    print("="*60)
    
    # Ruta del archivo
    ruta = r"C:\Users\DDEM03\Downloads\16165.xlsx"
    
    resultado = importar_tramites_excel(ruta)
    
    if resultado > 0:
        print(f"\n🎉 ¡{resultado} trámites importados!")
    else:
        print("\n⚠️ No se importaron trámites")
    
    print(f"\n📊 Total en sistema: {Tramite.objects.count()}")

if __name__ == "__main__":
    main()