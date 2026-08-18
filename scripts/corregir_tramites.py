#!/usr/bin/env python
import os
import sys
import pandas as pd
import re
from datetime import datetime

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ventanilla_digital.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import django
django.setup()

from apps.tramites.models import Tramite
from django.db.models import Count

print("="*70)
print("🔧 CORRIGIENDO TRÁMITES MUNICIPALES (MUNICIPIO Y DEPENDENCIA)")
print("="*70)

# ============================================================
# LEER EL EXCEL
# ============================================================

ruta = r"C:\Users\DDEM03\Downloads\matriz.xlsx"

if not os.path.exists(ruta):
    print(f"❌ Archivo no encontrado: {ruta}")
    sys.exit(1)

try:
    df = pd.read_excel(ruta, sheet_name='DATA')
    print(f"📊 {len(df)} registros encontrados en hoja 'DATA'")
except Exception as e:
    print(f"❌ Error al leer: {e}")
    sys.exit(1)

# ============================================================
# FUNCIONES DE EXTRACCIÓN
# ============================================================

def limpiar(texto):
    if pd.isna(texto) or texto == 'nan' or texto is None:
        return ''
    return str(texto).strip()

def extraer_municipio(texto):
    """Extrae el nombre del municipio del texto"""
    if not texto:
        return ''
    texto = str(texto).upper()
    
    municipios = ['BALANCÁN', 'CENTRO', 'CÁRDENAS', 'COMALCALCO', 'PARAÍSO', 
                  'NACAJUCA', 'CUNDUACÁN', 'MACUSPANA', 'HUIMANGUILLO', 
                  'JALPA DE MÉNDEZ', 'TEAPA', 'CENTLA', 'JONUTA', 
                  'EMILIANO ZAPATA', 'TACOTALPA', 'JALAPA', 'TENOSIQUE']
    
    for m in municipios:
        if m in texto:
            return m.title()
    return ''

def extraer_dependencia(row):
    """Extrae la dependencia de la fila del Excel"""
    # Primero intentar ENTIDAD/DEPENDENCIA
    dependencia = limpiar(row.get('ENTIDAD/DEPENDENCIA', ''))
    if dependencia:
        # Limpiar el texto - eliminar "Dependencia:" y "Unidad administrativa:"
        dependencia = re.sub(r'Dependencia:\s*', '', dependencia, flags=re.IGNORECASE)
        dependencia = re.sub(r'Unidad administrativa:.*$', '', dependencia, flags=re.IGNORECASE)
        dependencia = dependencia.strip()
        # Si tiene guiones o saltos de línea, tomar solo la primera parte
        dependencia = dependencia.split('\n')[0].strip()
        dependencia = dependencia.split('-')[0].strip()
        if dependencia:
            return dependencia
    
    # Si no, intentar UNIDAD ADMINISTRATIVA
    unidad = limpiar(row.get('UNIDAD ADMINISTRATIVA', ''))
    if unidad:
        unidad = re.sub(r'Dependencia:\s*', '', unidad, flags=re.IGNORECASE)
        unidad = unidad.split('\n')[0].strip()
        if unidad and len(unidad) > 3:
            return unidad
    
    return 'No especificada'

def extraer_unidad_administrativa(row):
    """Extrae la unidad administrativa de la fila del Excel"""
    unidad = limpiar(row.get('UNIDAD ADMINISTRATIVA', ''))
    if unidad:
        unidad = re.sub(r'Unidad administrativa:\s*', '', unidad, flags=re.IGNORECASE)
        unidad = unidad.split('\n')[0].strip()
        if unidad and len(unidad) > 3:
            return unidad
    return ''

# ============================================================
# PROCESAR TRÁMITES MUNICIPALES
# ============================================================

actualizados = 0
no_encontrados = []
errores = []

# Obtener todos los trámites municipales
municipales = Tramite.objects.filter(nivel_gobierno='municipal')
print(f"📋 {municipales.count()} trámites municipales encontrados")

