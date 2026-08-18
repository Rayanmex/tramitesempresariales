"""
Motor SIMPLIFICADO que SOLO asigna trámites OBLIGATORIOS
"""
from django.db.models import Q
from apps.tramites.models import Tramite

class MotorRecomendacionesV2:
    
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
        
        self.pesos = {}
        self.razones = {}

    def recomendar(self, limite=50):
        tramites = Tramite.objects.filter(activo=True, es_obligatorio_general=True)
        
        # Filtrar por tipo de persona
        if self.tipo_persona == 'fisica':
            tramites = tramites.filter(Q(tipo_persona='ambos') | Q(tipo_persona='fisica') | Q(tipo_persona=''))
            tramites = tramites.exclude(Q(tipo_persona='moral') | Q(nombre__icontains='persona moral') | Q(homoclave__icontains='MORAL'))
        else:
            tramites = tramites.filter(Q(tipo_persona='ambos') | Q(tipo_persona='moral') | Q(tipo_persona=''))
            tramites = tramites.exclude(Q(tipo_persona='fisica') | Q(nombre__icontains='persona física') | Q(homoclave__icontains='FISICA'))
        
        # Filtrar por municipio
        if self.municipio:
            tramites = tramites.filter(
                Q(nivel_gobierno='federal') | 
                Q(nivel_gobierno='estatal') | 
                Q(nivel_gobierno='municipal', municipio__icontains=self.municipio)
            )
        else:
            tramites = tramites.filter(Q(nivel_gobierno='federal') | Q(nivel_gobierno='estatal'))
        
        # Si no tiene espacio, excluir municipales
        if not self.tiene_espacio:
            tramites = tramites.exclude(nivel_gobierno='municipal')
        
        # Si no tiene empleados, excluir IMSS
        if not self.tiene_empleados or self.num_empleados == 0:
            tramites = tramites.exclude(
                Q(nombre__icontains='imss') | 
                Q(nombre__icontains='infonavit') | 
                Q(nombre__icontains='alta patronal') | 
                Q(nombre__icontains='registro patronal')
            )
        
        # Excluir asesorías y consultas
        tramites = tramites.exclude(
            Q(tipo_tramite='asesoria') | 
            Q(tipo_tramite='consulta') | 
            Q(tipo_tramite='queja') | 
            Q(tipo_tramite='denuncia') | 
            Q(nombre__icontains='asesoría') | 
            Q(nombre__icontains='asesoria')
        )
        
        # Excluir trámites de turismo si no es turismo
        if self.sector != 'turismo':
            tramites = tramites.exclude(
                Q(nombre__icontains='registro nacional de turismo') | 
                Q(nombre__icontains='rnt')
            )
        
        # Excluir construcción si no aplica
        if self.sector != 'construccion' and not self.requiere_construccion:
            tramites = tramites.exclude(
                Q(nombre__icontains='construcción') | 
                Q(nombre__icontains='construccion') | 
                Q(nombre__icontains='obra')
            )
        
        # Excluir alcohol si no vende
        if not self.venta_alcohol:
            tramites = tramites.exclude(
                Q(nombre__icontains='alcohol') | 
                Q(nombre__icontains='bebidas alcohólicas') | 
                Q(homoclave__startswith='ALC-')
            )
        
        # Excluir residuos/emisiones si no aplica
        if not self.genera_residuos and not self.genera_emisiones:
            tramites = tramites.exclude(
                Q(nombre__icontains='residuos') | 
                Q(nombre__icontains='emisiones') | 
                Q(nombre__icontains='atmósfera')
            )
        
        # Asignar pesos
        for t in tramites:
            self.pesos[t.id] = 100
            self.razones[t.id] = ['Trámite obligatorio para tu negocio']
        
        return list(tramites.order_by('homoclave')[:limite])
    
    def get_recomendaciones_con_detalle(self, limite=50):
        tramites = self.recomendar(limite)
        resultado = []
        for t in tramites:
            resultado.append({
                'tramite': t,
                'peso': self.get_peso(t.id),
                'razones': self.get_razones(t.id),
                'prioridad': self._calcular_prioridad(self.get_peso(t.id)),
            })
        return resultado
    
    def get_peso(self, tramite_id):
        return self.pesos.get(tramite_id, 0)
    
    def get_razones(self, tramite_id):
        return self.razones.get(tramite_id, [])
    
    def _calcular_prioridad(self, peso):
        if peso >= 70:
            return 1
        elif peso >= 40:
            return 2
        else:
            return 3
    
    def get_recomendaciones_por_nivel(self, limite=50):
        tramites = self.recomendar(limite)
        resultado = {'federal': [], 'estatal': [], 'municipal': []}
        for t in tramites:
            nivel = t.nivel_gobierno.lower()
            if nivel in resultado:
                resultado[nivel].append({
                    'tramite': t,
                    'peso': self.get_peso(t.id),
                    'razones': self.get_razones(t.id),
                    'prioridad': self._calcular_prioridad(self.get_peso(t.id)),
                })
        return resultado
