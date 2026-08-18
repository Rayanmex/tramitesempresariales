# apps/tramites/management/commands/asignar_pasos.py
from django.core.management.base import BaseCommand
from apps.tramites.models import Tramite

class Command(BaseCommand):
    help = 'Asignar pasos sugeridos a los trámites'

    def handle(self, *args, **kwargs):
        # Paso 1: Constitución
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='Acta Constitutiva') |
            Q(nombre__icontains='Registro Público de Comercio')
        )
        for t in tramites:
            t.paso_sugerido = 1
            t.grupo_tramite = 'constitucion'
            t.save()
            self.stdout.write(f"✅ {t.nombre} -> Paso 1")

        # Paso 2: Fiscal
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='e.firma') |
            Q(nombre__icontains='RFC') |
            Q(nombre__icontains='RESICO')
        )
        for t in tramites:
            t.paso_sugerido = 2
            t.grupo_tramite = 'fiscal'
            t.save()
            self.stdout.write(f"✅ {t.nombre} -> Paso 2")

        # Paso 3: Estatal
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='Padrón de Contribuyentes Estatales') |
            Q(nombre__icontains='Certificado de Libertad de Gravamen')
        )
        for t in tramites:
            t.paso_sugerido = 3
            t.grupo_tramite = 'fiscal'
            t.save()
            self.stdout.write(f"✅ {t.nombre} -> Paso 3")

        # Paso 4: Municipal (uso de suelo, alineamiento)
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='Factibilidad de Uso de Suelo') |
            Q(nombre__icontains='Alineamiento')
        )
        for t in tramites:
            t.paso_sugerido = 4
            t.grupo_tramite = 'municipal'
            t.save()
            self.stdout.write(f"✅ {t.nombre} -> Paso 4")

        # Paso 5: Municipal (ambiental, protección civil)
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='No Alteración al Medio Ambiente') |
            Q(nombre__icontains='Protección Civil') |
            Q(nombre__icontains='Medidas de Seguridad')
        )
        for t in tramites:
            t.paso_sugerido = 5
            t.grupo_tramite = 'municipal'
            t.save()
            self.stdout.write(f"✅ {t.nombre} -> Paso 5")

        # Paso 6: Licencia de Funcionamiento
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='Licencia de Funcionamiento')
        )
        for t in tramites:
            t.paso_sugerido = 6
            t.grupo_tramite = 'municipal'
            t.save()
            self.stdout.write(f"✅ {t.nombre} -> Paso 6")

        # Paso 7: Laboral (IMSS)
        tramites = Tramite.objects.filter(
            Q(nombre__icontains='IMSS') |
            Q(nombre__icontains='INFONAVIT')
        )
        for t in tramites:
            t.paso_sugerido = 7
            t.grupo_tramite = 'laboral'
            t.save()
            self.stdout.write(f"✅ {t.nombre} -> Paso 7")

        self.stdout.write(self.style.SUCCESS('✅ Pasos asignados correctamente'))