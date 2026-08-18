# apps/ruta_emprendedor/recommendations.py

from apps.tramites.models import Tramite
from .models import FormularioEmprendedor
from apps.municipios.models import Municipio
from django.db.models import Q

class MotorRecomendaciones:
    """
    Motor de recomendación de trámites basado en el formulario del emprendedor.
    """
    
    def __init__(self, formulario):
        self.formulario = formulario
        self.tramites_recomendados = []
        self.pesos = {}
        self.tamano_empresa = formulario.tamano_empresa or 'micro'
        self.municipio = formulario.municipio or ''
        self.sector = formulario.sector or ''
        self.giro = formulario.giro or ''
        self.tipo_operacion = formulario.tipo_operacion or ''
    
    def _get_safe_value(self, value, default=0):
        return value if value is not None else default
    
    def _get_peso_por_tamano(self, tramite):
        """Calcula el peso base según el tamaño de empresa."""
        tamano = self.tamano_empresa
        
        tamano_mapping = {
            'micro': 'peso_micro',
            'pequena': 'peso_pequena',
            'mediana': 'peso_mediana',
            'grande': 'peso_grande',
        }
        
        if tramite.tamano_empresa == 'cualquier':
            pesos = [
                tramite.peso_micro or 50,
                tramite.peso_pequena or 50,
                tramite.peso_mediana or 50,
                tramite.peso_grande or 50
            ]
            return sum(pesos) // 4
        
        campo_peso = tamano_mapping.get(tamano, 'peso_micro')
        return getattr(tramite, campo_peso, 50) or 50
    
    def _trámite_aplica_por_tamaño(self, tramite):
        """Verifica si un trámite aplica al tamaño de empresa seleccionado."""
        if tramite.tamano_empresa == 'cualquier':
            return True
        return tramite.tamano_empresa == self.tamano_empresa
    
    def _trámite_aplica_por_sector(self, tramite):
        """Verifica si un trámite aplica al sector seleccionado."""
        if not self.sector:
            return True
        
        # Palabras clave por sector
        sector_keywords = {
            'energetico': ['energía', 'petróleo', 'gas', 'combustible', 'hidrocarburos', 'eléctrico', 'solar', 'eólico'],
            'comercial': ['comercio', 'venta', 'tienda', 'mercado', 'comercial', 'distribución'],
            'servicios': ['servicios', 'consultoría', 'profesional', 'asesoría', 'atención'],
            'industrial': ['industrial', 'manufactura', 'producción', 'fábrica', 'planta'],
            'turismo': ['turismo', 'hotel', 'restaurante', 'viaje', 'excursión'],
            'agroindustria': ['agro', 'agricultura', 'campo', 'ganadero', 'cultivo'],
            'construccion': ['construcción', 'obra', 'edificación', 'vivienda', 'desarrollo'],
            'logistica': ['transporte', 'logística', 'carga', 'vehículo', 'almacenamiento'],
            'tecnologia': ['tecnología', 'software', 'digital', 'informática'],
        }
        
        if self.sector in sector_keywords:
            keywords = sector_keywords[self.sector]
            nombre_lower = tramite.nombre.lower()
            desc_lower = tramite.descripcion_ciudadana.lower() if tramite.descripcion_ciudadana else ''
            
            for keyword in keywords:
                if keyword in nombre_lower or keyword in desc_lower:
                    return True
        
        # Si no hay coincidencia, solo aplicar trámites generales
        return tramite.tipo_tramite in ['constitucion', 'fiscal', 'inscripcion']
    
    def recomendar(self):
        """Ejecuta todas las reglas de recomendación."""
        f = self.formulario
        
        # ============================================================
        # REGLA 1: TRÁMITES MUNICIPALES - SOLO DEL MUNICIPIO SELECCIONADO
        # ============================================================
        if f.municipio:
            tramites = Tramite.objects.filter(
                activo=True,
                nivel_gobierno='municipal',
                municipio__iexact=f.municipio
            )
            for t in tramites:
                if self._trámite_aplica_por_tamaño(t):
                    peso = self._get_peso_por_tamano(t) // 8
                    self._agregar_tramite(t, peso=max(5, peso))
        
        # ============================================================
        # REGLA 2: TRÁMITES DE CONSTITUCIÓN (SIEMPRE APLICAN)
        # ============================================================
        if f.constitucion == 'me_quiero_constituir':
            tramites = Tramite.objects.filter(
                Q(activo=True) &
                (
                    Q(nombre__icontains='constitución') |
                    Q(nombre__icontains='constitucion') |
                    Q(nombre__icontains='sociedad') |
                    Q(nombre__icontains='inscripción') |
                    Q(nombre__icontains='registro') |
                    Q(nombre__icontains='notarial')
                )
            )
            for t in tramites:
                if self._trámite_aplica_por_tamaño(t):
                    peso = self._get_peso_por_tamano(t) // 10
                    self._agregar_tramite(t, peso=max(4, peso))
        
        # ============================================================
        # REGLA 3: TRÁMITES FISCALES (SIEMPRE APLICAN)
        # ============================================================
        tramites = Tramite.objects.filter(
            Q(activo=True) &
            (
                Q(nombre__icontains='rfc') |
                Q(nombre__icontains='sat') |
                Q(nombre__icontains='fiscal') |
                Q(nombre__icontains='contribuyentes') |
                Q(nombre__icontains='impuestos')
            )
        )
        for t in tramites:
            if self._trámite_aplica_por_tamaño(t):
                peso = self._get_peso_por_tamano(t) // 10
                self._agregar_tramite(t, peso=max(4, peso))
        
        # ============================================================
        # REGLA 4: LICENCIAS (si tiene espacio físico)
        # ============================================================
        if f.tiene_espacio_fisico == 'si':
            tramites = Tramite.objects.filter(
                Q(activo=True) &
                (
                    Q(nombre__icontains='licencia de funcionamiento') |
                    Q(nombre__icontains='licencia municipal') |
                    Q(nombre__icontains='permiso de funcionamiento') |
                    Q(nombre__icontains='apertura') |
                    Q(nombre__icontains='funcionamiento')
                )
            )
            for t in tramites:
                if self._trámite_aplica_por_tamaño(t):
                    peso = self._get_peso_por_tamano(t) // 10
                    self._agregar_tramite(t, peso=max(4, peso))
        
        # ============================================================
        # REGLA 5: CONSTRUCCIÓN (si aplica)
        # ============================================================
        if f.requiere_construccion == 'si':
            tramites = Tramite.objects.filter(
                Q(activo=True) &
                (
                    Q(nombre__icontains='licencia de construcción') |
                    Q(nombre__icontains='permiso de construcción') |
                    Q(nombre__icontains='constancia de terminación') |
                    Q(nombre__icontains='uso de suelo') |
                    Q(nombre__icontains='factibilidad') |
                    Q(nombre__icontains='obra')
                )
            )
            for t in tramites:
                if self._trámite_aplica_por_tamaño(t):
                    peso = self._get_peso_por_tamano(t) // 10
                    self._agregar_tramite(t, peso=max(4, peso))
        
        # ============================================================
        # REGLA 6: PERSONAL (si tiene empleados)
        # ============================================================
        if f.tiene_personal == 'si':
            num_empleados = self._get_safe_value(f.num_empleados, 0)
            if num_empleados > 0:
                tramites = Tramite.objects.filter(
                    Q(activo=True) &
                    (
                        Q(nombre__icontains='imss') |
                        Q(nombre__icontains='seguro') |
                        Q(nombre__icontains='patronal') |
                        Q(nombre__icontains='empleados') |
                        Q(nombre__icontains='trabajadores')
                    )
                )
                for t in tramites:
                    if self._trámite_aplica_por_tamaño(t):
                        peso = self._get_peso_por_tamano(t) // 12
                        self._agregar_tramite(t, peso=max(3, peso))
        
        # ============================================================
        # REGLA 7: BEBIDAS ALCOHÓLICAS
        # ============================================================
        if f.venta_bebidas_alcoholicas == 'si':
            tramites = Tramite.objects.filter(
                Q(activo=True) &
                (
                    Q(nombre__icontains='alcohol') |
                    Q(nombre__icontains='bebidas') |
                    Q(nombre__icontains='alcoholes') |
                    Q(nombre__icontains='licor')
                )
            )
            for t in tramites:
                if self._trámite_aplica_por_tamaño(t):
                    peso = self._get_peso_por_tamano(t) // 10
                    self._agregar_tramite(t, peso=max(4, peso))
        
        # ============================================================
        # REGLA 8: RESIDUOS
        # ============================================================
        if f.genera_residuos == 'si':
            tramites = Tramite.objects.filter(
                Q(activo=True) &
                (
                    Q(nombre__icontains='residuos') |
                    Q(nombre__icontains='desechos') |
                    Q(nombre__icontains='manejo de residuos') |
                    Q(nombre__icontains='basura')
                )
            )
            for t in tramites:
                if self._trámite_aplica_por_tamaño(t):
                    peso = self._get_peso_por_tamano(t) // 12
                    self._agregar_tramite(t, peso=max(3, peso))
        
        # ============================================================
        # REGLA 9: ANUNCIOS
        # ============================================================
        if f.requiere_anuncios == 'si':
            tramites = Tramite.objects.filter(
                Q(activo=True) &
                (
                    Q(nombre__icontains='anuncios') |
                    Q(nombre__icontains='publicidad') |
                    Q(nombre__icontains='carteles') |
                    Q(nombre__icontains='espectaculares')
                )
            )
            for t in tramites:
                if self._trámite_aplica_por_tamaño(t):
                    peso = self._get_peso_por_tamano(t) // 12
                    self._agregar_tramite(t, peso=max(3, peso))
        
        # ============================================================
        # REGLA 10: EMISIONES AMBIENTALES (solo si aplica)
        # ============================================================
        if f.genera_emisiones == 'si':
            tramites = Tramite.objects.filter(
                Q(activo=True) &
                (
                    Q(nombre__icontains='ambiental') |
                    Q(nombre__icontains='emisiones') |
                    Q(nombre__icontains='ecológico') |
                    Q(nombre__icontains='impacto ambiental') |
                    Q(nombre__icontains='atmósfera')
                )
            )
            for t in tramites:
                if self._trámite_aplica_por_tamaño(t):
                    peso = self._get_peso_por_tamano(t) // 10
                    self._agregar_tramite(t, peso=max(4, peso))
        
        # ============================================================
        # REGLA 11: SECTOR ECONÓMICO - FILTRAR POR SECTOR
        # ============================================================
        if self.sector:
            sector_keywords = {
                'energetico': ['energía', 'petróleo', 'gas', 'combustible', 'hidrocarburos', 'eléctrico', 'solar'],
                'comercial': ['comercio', 'venta', 'tienda', 'mercado', 'comercial', 'distribución'],
                'servicios': ['servicios', 'consultoría', 'profesional', 'asesoría'],
                'industrial': ['industrial', 'manufactura', 'producción', 'fábrica'],
                'turismo': ['turismo', 'hotel', 'restaurante', 'viaje'],
                'agroindustria': ['agro', 'agricultura', 'campo', 'ganadero'],
                'construccion': ['construcción', 'obra', 'edificación', 'vivienda'],
                'logistica': ['transporte', 'logística', 'carga', 'vehículo'],
                'tecnologia': ['tecnología', 'software', 'digital', 'informática'],
            }
            
            if self.sector in sector_keywords:
                keywords = sector_keywords[self.sector]
                for keyword in keywords:
                    tramites = Tramite.objects.filter(
                        Q(activo=True) &
                        (
                            Q(nombre__icontains=keyword) |
                            Q(descripcion_ciudadana__icontains=keyword) |
                            Q(palabras_clave__icontains=keyword)
                        )
                    )
                    for t in tramites:
                        if t.id not in self.pesos and self._trámite_aplica_por_tamaño(t):
                            peso = self._get_peso_por_tamano(t) // 15
                            self._agregar_tramite(t, peso=max(2, peso))
        
        # ============================================================
        # ORDENAR Y ELIMINAR DUPLICADOS
        # ============================================================
        tramites_unicos = {}
        for t in self.tramites_recomendados:
            if t.id not in tramites_unicos or self.pesos[t.id] > tramites_unicos[t.id].get('peso', 0):
                tramites_unicos[t.id] = {
                    'tramite': t,
                    'peso': self.pesos[t.id]
                }
        
        tramites_ordenados = sorted(
            tramites_unicos.values(),
            key=lambda x: x['peso'],
            reverse=True
        )
        
        return [item['tramite'] for item in tramites_ordenados]
    
    def _agregar_tramite(self, tramite, peso=5):
        """Agrega un trámite con su peso. Si ya existe, acumula el peso."""
        if tramite.id not in self.pesos:
            self.tramites_recomendados.append(tramite)
            self.pesos[tramite.id] = peso
        else:
            nuevo_peso = min(self.pesos[tramite.id] + peso, 100)
            self.pesos[tramite.id] = nuevo_peso
    
    def get_peso(self, tramite_id):
        return self.pesos.get(tramite_id, 0)
    
    def get_recomendaciones_por_categoria(self):
        """Retorna las recomendaciones organizadas por nivel de gobierno."""
        tramites = self.recomendar()
        resultado = {
            'federal': [], 
            'estatal': [], 
            'municipal': []
        }
        
        for t in tramites:
            nivel = t.nivel_gobierno.lower() if t.nivel_gobierno else 'estatal'
            
            if nivel == 'federal':
                resultado['federal'].append({
                    'tramite': t, 
                    'peso': self.get_peso(t.id)
                })
            elif nivel == 'municipal':
                resultado['municipal'].append({
                    'tramite': t, 
                    'peso': self.get_peso(t.id)
                })
            else:
                resultado['estatal'].append({
                    'tramite': t, 
                    'peso': self.get_peso(t.id)
                })
        
        return resultado
    
    def get_top_recomendaciones(self, limite=20):
        return self.recomendar()[:limite]