
"""
Motor SIMPLIFICADO que SOLO asigna trámites OBLIGATORIOS
"""
from django.db.models import Q
from apps.tramites.models import Tramite

class MotorRecomendacionesV2Nuevo:
    
    def __init__(self, formulario):
        self.f = formulario
        
        # Mapear respuestas
        self.tiene_espacio = getattr(self.f, 'tiene_espacio_fisico', 'no') == 'si'
        self.tiene_empleados = getattr(self.f, 'tiene_personal', 'no') == 'si'
        self.num_empleados = getattr(self.f, 'num_empleados', 0) or 0
        self.municipio = self.f.municipio or ''
        self.tipo_operacion = getattr(self.f, 'tipo_operacion', '')
        self.sector = self.f.sector or ''
        self.giro = self.f.giro or ''
        self.genera_residuos = getattr(self.f, 'genera_residuos', 'no') == 'si'
        self.genera_emisiones = getattr(self.f, 'genera_emisiones', 'no') == 'si'
        self.venta_alcohol = getattr(self.f, 'venta_bebidas_alcoholicas', 'no') == 'si'
        self.requiere_anuncios = getattr(self.f, 'requiere_anuncios', 'no') == 'si'
        self.es_obra_nueva = getattr(self.f, 'es_obra_nueva', False)
        self.requiere_construccion = self.es_obra_nueva or getattr(self.f, 'requiere_construccion', 'no') == 'si'
        
        # Tipo de persona
        if self.tipo_operacion == 'empresa':
            self.tipo_persona = 'moral'
        elif self.tipo_operacion == 'persona':
            self.tipo_persona = 'fisica'
        else:
            self.tipo_persona = 'fisica'

    def recomendar(self, limite=50):
        # 1. OBTENER SOLO TRÁMITES OBLIGATORIOS
        tramites = Tramite.objects.filter(
            activo=True,
            es_obligatorio_general=True
        )
        
        # 2. FILTRAR POR TIPO DE PERSONA
        if self.tipo_persona == 'fisica':
            tramites = tramites.filter(
                Q(tipo_persona='ambos') | 
                Q(tipo_persona='fisica') |
                Q(tipo_persona='')
            )
            tramites = tramites.exclude(
                Q(tipo_persona='moral') |
                Q(nombre__icontains='persona moral') |
                Q(homoclave__icontains='MORAL')
            )
        else:
            tramites = tramites.filter(
                Q(tipo_persona='ambos') | 
                Q(tipo_persona='moral') |
                Q(tipo_persona='')
            )
            tramites = tramites.exclude(
                Q(tipo_persona='fisica') |
                Q(nombre__icontains='persona física') |
                Q(homoclave__icontains='FISICA')
            )
        
        # 3. FILTRAR POR MUNICIPIO
        if self.municipio:
            tramites = tramites.filter(
                Q(nivel_gobierno='federal') |
                Q(nivel_gobierno='estatal') |
                Q(nivel_gobierno='municipal', municipio__icontains=self.municipio)
            )
        else:
            tramites = tramites.filter(
                Q(nivel_gobierno='federal') |
                Q(nivel_gobierno='estatal')
            )
        
        # 4. SI NO TIENE ESPACIO, EXCLUIR MUNICIPALES
        if not self.tiene_espacio:
            tramites = tramites.exclude(nivel_gobierno='municipal')
        
        # 5. FILTRO POR EMPLEADOS (CORREGIDO)
        # Si TIENE empleados, NO excluir IMSS/INFONAVIT
        # Si NO tiene empleados, excluir IMSS/INFONAVIT
        if not self.tiene_empleados or self.num_empleados == 0:
            tramites = tramites.exclude(
                Q(nombre__icontains='imss') |
                Q(nombre__icontains='infonavit') |
                Q(nombre__icontains='alta patronal') |
                Q(nombre__icontains='registro patronal')
            )
        # Si tiene empleados, NO excluimos IMSS/INFONAVIT (se mantienen)
        
        # 6. SI NO ES TURISMO, EXCLUIR RNT
        if self.sector != 'turismo':
            tramites = tramites.exclude(
                Q(nombre__icontains='registro nacional de turismo') |
                Q(nombre__icontains='rnt')
            )
        
        # 7. SI NO ES CONSTRUCCIÓN, EXCLUIR CONSTRUCCIÓN
        if self.sector != 'construccion' and not self.requiere_construccion:
            tramites = tramites.exclude(
                Q(nombre__icontains='construcción') |
                Q(nombre__icontains='construccion') |
                Q(nombre__icontains='obra') |
                Q(nombre__icontains='permiso de construcción') |
                Q(nombre__icontains='licencia de construcción')
            )
        
        # 8. SI NO VENDE ALCOHOL, EXCLUIR ALCOHOL
        if not self.venta_alcohol:
            tramites = tramites.exclude(
                Q(nombre__icontains='alcohol') |
                Q(nombre__icontains='bebidas alcohólicas') |
                Q(homoclave__startswith='ALC-')
            )
        
        # 9. SI NO GENERA RESIDUOS/EMISIONES, EXCLUIR AMBIENTALES
        if not self.genera_residuos and not self.genera_emisiones:
            tramites = tramites.exclude(
                Q(nombre__icontains='residuos') |
                Q(nombre__icontains='desechos') |
                Q(nombre__icontains='emisiones') |
                Q(nombre__icontains='atmósfera') |
                Q(nombre__icontains='impacto ambiental')
            )
        
        # 10. SI NO REQUIERE ANUNCIOS, EXCLUIR ANUNCIOS
        if not self.requiere_anuncios:
            tramites = tramites.exclude(
                Q(nombre__icontains='anuncios') |
                Q(nombre__icontains='publicidad') |
                Q(nombre__icontains='rótulos')
            )
        
        # 11. EXCLUIR ASESORÍAS, CONSULTAS, QUEJAS, DENUNCIAS
        tramites = tramites.exclude(
            Q(tipo_tramite='asesoria') |
            Q(tipo_tramite='consulta') |
            Q(tipo_tramite='queja') |
            Q(tipo_tramite='denuncia') |
            Q(nombre__icontains='asesoría') |
            Q(nombre__icontains='asesoria')
        )
        
        # 12. ORDENAR Y LIMITAR
        tramites = tramites.order_by('homoclave')
        
        return list(tramites[:limite])
