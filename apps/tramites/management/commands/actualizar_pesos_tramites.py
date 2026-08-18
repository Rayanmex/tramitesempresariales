# apps/tramites/management/commands/actualizar_pesos_tramites.py

from django.core.management.base import BaseCommand
from django.db.models import Q  # ✅ Importar Q
from apps.tramites.models import Tramite

class Command(BaseCommand):
    help = 'Actualiza los pesos de los trámites según su nivel y complejidad'

    def handle(self, *args, **options):
        # ============================================================
        # ACTUALIZAR TRÁMITES MUNICIPALES BÁSICOS
        # ============================================================
        palabras_basicas = [
            'licencia de funcionamiento',
            'permiso de funcionamiento',
            'aviso de funcionamiento',
            'registro municipal',
            'uso de suelo',
            'licencia municipal',
            'apertura de negocio',
        ]
        
        tramites = Tramite.objects.filter(
            nivel_gobierno='municipal',
            activo=True
        )
        
        for t in tramites:
            es_basico = any(palabra in t.nombre.lower() for palabra in palabras_basicas)
            
            if es_basico:
                t.tamano_empresa = 'cualquier'
                t.nivel_complejidad = 'basico'
                t.peso_micro = 90
                t.peso_pequena = 90
                t.peso_mediana = 70
                t.peso_grande = 50
                t.peso_basico = 90
                t.peso_medio = 40
                t.peso_alto = 10
                t.peso_muy_alto = 0
                t.save()
                self.stdout.write(f"✅ Actualizado: {t.nombre} (Básico Municipal)")
        
        # ============================================================
        # ACTUALIZAR TRÁMITES AMBIENTALES
        # ============================================================
        palabras_ambientales = [
            'manifestación de impacto ambiental',
            'estudio de impacto ambiental',
            'residuos peligrosos',
            'emisiones',
            'co2',
            'contaminación',
            'atmósfera',
            'ecológico',
            'manejo de residuos',
            'impacto ambiental',
            'semarnat',
            'profepa',
        ]
        
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='ambiental') |
            Q(nombre__icontains='emisiones') |
            Q(nombre__icontains='residuos') |
            Q(nombre__icontains='impacto') |
            Q(nombre__icontains='ecológico') |
            Q(nivel_gobierno='federal')
        )
        
        for t in tramites:
            es_ambiental = any(palabra in t.nombre.lower() for palabra in palabras_ambientales)
            
            if es_ambiental or 'semarnat' in t.dependencia.lower():
                t.tamano_empresa = 'mediana'
                t.nivel_complejidad = 'alto'
                t.peso_micro = 0
                t.peso_pequena = 10
                t.peso_mediana = 80
                t.peso_grande = 90
                t.peso_basico = 10
                t.peso_medio = 30
                t.peso_alto = 80
                t.peso_muy_alto = 90
                t.save()
                self.stdout.write(f"✅ Actualizado: {t.nombre} (Ambiental)")
        
        # ============================================================
        # ACTUALIZAR TRÁMITES DE PROTECCIÓN CIVIL
        # ============================================================
        palabras_proteccion = [
            'protección civil',
            'bomberos',
            'riesgo',
            'seguridad',
            'siniestro',
            'instituto de protección civil',
        ]
        
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='protección') |
            Q(nombre__icontains='civil') |
            Q(nombre__icontains='bomberos') |
            Q(dependencia__icontains='protección civil')
        )
        
        for t in tramites:
            t.tamano_empresa = 'cualquier'
            t.nivel_complejidad = 'medio'
            t.peso_micro = 70
            t.peso_pequena = 70
            t.peso_mediana = 80
            t.peso_grande = 90
            t.peso_basico = 30
            t.peso_medio = 70
            t.peso_alto = 80
            t.peso_muy_alto = 90
            t.save()
            self.stdout.write(f"✅ Actualizado: {t.nombre} (Protección Civil)")
        
        # ============================================================
        # ACTUALIZAR TRÁMITES DE CONSTRUCCIÓN
        # ============================================================
        palabras_construccion = [
            'licencia de construcción',
            'permiso de construcción',
            'constancia de terminación',
            'obra',
            'edificación',
            'construcción',
        ]
        
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='construcción') |
            Q(nombre__icontains='construccion') |
            Q(nombre__icontains='obra') |
            Q(nombre__icontains='edificación')
        )
        
        for t in tramites:
            t.tamano_empresa = 'cualquier'
            t.nivel_complejidad = 'medio'
            t.peso_micro = 60
            t.peso_pequena = 70
            t.peso_mediana = 80
            t.peso_grande = 90
            t.peso_basico = 20
            t.peso_medio = 70
            t.peso_alto = 80
            t.peso_muy_alto = 80
            t.save()
            self.stdout.write(f"✅ Actualizado: {t.nombre} (Construcción)")
        
        # ============================================================
        # ACTUALIZAR TRÁMITES FISCALES
        # ============================================================
        palabras_fiscales = [
            'rfc',
            'sat',
            'fiscal',
            'contribuyentes',
            'impuestos',
            'hacienda',
            'registro federal',
        ]
        
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='rfc') |
            Q(nombre__icontains='sat') |
            Q(nombre__icontains='fiscal') |
            Q(nombre__icontains='contribuyentes') |
            Q(nombre__icontains='impuestos')
        )
        
        for t in tramites:
            t.tamano_empresa = 'cualquier'
            t.nivel_complejidad = 'basico'
            t.peso_micro = 90
            t.peso_pequena = 90
            t.peso_mediana = 90
            t.peso_grande = 90
            t.peso_basico = 90
            t.peso_medio = 50
            t.peso_alto = 20
            t.peso_muy_alto = 10
            t.save()
            self.stdout.write(f"✅ Actualizado: {t.nombre} (Fiscal)")
        
        # ============================================================
        # ACTUALIZAR TRÁMITES DE BEBIDAS ALCOHÓLICAS
        # ============================================================
        palabras_alcohol = [
            'alcohol',
            'bebidas',
            'alcoholes',
            'licor',
            'cerveza',
            'vino',
        ]
        
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='alcohol') |
            Q(nombre__icontains='bebidas') |
            Q(nombre__icontains='alcoholes')
        )
        
        for t in tramites:
            t.tamano_empresa = 'cualquier'
            t.nivel_complejidad = 'medio'
            t.peso_micro = 70
            t.peso_pequena = 70
            t.peso_mediana = 80
            t.peso_grande = 80
            t.peso_basico = 20
            t.peso_medio = 70
            t.peso_alto = 60
            t.peso_muy_alto = 40
            t.save()
            self.stdout.write(f"✅ Actualizado: {t.nombre} (Bebidas Alcohólicas)")
        
        # ============================================================
        # ACTUALIZAR TRÁMITES DE PERSONAL
        # ============================================================
        palabras_personal = [
            'imss',
            'seguro',
            'patronal',
            'empleados',
            'trabajadores',
            'alta patronal',
            'registro patronal',
            'fonacot',
            'nómina',
        ]
        
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='imss') |
            Q(nombre__icontains='patronal') |
            Q(nombre__icontains='empleados') |
            Q(nombre__icontains='trabajadores') |
            Q(nombre__icontains='fonacot')
        )
        
        for t in tramites:
            t.tamano_empresa = 'cualquier'
            t.nivel_complejidad = 'medio'
            t.peso_micro = 50
            t.peso_pequena = 70
            t.peso_mediana = 80
            t.peso_grande = 90
            t.peso_basico = 30
            t.peso_medio = 70
            t.peso_alto = 70
            t.peso_muy_alto = 60
            t.save()
            self.stdout.write(f"✅ Actualizado: {t.nombre} (Personal)")
        
        # ============================================================
        # ACTUALIZAR TRÁMITES DE INVERSIÓN EXTRANJERA
        # ============================================================
        palabras_inversion = [
            'inversión extranjera',
            'extranjero',
            'migración',
            'visa',
            'residencia',
            'nacionalidad',
            'inmigración',
        ]
        
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='inversión') |
            Q(nombre__icontains='extranjero') |
            Q(nombre__icontains='migración') |
            Q(nombre__icontains='visa') |
            Q(nombre__icontains='residencia')
        )
        
        for t in tramites:
            t.tamano_empresa = 'mediana'
            t.nivel_complejidad = 'alto'
            t.peso_micro = 0
            t.peso_pequena = 20
            t.peso_mediana = 80
            t.peso_grande = 90
            t.peso_basico = 10
            t.peso_medio = 30
            t.peso_alto = 80
            t.peso_muy_alto = 90
            t.save()
            self.stdout.write(f"✅ Actualizado: {t.nombre} (Inversión Extranjera)")
        
        # ============================================================
        # ACTUALIZAR TRÁMITES DE TRÁNSITO Y MOVILIDAD
        # ============================================================
        palabras_transito = [
            'tránsito',
            'vialidad',
            'movilidad',
            'vehículo',
            'automotor',
            'circulación',
        ]
        
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='tránsito') |
            Q(nombre__icontains='tránsito') |
            Q(nombre__icontains='vialidad') |
            Q(nombre__icontains='movilidad') |
            Q(dependencia__icontains='tránsito') |
            Q(dependencia__icontains='movilidad')
        )
        
        for t in tramites:
            t.tamano_empresa = 'cualquier'
            t.nivel_complejidad = 'medio'
            t.peso_micro = 60
            t.peso_pequena = 70
            t.peso_mediana = 80
            t.peso_grande = 90
            t.peso_basico = 20
            t.peso_medio = 70
            t.peso_alto = 80
            t.peso_muy_alto = 70
            t.save()
            self.stdout.write(f"✅ Actualizado: {t.nombre} (Tránsito y Movilidad)")
        
        # ============================================================
        # ACTUALIZAR TRÁMITES DE AGUA Y SANEAMIENTO
        # ============================================================
        palabras_agua = [
            'agua',
            'saneamiento',
            'drenaje',
            'alcantarillado',
            'conagua',
            'hidráulico',
        ]
        
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='agua') |
            Q(nombre__icontains='saneamiento') |
            Q(nombre__icontains='drenaje') |
            Q(nombre__icontains='alcantarillado') |
            Q(dependencia__icontains='agua') |
            Q(dependencia__icontains='saneamiento')
        )
        
        for t in tramites:
            t.tamano_empresa = 'cualquier'
            t.nivel_complejidad = 'medio'
            t.peso_micro = 40
            t.peso_pequena = 60
            t.peso_mediana = 80
            t.peso_grande = 90
            t.peso_basico = 10
            t.peso_medio = 60
            t.peso_alto = 80
            t.peso_muy_alto = 90
            t.save()
            self.stdout.write(f"✅ Actualizado: {t.nombre} (Agua y Saneamiento)")
        
        # ============================================================
        # ACTUALIZAR TRÁMITES DE SALUD
        # ============================================================
        palabras_salud = [
            'salud',
            'sanitario',
            'médico',
            'hospital',
            'clínica',
            'farmacia',
            'alimentos',
            'cofepris',
        ]
        
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='salud') |
            Q(nombre__icontains='sanitario') |
            Q(nombre__icontains='médico') |
            Q(nombre__icontains='alimentos') |
            Q(dependencia__icontains='salud') |
            Q(dependencia__icontains='sanitaria')
        )
        
        for t in tramites:
            t.tamano_empresa = 'cualquier'
            t.nivel_complejidad = 'medio'
            t.peso_micro = 70
            t.peso_pequena = 70
            t.peso_mediana = 80
            t.peso_grande = 90
            t.peso_basico = 20
            t.peso_medio = 70
            t.peso_alto = 80
            t.peso_muy_alto = 90
            t.save()
            self.stdout.write(f"✅ Actualizado: {t.nombre} (Salud)")
        
        # ============================================================
        # ACTUALIZAR TRÁMITES DE EDUCACIÓN
        # ============================================================
        palabras_educacion = [
            'educación',
            'educativo',
            'escolar',
            'escuela',
            'colegio',
            'universidad',
        ]
        
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='educación') |
            Q(nombre__icontains='educativo') |
            Q(nombre__icontains='escolar') |
            Q(dependencia__icontains='educación')
        )
        
        for t in tramites:
            t.tamano_empresa = 'cualquier'
            t.nivel_complejidad = 'medio'
            t.peso_micro = 60
            t.peso_pequena = 70
            t.peso_mediana = 80
            t.peso_grande = 80
            t.peso_basico = 20
            t.peso_medio = 70
            t.peso_alto = 70
            t.peso_muy_alto = 60
            t.save()
            self.stdout.write(f"✅ Actualizado: {t.nombre} (Educación)")
        
        # ============================================================
        # ACTUALIZAR TRÁMITES DE DESARROLLO ECONÓMICO
        # ============================================================
        palabras_economico = [
            'económico',
            'desarrollo',
            'fomento',
            'inversión',
            'comercio',
            'industrial',
        ]
        
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='económico') |
            Q(nombre__icontains='desarrollo') |
            Q(nombre__icontains='fomento') |
            Q(dependencia__icontains='economía') |
            Q(dependencia__icontains='desarrollo económico')
        )
        
        for t in tramites:
            t.tamano_empresa = 'cualquier'
            t.nivel_complejidad = 'medio'
            t.peso_micro = 50
            t.peso_pequena = 60
            t.peso_mediana = 80
            t.peso_grande = 90
            t.peso_basico = 20
            t.peso_medio = 60
            t.peso_alto = 80
            t.peso_muy_alto = 80
            t.save()
            self.stdout.write(f"✅ Actualizado: {t.nombre} (Desarrollo Económico)")
        
        # ============================================================
        # ACTUALIZAR TRÁMITES DE MEDIO AMBIENTE (GENERAL)
        # ============================================================
        palabras_medio_ambiente = [
            'medio ambiente',
            'ecología',
            'biodiversidad',
            'forestal',
            'poda',
            'tala',
        ]
        
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='medio ambiente') |
            Q(nombre__icontains='ecología') |
            Q(nombre__icontains='forestal') |
            Q(nombre__icontains='poda') |
            Q(nombre__icontains='tala') |
            Q(dependencia__icontains='medio ambiente') |
            Q(dependencia__icontains='ecología')
        )
        
        for t in tramites:
            t.tamano_empresa = 'cualquier'
            t.nivel_complejidad = 'medio'
            t.peso_micro = 40
            t.peso_pequena = 60
            t.peso_mediana = 80
            t.peso_grande = 90
            t.peso_basico = 10
            t.peso_medio = 60
            t.peso_alto = 80
            t.peso_muy_alto = 90
            t.save()
            self.stdout.write(f"✅ Actualizado: {t.nombre} (Medio Ambiente)")
        
        # ============================================================
        # FINALIZAR
        # ============================================================
        self.stdout.write(self.style.SUCCESS('🎉 ¡Actualización completada!'))