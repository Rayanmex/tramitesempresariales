"""
Script para poblar los campos de reglas de los trámites existentes
Ejecutar: python manage.py poblar_reglas_tramites
"""

from django.core.management.base import BaseCommand
from apps.tramites.models import Tramite
import re

class Command(BaseCommand):
    help = 'Pobla los campos de reglas para trámites existentes'

    def handle(self, *args, **options):
        self.stdout.write('🔄 Poblando campos de reglas para trámites...')
        
        # ============================================================
        # MAPEOS POR TIPO DE TRÁMITE
        # ============================================================
        
        # Trámites obligatorios por tipo
        OBLIGATORIOS_POR_TIPO = [
            'constitucion',  # Constitución de empresa
            'fiscal',        # Fiscal y tributario
            'inscripcion',   # Inscripción
        ]
        
        # Trámites que requieren empleados
        REQUIERE_EMPLEADOS = [
            'laboral',       # Laboral
            'social',        # Social
            'seguridad',     # Seguridad
        ]
        
        # Trámites de construcción
        REQUIERE_OBRA_NUEVA = [
            'construccion',  # Construcción y uso de suelo
        ]
        
        # Trámites de venta de alcohol
        REQUIERE_ALCOHOL = [
            'comercio',      # Comercio exterior
            'operacion',     # Operación y funcionamiento
        ]
        
        # Trámites ambientales
        REQUIERE_AMBIENTAL = [
            'ambiental',     # Ambiental
        ]
        
        # Trámites de zona federal
        REQUIERE_ZONA_FEDERAL = [
            'ambiental',     # Ambiental
            'construccion',  # Construcción
        ]
        
        # Trámites que requieren anuncios
        REQUIERE_ANUNCIOS = [
            'comercio',      # Comercio
            'operacion',     # Operación
        ]
        
        # ============================================================
        # MAPEOS POR PALABRAS CLAVE
        # ============================================================
        
        KEYWORDS_AMBIENTALES = [
            'ambiental', 'ecológico', 'ecologico', 'emisiones', 
            'residuos', 'desechos', 'impacto', 'sustancias'
        ]
        
        KEYWORDS_CONSTRUCCION = [
            'construcción', 'construccion', 'obra', 'edificación', 
            'edificacion', 'uso de suelo', 'factibilidad', 'urban'
        ]
        
        KEYWORDS_ALCOHOL = [
            'alcohol', 'bebidas', 'licor', 'alcoholes', 'cerveza', 'vino'
        ]
        
        KEYWORDS_EMPLEADOS = [
            'imss', 'seguro', 'patronal', 'empleados', 'trabajadores',
            'fonacot', 'infonavit'
        ]
        
        KEYWORDS_ANUNCIOS = [
            'anuncios', 'publicidad', 'carteles', 'espectaculares', 'rotulos'
        ]
        
        # ============================================================
        # PESOS POR TIPO DE TRÁMITE
        # ============================================================
        
        PESOS_POR_TIPO = {
            'constitucion': {
                'peso_obligatorio': 100,
                'es_obligatorio_general': True,
            },
            'fiscal': {
                'peso_obligatorio': 100,
                'es_obligatorio_general': True,
            },
            'inscripcion': {
                'peso_obligatorio': 90,
                'es_obligatorio_general': True,
            },
            'laboral': {
                'requiere_empleados': True,
                'peso_empleados': 40,
            },
            'construccion': {
                'requiere_obra_nueva': True,
                'peso_obra_nueva': 35,
            },
            'ambiental': {
                'requiere_impacto_ambiental': True,
                'peso_impacto_ambiental': 45,
                'requiere_zona_federal': True,
                'peso_zona_federal': 35,
                'requiere_residuos': True,
                'peso_residuos': 30,
                'requiere_emisiones': True,
                'peso_emisiones': 35,
            },
            'seguridad': {
                'requiere_proteccion_civil': True,
                'peso_proteccion_civil': 35,
            },
            'comercio': {
                'requiere_anuncios': True,
                'peso_anuncios': 25,
            },
            'operacion': {
                'requiere_anuncios': True,
                'peso_anuncios': 20,
            },
        }
        
        # ============================================================
        # EJECUTAR ACTUALIZACIÓN
        # ============================================================
        
        total_actualizados = 0
        tramites = Tramite.objects.filter(activo=True)
        
        for tramite in tramites:
            actualizado = False
            nombre_lower = tramite.nombre.lower()
            desc_lower = tramite.descripcion_ciudadana.lower()
            
            # 1. Asignar reglas por tipo_tramite
            if tramite.tipo_tramite in PESOS_POR_TIPO:
                reglas = PESOS_POR_TIPO[tramite.tipo_tramite]
                for campo, valor in reglas.items():
                    if hasattr(tramite, campo):
                        setattr(tramite, campo, valor)
                        actualizado = True
            
            # 2. Detectar por palabras clave (adicional)
            
            # Ambiental
            if any(keyword in nombre_lower or keyword in desc_lower for keyword in KEYWORDS_AMBIENTALES):
                if not tramite.requiere_impacto_ambiental:
                    tramite.requiere_impacto_ambiental = True
                    tramite.peso_impacto_ambiental = max(tramite.peso_impacto_ambiental, 40)
                    actualizado = True
                if not tramite.requiere_emisiones:
                    tramite.requiere_emisiones = True
                    tramite.peso_emisiones = max(tramite.peso_emisiones, 30)
                    actualizado = True
                if not tramite.requiere_residuos:
                    tramite.requiere_residuos = True
                    tramite.peso_residuos = max(tramite.peso_residuos, 25)
                    actualizado = True
            
            # Construcción
            if any(keyword in nombre_lower or keyword in desc_lower for keyword in KEYWORDS_CONSTRUCCION):
                if not tramite.requiere_obra_nueva:
                    tramite.requiere_obra_nueva = True
                    tramite.peso_obra_nueva = max(tramite.peso_obra_nueva, 30)
                    actualizado = True
            
            # Alcohol
            if any(keyword in nombre_lower or keyword in desc_lower for keyword in KEYWORDS_ALCOHOL):
                if not tramite.requiere_venta_alcohol:
                    tramite.requiere_venta_alcohol = True
                    tramite.peso_venta_alcohol = max(tramite.peso_venta_alcohol, 35)
                    actualizado = True
            
            # Empleados
            if any(keyword in nombre_lower or keyword in desc_lower for keyword in KEYWORDS_EMPLEADOS):
                if not tramite.requiere_empleados:
                    tramite.requiere_empleados = True
                    tramite.peso_empleados = max(tramite.peso_empleados, 30)
                    actualizado = True
            
            # Anuncios
            if any(keyword in nombre_lower or keyword in desc_lower for keyword in KEYWORDS_ANUNCIOS):
                if not tramite.requiere_anuncios:
                    tramite.requiere_anuncios = True
                    tramite.peso_anuncios = max(tramite.peso_anuncios, 20)
                    actualizado = True
            
            # 3. Asignar sectores y giros comunes
            if not tramite.sectores_aplicables:
                # Asignar sectores basados en tipo_tramite
                if tramite.tipo_tramite in ['comercio', 'operacion']:
                    tramite.sectores_aplicables = ['comercial', 'servicios']
                    actualizado = True
                elif tramite.tipo_tramite in ['construccion']:
                    tramite.sectores_aplicables = ['construccion', 'industrial']
                    actualizado = True
                elif tramite.tipo_tramite in ['ambiental']:
                    tramite.sectores_aplicables = ['industrial', 'energia', 'agropecuario']
                    actualizado = True
                elif tramite.tipo_tramite in ['laboral']:
                    tramite.sectores_aplicables = ['servicios', 'industrial', 'comercial']
                    actualizado = True
                elif tramite.tipo_tramite in ['fiscal', 'constitucion', 'inscripcion']:
                    tramite.sectores_aplicables = ['cualquier']
                    actualizado = True
            
            # 4. Asignar etapa_empresa si no tiene
            if not tramite.etapa_empresa or tramite.etapa_empresa == '':
                if tramite.tipo_tramite in ['constitucion', 'inscripcion']:
                    tramite.etapa_empresa = 'constitucion'
                    actualizado = True
                elif tramite.tipo_tramite in ['fiscal', 'laboral', 'seguridad']:
                    tramite.etapa_empresa = 'operacion'
                    actualizado = True
                elif tramite.tipo_tramite in ['operacion', 'comercio']:
                    tramite.etapa_empresa = 'operacion'
                    actualizado = True
                else:
                    tramite.etapa_empresa = 'cualquier'
                    actualizado = True
            
            if actualizado:
                tramite.save()
                total_actualizados += 1
                self.stdout.write(f'  ✅ Actualizado: {tramite.nombre[:60]}...')
        
        self.stdout.write(self.style.SUCCESS(f'\n✅ {total_actualizados} trámites actualizados correctamente'))
        
        # ============================================================
        # ESTADÍSTICAS FINALES
        # ============================================================
        
        total_tramites = Tramite.objects.filter(activo=True).count()
        self.stdout.write('\n📊 ESTADÍSTICAS FINALES:')
        self.stdout.write(f'  Total trámites activos: {total_tramites}')
        self.stdout.write(f'  Trámites con reglas asignadas: {total_actualizados}')
        
        # Contar por tipo de regla
        self.stdout.write('\n📋 REGLAS ASIGNADAS:')
        self.stdout.write(f'  - Obligatorios generales: {Tramite.objects.filter(es_obligatorio_general=True).count()}')
        self.stdout.write(f'  - Requieren empleados: {Tramite.objects.filter(requiere_empleados=True).count()}')
        self.stdout.write(f'  - Requieren obra nueva: {Tramite.objects.filter(requiere_obra_nueva=True).count()}')
        self.stdout.write(f'  - Requieren venta alcohol: {Tramite.objects.filter(requiere_venta_alcohol=True).count()}')
        self.stdout.write(f'  - Requieren impacto ambiental: {Tramite.objects.filter(requiere_impacto_ambiental=True).count()}')
        self.stdout.write(f'  - Requieren zona federal: {Tramite.objects.filter(requiere_zona_federal=True).count()}')
        self.stdout.write(f'  - Requieren zona arqueológica: {Tramite.objects.filter(requiere_zona_arqueologica=True).count()}')
        self.stdout.write(f'  - Requieren anuncios: {Tramite.objects.filter(requiere_anuncios=True).count()}')
        self.stdout.write(f'  - Requieren protección civil: {Tramite.objects.filter(requiere_proteccion_civil=True).count()}')
        self.stdout.write(f'  - Requieren residuos: {Tramite.objects.filter(requiere_residuos=True).count()}')
        self.stdout.write(f'  - Requieren emisiones: {Tramite.objects.filter(requiere_emisiones=True).count()}')