# Crear un diccionario de trámites del Excel por homoclave
excel_tramites = {}
for i, row in df.iterrows():
    homoclave = limpiar(row.get('HOMOCLAVE', ''))
    if homoclave:
        excel_tramites[homoclave] = row

print(f"📋 {len(excel_tramites)} trámites en el Excel")

for tramite in municipales:
    try:
        homoclave = tramite.homoclave
        
        # Buscar en el Excel
        if homoclave in excel_tramites:
            row = excel_tramites[homoclave]
            
            # Extraer datos
            dependencia = extraer_dependencia(row)
            unidad = extraer_unidad_administrativa(row)
            
            # Extraer municipio
            municipio = ''
            # Primero de la dependencia
            if dependencia and dependencia != 'No especificada':
                municipio = extraer_municipio(dependencia)
            # Si no, de ENTIDAD/DEPENDENCIA original
            if not municipio:
                entidad_text = limpiar(row.get('ENTIDAD/DEPENDENCIA', ''))
                municipio = extraer_municipio(entidad_text)
            # Si no, de NOMBRE DEL TRÁMITE
            if not municipio:
                nombre_text = limpiar(row.get('NOMBRE DEL TRÁMITE', ''))
                municipio = extraer_municipio(nombre_text)
            
            # Si el trámite es municipal y no tiene municipio, pero tiene dependencia, intentar inferir
            if not municipio and dependencia and dependencia != 'No especificada':
                # Intentar extraer de la dependencia con búsqueda más flexible
                for m in ['BALANCÁN', 'CENTRO', 'CÁRDENAS', 'COMALCALCO', 'PARAÍSO']:
                    if m in dependencia.upper():
                        municipio = m.title()
                        break
            
            # Actualizar solo si hay cambios
            cambios = False
            if dependencia and dependencia != tramite.dependencia:
                tramite.dependencia = dependencia
                cambios = True
            if unidad and unidad != tramite.unidad_administrativa:
                tramite.unidad_administrativa = unidad
                cambios = True
            if municipio and municipio != tramite.municipio:
                tramite.municipio = municipio
                cambios = True
                # También actualizar entidad
                tramite.entidad = 'Tabasco'
            
            if cambios:
                tramite.save()
                actualizados += 1
                print(f"✅ {homoclave}: {tramite.nombre[:35]}")
                print(f"   → Dependencia: {tramite.dependencia} | Municipio: {tramite.municipio}")
            else:
                print(f"⏭️ {homoclave}: Sin cambios necesarios")
                
        else:
            no_encontrados.append(homoclave)
            print(f"⚠️ {homoclave}: No encontrado en Excel")
            
    except Exception as e:
        errores.append(f"{homoclave}: {str(e)}")
        print(f"❌ Error en {homoclave}: {str(e)}")

# ============================================================
# PROCESAR TRÁMITES CON "No especificada" QUE NO SON MUNICIPALES
# ============================================================

print("\n" + "="*70)
print("🔍 VERIFICANDO TRÁMITES CON 'No especificada'")
print("="*70)

no_especificados = Tramite.objects.filter(dependencia='No especificada')
print(f"📋 {no_especificados.count()} trámites con dependencia 'No especificada'")

for tramite in no_especificados[:10]:
    print(f"  - {tramite.homoclave}: {tramite.nombre[:40]} | {tramite.nivel_gobierno}")

# ============================================================
# CORREGIR TRÁMITES ESPECÍFICOS QUE QUEDARON MAL
# ============================================================

print("\n" + "="*70)
print("🔧 CORRIGIENDO TRÁMITES ESPECÍFICOS")
print("="*70)

