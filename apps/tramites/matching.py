# apps/tramites/matching.py
from django.db.models import Q
from .models import Tramite, PerfilInversionista, AsignacionTramite
import re

class MatchTramites:
    """Motor de matching para asignar trámites automáticamente"""
    
    @staticmethod
    def encontrar_tramites_para_inversionista(perfil):
        """Encuentra todos los trámites que aplican al perfil del inversionista"""
        
        # Base: trámites activos
        tramites = Tramite.objects.filter(activo=True)
        
        # 1. Filtrar por tipo de persona
        if perfil.tipo_persona == 'fisica':
            tramites = tramites.filter(aplica_persona_fisica=True)
        else:
            tramites = tramites.filter(aplica_persona_moral=True)
        
        # 2. Filtrar por tamaño de empresa
        if perfil.tamano_empresa != 'cualquier':
            tramites = tramites.filter(
                Q(tamano_empresa=perfil.tamano_empresa) | 
                Q(tamano_empresa='cualquier')
            )
        
        # 3. Filtrar por sector económico
        if perfil.sector != 'cualquier':
            tramites = tramites.filter(
                Q(sector_economico=perfil.sector) | 
                Q(sector_economico='cualquier')
            )
        
        # 4. Filtrar por etapa del negocio
        if perfil.etapa_negocio != 'cualquier':
            tramites = tramites.filter(
                Q(etapa_requerida=perfil.etapa_negocio) | 
                Q(etapa_requerida='cualquier')
            )
        
        # 5. Filtrar por ubicación
        tramites = tramites.filter(
            Q(entidad=perfil.entidad) | 
            Q(entidad='') | 
            Q(nivel_gobierno='federal')  # Trámites federales aplican siempre
        )
        
        # 6. Matching por palabras clave (más preciso)
        tramites_con_match = []
        palabras_negocio = perfil.giro_negocio.lower().split()
        
        for tramite in tramites:
            score = MatchTramites._calcular_score(tramite, perfil, palabras_negocio)
            if score > 0:
                tramites_con_match.append((tramite, score))
        
        # Ordenar por score (mayor coincidencia)
        tramites_con_match.sort(key=lambda x: x[1], reverse=True)
        
        return [t[0] for t in tramites_con_match[:20]]  # Top 20
    
    @staticmethod
    def _calcular_score(tramite, perfil, palabras_negocio):
        """Calcula qué tan relevante es el trámite para el inversionista"""
        score = 50  # Score base
        
        # Aumentar score por coincidencia de palabras clave
        palabras_tramite = tramite.get_palabras_clave_lista()
        coincidencias = sum(1 for p in palabras_negocio if p in palabras_tramite)
        score += coincidencias * 10
        
        # Aumentar score por tipo de trámite relevante
        tipos_relevantes = {
            'constitucion': ['idea', 'constitucion'],
            'operacion': ['constitucion', 'operacion'],
            'construccion': ['construccion'],
            'ambiental': ['industrial', 'construccion', 'energia'],
        }
        
        for tipo, etapas in tipos_relevantes.items():
            if tramite.tipo_tramite == tipo and perfil.etapa_negocio in etapas:
                score += 20
                break
        
        # Bonus por trámites digitales
        if tramite.es_en_linea:
            score += 15
        
        # Penalizar trámites con alta complejidad (muchos requisitos)
        if tramite.num_requisitos > 10:
            score -= 10
        
        return max(0, min(100, score))  # Normalizar entre 0 y 100
    
    @staticmethod
    def asignar_tramites_automaticamente(perfil_id, limite=10):
        """Asigna automáticamente trámites a un inversionista"""
        perfil = PerfilInversionista.objects.get(id=perfil_id)
        
        # Encontrar trámites relevantes
        tramites_relevantes = MatchTramites.encontrar_tramites_para_inversionista(perfil)
        
        # Limitar cantidad
        tramites_a_asignar = tramites_relevantes[:limite]
        
        # Crear asignaciones
        asignaciones = []
        for tramite in tramites_a_asignar:
            asignacion, created = AsignacionTramite.objects.get_or_create(
                inversionista=perfil,
                tramite=tramite,
                defaults={'estado': 'pendiente'}
            )
            asignaciones.append(asignacion)
        
        # Actualizar fecha de último match
        perfil.ultimo_match = timezone.now()
        perfil.save()
        
        return asignaciones