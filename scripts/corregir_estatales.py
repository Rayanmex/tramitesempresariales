#!/usr/bin/env python
import os
import sys

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ventanilla_digital.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import django
django.setup()

from apps.tramites.models import Tramite
from django.db.models import Count

print("="*70)
print("🔧 CORRIGIENDO ÚLTIMOS 5 TRÁMITES CON 'No especificada'")
print("="*70)

# ============================================================
# CORRECCIONES PARA LOS ÚLTIMOS 5 TRÁMITES
# ============================================================

correcciones_ultimos = {
    'TMP-0250': {
        'dependencia': 'Instituto Mexicano del Seguro Social (IMSS)',
        'siglas_dependencia': 'IMSS',
        'nivel_gobierno': 'federal',
        'entidad': '',
        'municipio': '',
    },
    'TMP-0251': {
        'dependencia': 'Instituto Mexicano del Seguro Social (IMSS)',
        'siglas_dependencia': 'IMSS',
        'nivel_gobierno': 'federal',
        'entidad': '',
        'municipio': '',
    },
    'TMP-0252': {
        'dependencia': 'Instituto Mexicano del Seguro Social (IMSS)',
        'siglas_dependencia': 'IMSS',
        'nivel_gobierno': 'federal',
        'entidad': '',
        'municipio': '',
    },
    'TMP-0253': {
        'dependencia': 'Instituto del Fondo Nacional de la Vivienda para los Trabajadores (INFONAVIT)',
        'siglas_dependencia': 'INFONAVIT',
        'nivel_gobierno': 'federal',
        'entidad': '',
        'municipio': '',
    },
    'TMP-0254': {
        'dependencia': 'Instituto del Fondo Nacional de la Vivienda para los Trabajadores (INFONAVIT)',
        'siglas_dependencia': 'INFONAVIT',
        'nivel_gobierno': 'federal',
        'entidad': '',
        'municipio': '',
    },
}

# ============================================================
# PROCESAR CORRECCIONES
# ============================================================

actualizados = 0
no_encontrados = []

for homoclave, datos in correcciones_ultimos.items():
    try:
        tramite = Tramite.objects.get(homoclave=homoclave)
        
        # Actualizar campos
        cambios = False
        for campo, valor in datos.items():
            if valor is not None and getattr(tramite, campo) != valor:
                setattr(tramite, campo, valor)
                cambios = True
        
        if cambios:
            tramite.save()
            actualizados += 1
            print(f"✅ ACTUALIZADO: {homoclave} - {tramite.nombre[:40]}")
            print(f"   → Nivel: {tramite.nivel_gobierno} | Dependencia: {tramite.dependencia}")
        else:
            print(f"⏭️ SIN CAMBIOS: {homoclave}")
            
    except Tramite.DoesNotExist:
        no_encontrados.append(homoclave)
        print(f"⚠️ NO ENCONTRADO: {homoclave}")

# ============================================================
# VERIFICAR SI QUEDAN TRÁMITES CON 'No especificada'
# ============================================================

print("\n" + "="*70)
print("🔍 VERIFICANDO TRÁMITES CON 'No especificada'")
print("="*70)

no_especificados = Tramite.objects.filter(dependencia='No especificada')
print(f"📋 {no_especificados.count()} trámites con dependencia 'No especificada'")

if no_especificados.count() > 0:
    print("\n⚠️ TRÁMITES QUE AÚN TIENEN 'No especificada':")
    for t in no_especificados:
        print(f"  - {t.homoclave}: {t.nombre[:50]} | {t.nivel_gobierno}")

# ============================================================
# VERIFICAR TRÁMITES FEDERALES POR DEPENDENCIA
# ============================================================

print("\n" + "="*70)
print("📊 TRÁMITES FEDERALES POR DEPENDENCIA")
print("="*70)

from django.db.models import Count

federales = Tramite.objects.filter(nivel_gobierno='federal').values('dependencia').annotate(
    total=Count('id')
).order_by('-total')

for d in federales:
    nombre = d['dependencia'] if d['dependencia'] else '⚠️ No especificada'
    print(f"  - {nombre[:50]}: {d['total']}")

# ============================================================
# ESTADÍSTICAS FINALES
# ============================================================

print("\n" + "="*70)
print("📊 ESTADÍSTICAS FINALES")
print("="*70)

print(f"✅ Trámites actualizados: {actualizados}")

# Estadísticas por nivel
print("\n📊 TRÁMITES POR NIVEL DE GOBIERNO:")
niveles = Tramite.objects.values('nivel_gobierno').annotate(total=Count('id'))
for n in niveles:
    nombre = {
        'federal': '🇲🇽 Federal',
        'estatal': '🏛️ Estatal',
        'municipal': '🏙️ Municipal'
    }.get(n['nivel_gobierno'], n['nivel_gobierno'])
    print(f"  - {nombre}: {n['total']}")

print(f"\n🎉 Total trámites en el sistema: {Tramite.objects.count()}")
print("="*70)