correcciones_especificas = {
    # Trámites de Balancán
    'DF-2022-8541-001-A': {'dependencia': 'Dirección de Finanzas', 'municipio': 'Balancán'},
    'DTM-2022-8547-006-A': {'dependencia': 'Dirección de Tránsito Municipal', 'municipio': 'Balancán'},
    'DTM-2022-8547-008-A': {'dependencia': 'Dirección de Tránsito Municipal', 'municipio': 'Balancán'},
    'DPA-2022-8550-003-A T': {'dependencia': 'Dirección de Protección Ambiental y Desarrollo Sustentable', 'municipio': 'Balancán'},
    'SA-2022-8540-005-A': {'dependencia': 'Secretaría del Ayuntamiento', 'municipio': 'Balancán'},
    'SA-2022-8540-006-A': {'dependencia': 'Secretaría del Ayuntamiento', 'municipio': 'Balancán'},
    'SA-2022-8540-007-A': {'dependencia': 'Secretaría del Ayuntamiento', 'municipio': 'Balancán'},
    'SA-2022-8540-008-A': {'dependencia': 'Secretaría del Ayuntamiento', 'municipio': 'Balancán'},
    'SA-2022-8540-009-A': {'dependencia': 'Secretaría del Ayuntamiento', 'municipio': 'Balancán'},
    'SA-2022-8540-010-A': {'dependencia': 'Secretaría del Ayuntamiento', 'municipio': 'Balancán'},
    'DF-2022-8541-002-A': {'dependencia': 'Dirección de Finanzas', 'municipio': 'Balancán'},
    
    # Trámites de Cárdenas
    'DOOTSM-2023-7877-002-A': {'dependencia': 'Dirección de Obras, Ordenamiento Territorial y Servicios Municipales', 'municipio': 'Cárdenas'},
    'DDM-2023-10404-005-A': {'dependencia': 'Dirección de Desarrollo Municipal', 'municipio': 'Cárdenas'},
    'DDM-2023-10404-006-A': {'dependencia': 'Dirección de Desarrollo Municipal', 'municipio': 'Cárdenas'},
    'SCM-2023-7886-005-A': {'dependencia': 'Subdirección de Catastro Municipal', 'municipio': 'Cárdenas'},
    'SCM-2023-7886-001-A': {'dependencia': 'Subdirección de Catastro Municipal', 'municipio': 'Cárdenas'},
    'DFM-2022-7885-001-A': {'dependencia': 'Dirección de Finanzas Municipal', 'municipio': 'Cárdenas'},
    'SA-2022-7888-005-A': {'dependencia': 'Secretaría del Ayuntamiento', 'municipio': 'Cárdenas'},
    'SA-2023-7888-003-A': {'dependencia': 'Secretaría del Ayuntamiento', 'municipio': 'Cárdenas'},
    'DOOTSM-2023-7877-003-A': {'dependencia': 'Dirección de Obras, Ordenamiento Territorial y Servicios Municipales', 'municipio': 'Cárdenas'},
    'DDM-2023-10404-012-A': {'dependencia': 'Dirección de Desarrollo Municipal', 'municipio': 'Cárdenas'},
    'DDM-2023-10404-013-A': {'dependencia': 'Dirección de Desarrollo Municipal', 'municipio': 'Cárdenas'},
    'DOOTSM-2023-7877-006-A': {'dependencia': 'Dirección de Obras, Ordenamiento Territorial y Servicios Municipales', 'municipio': 'Cárdenas'},
    'DOOTSM-2023-7877-009-A': {'dependencia': 'Dirección de Obras, Ordenamiento Territorial y Servicios Municipales', 'municipio': 'Cárdenas'},
    'DOOTSM-2023-7877-005-A': {'dependencia': 'Dirección de Obras, Ordenamiento Territorial y Servicios Municipales', 'municipio': 'Cárdenas'},
    'DOOTSM-2023-7877-008-A': {'dependencia': 'Dirección de Obras, Ordenamiento Territorial y Servicios Municipales', 'municipio': 'Cárdenas'},
    'DOOTSM-2025-7877-002-A': {'dependencia': 'Dirección de Obras, Ordenamiento Territorial y Servicios Municipales', 'municipio': 'Cárdenas'},
    'DOOTSM-2023-7877-010-A': {'dependencia': 'Dirección de Obras, Ordenamiento Territorial y Servicios Municipales', 'municipio': 'Cárdenas'},
    'DDM-2023-10404-002-A': {'dependencia': 'Dirección de Desarrollo Municipal', 'municipio': 'Cárdenas'},
    'DDM-2023-10404-003-A': {'dependencia': 'Dirección de Desarrollo Municipal', 'municipio': 'Cárdenas'},
    'DDM-2023-10404-001-A': {'dependencia': 'Dirección de Desarrollo Municipal', 'municipio': 'Cárdenas'},
    'DDM-2023-10404-014-A': {'dependencia': 'Dirección de Desarrollo Municipal', 'municipio': 'Cárdenas'},
    'DOOTSM-2023-7877-011-A': {'dependencia': 'Dirección de Obras, Ordenamiento Territorial y Servicios Municipales', 'municipio': 'Cárdenas'},
    'DDM-2023-10404-009-A': {'dependencia': 'Dirección de Desarrollo Municipal', 'municipio': 'Cárdenas'},
    'DDM-2023-10404-010-A': {'dependencia': 'Dirección de Desarrollo Municipal', 'municipio': 'Cárdenas'},
    'DFM-2022-7885-003-A': {'dependencia': 'Dirección de Finanzas Municipal', 'municipio': 'Cárdenas'},
    'SCM-2023-7886-003-A': {'dependencia': 'Subdirección de Catastro Municipal', 'municipio': 'Cárdenas'},
    'SCM-2023-7886-002-A T': {'dependencia': 'Subdirección de Catastro Municipal', 'municipio': 'Cárdenas'},
    'CM-2022-7943-001-C': {'dependencia': 'Contraloría Municipal', 'municipio': 'Cárdenas'},
    'CM-2022-7943-001-D': {'dependencia': 'Contraloría Municipal', 'municipio': 'Cárdenas'},
    'DDM-2023-10404-007-A': {'dependencia': 'Dirección de Desarrollo Municipal', 'municipio': 'Cárdenas'},
    'DDM-2023-10404-008-A': {'dependencia': 'Dirección de Desarrollo Municipal', 'municipio': 'Cárdenas'},
    'DDM-2023-10404-004-A': {'dependencia': 'Dirección de Desarrollo Municipal', 'municipio': 'Cárdenas'},
    'DOOTSM-2023-7877-014-A': {'dependencia': 'Dirección de Obras, Ordenamiento Territorial y Servicios Municipales', 'municipio': 'Cárdenas'},
    'DDM-2023-10404-011-A': {'dependencia': 'Dirección de Desarrollo Municipal', 'municipio': 'Cárdenas'},
    'DOOTSM-2023-7877-015-A': {'dependencia': 'Dirección de Obras, Ordenamiento Territorial y Servicios Municipales', 'municipio': 'Cárdenas'},
    'DOOTSM-2023-7877-007-A': {'dependencia': 'Dirección de Obras, Ordenamiento Territorial y Servicios Municipales', 'municipio': 'Cárdenas'},
    'CM-2022-7858-002-A': {'dependencia': 'Contraloría Municipal', 'municipio': 'Cárdenas'},
    'CM-2022-7943-001-H': {'dependencia': 'Contraloría Municipal', 'municipio': 'Cárdenas'},
    'CMPC-2022-7881-001-A': {'dependencia': 'Coordinación Municipal de Protección Civil', 'municipio': 'Cárdenas'},
    
    # Trámites de Centro
    'SAS-2022-7799-009-A': {'dependencia': 'Sistema de Agua y Saneamiento', 'municipio': 'Centro'},
    'SAS-2022-7799-007-A': {'dependencia': 'Sistema de Agua y Saneamiento', 'municipio': 'Centro'},
    'SAS-2024-7799-002-A': {'dependencia': 'Sistema de Agua y Saneamiento', 'municipio': 'Centro'},
    'SAS-2022-7799-006-A': {'dependencia': 'Sistema de Agua y Saneamiento', 'municipio': 'Centro'},
    'SAS-2023-7799-003-A': {'dependencia': 'Sistema de Agua y Saneamiento', 'municipio': 'Centro'},
    
    # Trámites de Comalcalco
    'SA-2024-10976-006-A': {'dependencia': 'Secretaría del Ayuntamiento', 'municipio': 'Comalcalco'},
    
    # Trámites de Jalpa de Méndez
    'JM-DOTVUO-2024-8650-002-A': {'dependencia': 'Dirección de Obras Públicas, Ordenamiento Territorial y Servicios Municipales', 'municipio': 'Jalpa de Méndez'},
    'JM-DOTVUO-2024-8650-007-A': {'dependencia': 'Dirección de Obras Públicas, Ordenamiento Territorial y Servicios Municipales', 'municipio': 'Jalpa de Méndez'},
    'DDM-2024-8655-001-A': {'dependencia': 'Dirección de Desarrollo Municipal', 'municipio': 'Jalpa de Méndez'},
    
    # Trámites de Paraíso
    'SA-2025-7857-003-A': {'dependencia': 'Secretaría del Ayuntamiento', 'municipio': 'Paraíso'},
}

