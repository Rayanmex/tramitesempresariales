from apps.tramites.models import PerfilInversionista, AsignacionTramite, Tramite  # <-- Importar desde tramites
from django.db.models import Q
import re

class MotorRecomendaciones:
    """
    Motor inteligente para recomendar trámites según perfil del inversionista
    """
    
    @staticmethod
    def recomendar_tramites(perfil, tipo_inmueble=None, servicios_necesarios=None, 
                           permisos_necesarios=None, servicios_adicionales=None, 
                           actividades=None):
        """
        Función principal que recomienda trámites basados en el perfil
        y las respuestas adicionales del formulario
        """
        tramites_recomendados = []
        prioridad_alta = []
        prioridad_media = []
        prioridad_baja = []
        
        # 1. Filtrar trámites según el perfil básico
        tramites_base = Tramite.objects.filter(activo=True)
        
        # Filtrar por tipo de persona
        if perfil.tipo_persona == 'fisica':
            tramites_base = tramites_base.filter(aplica_persona_fisica=True)
        elif perfil.tipo_persona == 'moral':
            tramites_base = tramites_base.filter(aplica_persona_moral=True)
        
        # Filtrar por sector económico
        if perfil.sector != 'cualquier':
            tramites_base = tramites_base.filter(
                Q(sector_economico='cualquier') | Q(sector_economico=perfil.sector)
            )
        
        # Filtrar por tamaño de empresa
        if perfil.tamano_empresa != 'cualquier':
            tramites_base = tramites_base.filter(
                Q(tamano_empresa='cualquier') | Q(tamano_empresa=perfil.tamano_empresa)
            )
        
        # Filtrar por etapa del negocio
        if perfil.etapa_negocio != 'cualquier':
            tramites_base = tramites_base.filter(
                Q(etapa_requerida='cualquier') | Q(etapa_requerida=perfil.etapa_negocio)
            )
        
        # 2. Asignar prioridad según el perfil
        for tramite in tramites_base:
            puntaje = 0
            razones = []
            
            # Coincidencia exacta de etapa
            if tramite.etapa_requerida == perfil.etapa_negocio:
                puntaje += 3
                razones.append(f"Coincide con tu etapa")
            
            # Coincidencia de sector
            if tramite.sector_economico == perfil.sector:
                puntaje += 2
                razones.append(f"Coincide con tu sector")
            
            # Coincidencia de tamaño
            if tramite.tamano_empresa == perfil.tamano_empresa:
                puntaje += 1
                razones.append(f"Coincide con tu tamaño de empresa")
            
            # Palabras clave en el giro del negocio
            if perfil.giro_negocio and tramite.palabras_clave:
                palabras_giro = set(perfil.giro_negocio.lower().split())
                palabras_tramite = set(tramite.get_palabras_clave_lista())
                coincidencias = palabras_giro.intersection(palabras_tramite)
                if coincidencias:
                    puntaje += len(coincidencias) * 2
                    razones.append(f"Coincidencia en palabras clave")
            
            # 3. Evaluar necesidades específicas
            if servicios_necesarios:
                for servicio in servicios_necesarios:
                    if servicio in tramite.palabras_clave.lower():
                        puntaje += 2
                        razones.append(f"Requiere servicio: {servicio}")
            
            if permisos_necesarios:
                for permiso in permisos_necesarios:
                    if permiso.replace('_', ' ') in tramite.palabras_clave.lower():
                        puntaje += 2
                        razones.append(f"Requiere permiso: {permiso}")
            
            # Clasificar por prioridad
            if puntaje >= 4:
                prioridad_alta.append((tramite, puntaje, razones))
            elif puntaje >= 2:
                prioridad_media.append((tramite, puntaje, razones))
            else:
                prioridad_baja.append((tramite, puntaje, razones))
        
        # Ordenar por puntaje
        prioridad_alta.sort(key=lambda x: x[1], reverse=True)
        prioridad_media.sort(key=lambda x: x[1], reverse=True)
        prioridad_baja.sort(key=lambda x: x[1], reverse=True)
        
        # Guardar asignaciones en la base de datos
        todas_asignaciones = prioridad_alta + prioridad_media + prioridad_baja
        for tramite, puntaje, razones in todas_asignaciones[:30]:
            AsignacionTramite.objects.update_or_create(
                inversionista=perfil,
                tramite=tramite,
                defaults={
                    'prioridad': 1 if puntaje >= 4 else (2 if puntaje >= 2 else 3),
                    'notas': f"Puntaje: {puntaje}. Razones: {', '.join(razones[:3])}"
                }
            )
        
        return {
            'alta': prioridad_alta[:10],
            'media': prioridad_media[:10], 
            'baja': prioridad_baja[:10],
            'total': len(todas_asignaciones)
        }
    
    @staticmethod
    def recomendar_servicios_basicos(perfil, servicios_necesarios=None):
        """
        Recomendar trámites específicos para servicios básicos
        """
        recomendaciones = []
        
        if servicios_necesarios:
            # Mapeo de servicios a trámites relacionados
            mapa_servicios = {
                'agua': {
                    'nombre': 'Contrato de servicio de agua potable',
                    'descripcion': 'Solicita el servicio de agua potable para tu negocio',
                    'dependencia': 'Sistema de Agua Potable'
                },
                'luz': {
                    'nombre': 'Contrato de servicio eléctrico',
                    'descripcion': 'Contrata el servicio de energía eléctrica para tu negocio',
                    'dependencia': 'Comisión Federal de Electricidad (CFE)'
                },
                'internet': {
                    'nombre': 'Contrato de internet y telecomunicaciones',
                    'descripcion': 'Solicita servicios de internet, telefonía y telecomunicaciones',
                    'dependencia': 'Compañías de telecomunicaciones autorizadas'
                },
                'gas': {
                    'nombre': 'Contrato de servicio de gas LP/natural',
                    'descripcion': 'Contrata el servicio de gas para tu negocio',
                    'dependencia': 'Distribuidor autorizado de gas'
                },
                'drenaje': {
                    'nombre': 'Contrato de drenaje y alcantarillado',
                    'descripcion': 'Solicita el servicio de drenaje y alcantarillado',
                    'dependencia': 'Sistema de Agua Potable'
                },
                'telefonia': {
                    'nombre': 'Contrato de telefonía fija',
                    'descripcion': 'Contrata el servicio de telefonía fija para tu negocio',
                    'dependencia': 'Compañías de telecomunicaciones autorizadas'
                }
            }
            
            for servicio in servicios_necesarios:
                if servicio in mapa_servicios and servicio != 'ninguno':
                    recomendaciones.append(mapa_servicios[servicio])
        
        return recomendaciones