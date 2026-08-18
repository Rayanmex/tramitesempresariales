# importar.py
import os
import django
import pandas as pd
from datetime import datetime

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'apps.core.settings.base')
django.setup()

from apps.tramites.models import Tramite

def importar_tramites_sistema(archivo_excel):
    """Importa trámites al sistema con asignación inteligente"""
    
    print(f"📂 Leyendo archivo: {archivo_excel}")
    
    # Verificar si el archivo existe
    if not os.path.exists(archivo_excel):
        print(f"❌ ERROR: No se encuentra el archivo {archivo_excel}")
        return 0
    
    df = pd.read_excel(archivo_excel)
    print(f"📊 Archivo cargado: {len(df)} registros encontrados")
    print("="*60)
    
    contador = 0
    errores = []
    
    for index, row in df.iterrows():
        try:
            # Mapeo de tipo de trámite
            tipo_map = {
                'Constancia': 'constitucion',
                'Inscripción': 'operacion',
                'Convenio': 'operacion',
                'Certificación': 'operacion',
                'Permiso': 'operacion',
                'Licencia': 'operacion',
                'Asesoría': 'operacion',
                'Otro': 'otros',
            }
            
            tipo_tramite_valor = row.get('TipoTramite', '')
            if pd.isna(tipo_tramite_valor):
                tipo_tramite_valor = ''
            tipo_tramite = tipo_map.get(str(tipo_tramite_valor), 'otros')
            
            # Determinar nivel de gobierno
            dep_nombre = str(row.get('DepNombre', ''))
            municipio_valor = row.get('Municipio', '')
            
            if 'Federal' in dep_nombre:
                nivel_gobierno = 'federal'
            elif 'Municipal' in dep_nombre or (pd.notna(municipio_valor) and municipio_valor != 'No aplica'):
                nivel_gobierno = 'municipal'
            else:
                nivel_gobierno = 'estatal'
            
            # Procesar costo
            tiene_costo = str(row.get('TraCosto', '')).upper() == 'VERDADERO'
            
            costo_promedio = None
            if pd.notna(row.get('Monto')):
                try:
                    costo_promedio = float(row['Monto'])
                except:
                    costo_promedio = None
            
            # Procesar número de requisitos
            num_requisitos = 0
            if pd.notna(row.get('NumRequisitos')):
                try:
                    num_requisitos = int(row['NumRequisitos'])
                except:
                    num_requisitos = 0
            
            # Procesar porcentaje digital
            porcentaje_digital = 0
            if str(row.get('CompletamenteLinea', '')).upper() == 'VERDADERO':
                porcentaje_digital = 100
            elif str(row.get('ExisteWebTramite', '')).upper() == 'VERDADERO':
                porcentaje_digital = 50
            
            # Crear o actualizar trámite
            homoclave = row.get('TraHomoclave', f'TEMP-{index}')
            if pd.isna(homoclave):
                homoclave = f'TEMP-{index}'
            
            tramite, created = Tramite.objects.update_or_create(
                homoclave=homoclave,
                defaults={
                    'nombre': str(row.get('TraNombre', 'Sin nombre'))[:500],
                    'descripcion': str(row.get('TraDescripcionCiudadana', ''))[:1000],
                    'descripcion_ciudadana': str(row.get('TraDescripcionCiudadana', ''))[:1000],
                    'nivel_gobierno': nivel_gobierno,
                    'entidad': str(row.get('Entidad', 'Tabasco'))[:100],
                    'municipio': str(row.get('Municipio', ''))[:100] if pd.notna(row.get('Municipio')) and row.get('Municipio') != 'No aplica' else '',
                    'dependencia': str(row.get('DepNombre', ''))[:300],
                    'unidad_administrativa': str(row.get('UniNombre', ''))[:300] if pd.notna(row.get('UniNombre')) else '',
                    'siglas_dependencia': str(row.get('DepSiglas', ''))[:50] if pd.notna(row.get('DepSiglas')) else '',
                    'tipo_tramite': tipo_tramite,
                    'tiene_costo': tiene_costo,
                    'costo_promedio': costo_promedio,
                    'descripcion_costo': str(row.get('MontoMetodo', ''))[:500] if pd.notna(row.get('MontoMetodo')) else '',
                    'tiempo_promedio_resolucion': str(row.get('PlazoMaximo', ''))[:100] if pd.notna(row.get('PlazoMaximo')) else '',
                    'vigencia': str(row.get('Vigencia', 'Indefinido'))[:100] if pd.notna(row.get('Vigencia')) else 'Indefinido',
                    'num_requisitos': num_requisitos,
                    'requisitos_texto': str(row.get('ListRequisitos', ''))[:2000] if pd.notna(row.get('ListRequisitos')) else '',
                    'es_en_linea': str(row.get('ExisteWebTramite', '')).upper() == 'VERDADERO',
                    'url_tramite': str(row.get('CnUrl', ''))[:500] if pd.notna(row.get('CnUrl')) else '',
                    'es_presencial': str(row.get('CanalesAtencion', '')).upper() == 'PRESENCIAL',
                    'lugar_atencion': '',
                    'porcentaje_digital': porcentaje_digital,
                    'frecuencia_anual': int(row['FrecAnual']) if pd.notna(row.get('FrecAnual')) else None,
                    'activo': True,
                }
            )
            
            contador += 1
            estado = "🆕 NUEVO" if created else "🔄 ACTUALIZADO"
            print(f"{estado} [{contador}] {tramite.homoclave} - {tramite.nombre[:60]}")
            
        except Exception as e:
            error_msg = f"❌ Error fila {index + 1}: {str(e)}"
            print(error_msg)
            errores.append(error_msg)
    
    print("\n" + "="*60)
    print("📊 RESUMEN DE IMPORTACIÓN")
    print("="*60)
    print(f"✅ Trámites procesados: {contador}")
    print(f"❌ Errores: {len(errores)}")
    
    if errores:
        print("\n📋 Primeros errores:")
        for error in errores[:5]:
            print(f"  - {error}")
    
    print(f"\n🎉 Importación completada!")
    return contador

if __name__ == "__main__":
    # Ruta completa del archivo Excel
    ruta_excel = r"C:\Users\DDEM03\Downloads\16165.xlsx"
    
    print("="*60)
    print("🚀 INICIANDO IMPORTACIÓN DE TRÁMITES")
    print("="*60)
    
    importar_tramites_sistema(ruta_excel)