corregidos_especificos = 0
for homoclave, datos in correcciones_especificas.items():
    try:
        tramite = Tramite.objects.get(homoclave=homoclave)
        cambios = False
        
        if datos.get('dependencia') and datos['dependencia'] != tramite.dependencia:
            tramite.dependencia = datos['dependencia']
            cambios = True
        if datos.get('municipio') and datos['municipio'] != tramite.municipio:
            tramite.municipio = datos['municipio']
            tramite.entidad = 'Tabasco'
            cambios = True
            
        if cambios:
            tramite.save()
            corregidos_especificos += 1
            print(f"✅ {homoclave}: {tramite.nombre[:35]}")
            print(f"   → Dependencia: {tramite.dependencia} | Municipio: {tramite.municipio}")
    except Tramite.DoesNotExist:
        print(f"⚠️ {homoclave}: No encontrado")

# ============================================================
# ESTADÍSTICAS FINALES
# ============================================================

print("\n" + "="*70)
print("📊 ESTADÍSTICAS FINALES")
print("="*70)

print(f"✅ Trámites actualizados desde Excel: {actualizados}")
print(f"✅ Trámites corregidos específicamente: {corregidos_especificos}")
print(f"⚠️ No encontrados en Excel: {len(no_encontrados)}")

if no_encontrados:
    print("\n📋 TRÁMITES NO ENCONTRADOS EN EXCEL:")
    for h in no_encontrados[:10]:
        print(f"  - {h}")

niveles = Tramite.objects.values('nivel_gobierno').annotate(total=Count('id'))
print("\n📊 TRÁMITES POR NIVEL DE GOBIERNO:")
for n in niveles:
    nombre = {
        'federal': '🇲🇽 Federal',
        'estatal': '🏛️ Estatal',
        'municipal': '🏙️ Municipal'
    }.get(n['nivel_gobierno'], n['nivel_gobierno'])
    print(f"  - {nombre}: {n['total']}")

print("\n📊 TRÁMITES MUNICIPALES POR MUNICIPIO:")
municipales = Tramite.objects.filter(nivel_gobierno='municipal').values('municipio').annotate(
    total=Count('id')
).order_by('-total')
for m in municipales:
    nombre = m['municipio'] if m['municipio'] else '⚠️ Sin municipio'
    print(f"  - {nombre}: {m['total']}")

print("\n📊 TRÁMITES CON DEPENDENCIA 'No especificada':")
no_especificados = Tramite.objects.filter(dependencia='No especificada')
print(f"  - Total: {no_especificados.count()}")

if no_especificados.count() > 0:
    print("\n  ⚠️ TRÁMITES QUE AÚN TIENEN 'No especificada':")
    for t in no_especificados[:10]:
        print(f"    - {t.homoclave}: {t.nombre[:40]} | {t.nivel_gobierno}")

print(f"\n🎉 Total trámites en el sistema: {Tramite.objects.count()}")
print("="*70)