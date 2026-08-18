from django.db import models
import json

class Tramite(models.Model):
    """
    Modelo único y centralizado para todos los trámites
    (Estatales, Municipales, Federales)
    """
    
    # ========== IDENTIFICACIÓN BÁSICA ==========
    
    homoclave = models.CharField(max_length=100, unique=True, db_index=True)
    nombre = models.CharField(max_length=500)
    descripcion = models.TextField()
    descripcion_ciudadana = models.TextField(blank=True)
    
    # ========== CLASIFICACIÓN JERÁRQUICA ==========
    NIVEL_GOBIERNO = [
        ('federal', 'Federal'),
        ('estatal', 'Estatal'),
        ('municipal', 'Municipal'),
    ]
    nivel_gobierno = models.CharField(max_length=20, choices=NIVEL_GOBIERNO, default='estatal')

    # ========== CONTACTO ==========
    telefono = models.CharField(
        max_length=100,
        blank=True,
        help_text="Número de teléfono de contacto"
    )
    direccion = models.TextField(
        blank=True,
        help_text="Dirección física del trámite"
    )

    # apps/tramites/models.py - Agregar este campo a la clase Tramite

    paso_sugerido = models.IntegerField(
        null=True, 
        blank=True,
        help_text="Orden sugerido para la ruta del emprendedor (1=primero, 2=segundo, etc.)"
    )
    grupo_tramite = models.CharField(
        max_length=50,
        blank=True,
        choices=[
            ('constitucion', 'Constitución'),
            ('fiscal', 'Fiscal'),
            ('municipal', 'Municipal'),
            ('laboral', 'Laboral'),
            ('ambiental', 'Ambiental'),
            ('operacion', 'Operación'),
            ('otros', 'Otros'),
        ],
        default='otros'
    )
    
    # Ubicación geográfica
    entidad = models.CharField(max_length=100, default='Tabasco')
    municipio = models.CharField(max_length=100, blank=True)
    
    # Dependencia responsable
    dependencia = models.CharField(max_length=300)
    unidad_administrativa = models.CharField(max_length=300, blank=True)
    siglas_dependencia = models.CharField(max_length=50, blank=True)
    
    # ========== TIPO DE SUJETO ==========
    TIPO_SUJETO = [
        ('estatal', 'Administración Pública Estatal'),
        ('municipal', 'Administración Pública Municipal'),
        ('federal', 'Administración Pública Federal'),
        ('otro', 'Otro'),
    ]
    tipo_sujeto = models.CharField(max_length=50, choices=TIPO_SUJETO, default='estatal', blank=True)
    
    # ========== CLASIFICACIÓN POR TIPO DE TRÁMITE ==========
    TIPO_TRAMITE = [
        ('constitucion', 'Constitución de empresa'),
        ('operacion', 'Operación y funcionamiento'),
        ('ambiental', 'Ambiental'),
        ('construccion', 'Construcción y uso de suelo'),
        ('salud', 'Salud y protección civil'),
        ('fiscal', 'Fiscal y tributario'),
        ('laboral', 'Laboral'),
        ('comercio', 'Comercio exterior'),
        ('propiedad', 'Propiedad intelectual'),
        ('seguridad', 'Seguridad'),
        ('educacion', 'Educación y certificación'),
        ('social', 'Social'),
        ('convenio', 'Convenio'),
        ('examen', 'Examen'),
        ('certificacion', 'Certificación'),
        ('inscripcion', 'Inscripción'),
        ('asesoria', 'Asesoría'),
        ('otros', 'Otros'),
    ]
    tipo_tramite = models.CharField(max_length=50, choices=TIPO_TRAMITE, default='otros')
    
    # ========== SECTORES ECONÓMICOS ==========
    SECTORES = [
        ('industrial', 'Industrial'),
        ('comercial', 'Comercial'),
        ('servicios', 'Servicios'),
        ('agropecuario', 'Agropecuario'),
        ('turismo', 'Turismo'),
        ('tecnologia', 'Tecnología'),
        ('construccion', 'Construcción'),
        ('energia', 'Energía'),
        ('cualquier', 'Cualquier sector'),
    ]
    
    # ========== TAMAÑO DE EMPRESA ==========
    TAMANO_EMPRESA = [
        ('micro', 'Microempresa'),
        ('pequena', 'Pequeña empresa'),
        ('mediana', 'Mediana empresa'),
        ('grande', 'Gran empresa'),
        ('cualquier', 'Cualquier tamaño'),
    ]
    
    # ========== ETAPA DEL NEGOCIO ==========
    ETAPA = [
        ('idea', 'Idea / Planeación'),
        ('constitucion', 'Constitución legal'),
        ('operacion', 'En operación'),
        ('expansion', 'Expansión'),
        ('ninguna', 'Ninguna de las anteriores'),
        ('cualquier', 'Cualquier etapa'),
    ]
    
    # ========== PERFIL DEL INVERSIONISTA ==========
    TIPO_PERSONA = [
        ('fisica', 'Persona Física'),
        ('moral', 'Persona Moral'),
        ('ambos', 'Ambos'),
    ]
    tipo_persona = models.CharField(max_length=20, choices=TIPO_PERSONA, default='ambos')
    
    TIPO_SOLICITANTE = [
        ('interesado', 'Interesado'),
        ('representante_legal', 'Representante legal'),
        ('tutor', 'Tutor'),
        ('padres', 'Padres'),
        ('tercero', 'Tercero con carta poder'),
        ('cualquier', 'Cualquier persona'),
    ]
    quien_solicita = models.CharField(max_length=200, blank=True)
    
    # ========== ETAPA DEL NEGOCIO ==========
    etapa_empresa = models.CharField(max_length=50, choices=ETAPA, default='cualquier', blank=True)
    
    # ============================================================
    # NUEVOS CAMPOS PARA TAMAÑO DE EMPRESA Y COMPLEJIDAD
    # ============================================================
    
    # ✅ Campo para indicar a qué tamaños de empresa aplica este trámite
    tamano_empresa = models.CharField(
        max_length=20, 
        choices=TAMANO_EMPRESA, 
        default='cualquier',
        help_text="Tamaño de empresa al que aplica este trámite"
    )
    
    # ✅ Nivel de complejidad del trámite
    NIVEL_COMPLEJIDAD = [
        ('basico', 'Básico'),
        ('medio', 'Medio'),
        ('alto', 'Alto'),
        ('muy_alto', 'Muy Alto'),
    ]
    
    nivel_complejidad = models.CharField(
        max_length=20, 
        choices=NIVEL_COMPLEJIDAD, 
        default='basico',
        help_text="Nivel de complejidad del trámite"
    )
    
    # ✅ Pesos por tamaño de empresa (0-100)
    peso_micro = models.PositiveIntegerField(
        default=0, 
        help_text="Peso para microempresas (0-100)"
    )
    peso_pequena = models.PositiveIntegerField(
        default=0, 
        help_text="Peso para pequeñas empresas (0-100)"
    )
    peso_mediana = models.PositiveIntegerField(
        default=0, 
        help_text="Peso para medianas empresas (0-100)"
    )
    peso_grande = models.PositiveIntegerField(
        default=0, 
        help_text="Peso para grandes empresas (0-100)"
    )
    
    # ✅ Pesos por complejidad (0-100)
    peso_basico = models.PositiveIntegerField(
        default=0, 
        help_text="Peso para trámites básicos (0-100)"
    )
    peso_medio = models.PositiveIntegerField(
        default=0, 
        help_text="Peso para trámites medios (0-100)"
    )
    peso_alto = models.PositiveIntegerField(
        default=0, 
        help_text="Peso para trámites altos (0-100)"
    )
    peso_muy_alto = models.PositiveIntegerField(
        default=0, 
        help_text="Peso para trámites muy altos (0-100)"
    )
    
    # ============================================================
    # NUEVOS CAMPOS PARA REGLAS BOOLEANAS (Propuesta Gemini)
    # ============================================================
    
    # Reglas generales
    es_obligatorio_general = models.BooleanField(
        default=False,
        help_text="Este trámite es obligatorio para todos los negocios"
    )
    requiere_persona_moral = models.BooleanField(
        default=False,
        help_text="Este trámite solo aplica para personas morales"
    )
    
    # Reglas específicas del formulario
    requiere_empleados = models.BooleanField(
        default=False,
        help_text="Aplica si el negocio tiene empleados"
    )
    requiere_obra_nueva = models.BooleanField(
        default=False,
        help_text="Aplica si requiere construcción nueva"
    )
    requiere_venta_alcohol = models.BooleanField(
        default=False,
        help_text="Aplica si vende bebidas alcohólicas"
    )
    requiere_impacto_ambiental = models.BooleanField(
        default=False,
        help_text="Aplica si genera impacto ambiental"
    )
    requiere_zona_federal = models.BooleanField(
        default=False,
        help_text="Aplica si está en zona federal"
    )
    requiere_zona_arqueologica = models.BooleanField(
        default=False,
        help_text="Aplica si está en zona arqueológica"
    )
    requiere_anuncios = models.BooleanField(
        default=False,
        help_text="Aplica si requiere anuncios/publicidad"
    )
    requiere_proteccion_civil = models.BooleanField(
        default=False,
        help_text="Aplica si requiere dictamen de protección civil"
    )
    requiere_residuos = models.BooleanField(
        default=False,
        help_text="Aplica si genera residuos especiales"
    )
    requiere_emisiones = models.BooleanField(
        default=False,
        help_text="Aplica si genera emisiones contaminantes"
    )
    
    # ============================================================
    # NUEVOS CAMPOS PARA PESOS DE REGLAS (Configurables)
    # ============================================================
    
    peso_obligatorio = models.PositiveIntegerField(
        default=100,
        help_text="Peso para trámites obligatorios (0-100)"
    )
    peso_empleados = models.PositiveIntegerField(
        default=30,
        help_text="Peso cuando aplica por empleados (0-100)"
    )
    peso_obra_nueva = models.PositiveIntegerField(
        default=25,
        help_text="Peso cuando aplica por obra nueva (0-100)"
    )
    peso_venta_alcohol = models.PositiveIntegerField(
        default=35,
        help_text="Peso cuando aplica por venta de alcohol (0-100)"
    )
    peso_impacto_ambiental = models.PositiveIntegerField(
        default=40,
        help_text="Peso cuando aplica por impacto ambiental (0-100)"
    )
    peso_zona_federal = models.PositiveIntegerField(
        default=35,
        help_text="Peso cuando aplica por zona federal (0-100)"
    )
    peso_zona_arqueologica = models.PositiveIntegerField(
        default=30,
        help_text="Peso cuando aplica por zona arqueológica (0-100)"
    )
    peso_anuncios = models.PositiveIntegerField(
        default=15,
        help_text="Peso cuando aplica por anuncios (0-100)"
    )
    peso_proteccion_civil = models.PositiveIntegerField(
        default=30,
        help_text="Peso cuando aplica por protección civil (0-100)"
    )
    peso_residuos = models.PositiveIntegerField(
        default=25,
        help_text="Peso cuando aplica por residuos (0-100)"
    )
    peso_emisiones = models.PositiveIntegerField(
        default=30,
        help_text="Peso cuando aplica por emisiones (0-100)"
    )
    peso_sector = models.PositiveIntegerField(
        default=20,
        help_text="Peso por coincidencia de sector (0-100)"
    )
    peso_giro = models.PositiveIntegerField(
        default=25,
        help_text="Peso por coincidencia de giro (0-100)"
    )
    
    # ============================================================
    # CAMPOS PARA SECTORES Y GIROS (JSON)
    # ============================================================
    
    sectores_aplicables = models.JSONField(
        default=list, 
        blank=True,
        help_text="Lista de sectores a los que aplica (ej: ['comercial', 'servicios'])"
    )
    giros_especificos = models.JSONField(
        default=list, 
        blank=True,
        help_text="Lista de giros específicos a los que aplica (ej: ['restaurante', 'tienda'])"
    )
    
    # ========== COSTOS Y TIEMPOS ==========
    tiene_costo = models.BooleanField(default=False)
    costo_promedio = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    moneda = models.CharField(max_length=20, default='MXN')
    descripcion_costo = models.TextField(blank=True)
    
    # Campos adicionales de costo
    monto_fijo = models.BooleanField(default=False, help_text="Indica si el costo es fijo")
    rango_monto_inicial = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    rango_monto_final = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    metodo_calculo_monto = models.TextField(blank=True, help_text="Metodología utilizada para cálculo del monto")
    momento_pago = models.CharField(max_length=200, blank=True, help_text="Momento en que se realiza el pago")
    pago_oficinas = models.BooleanField(default=False)
    pago_banco = models.BooleanField(default=False)
    pago_en_linea = models.BooleanField(default=False)
    pago_tiendas = models.BooleanField(default=False)
    otros_metodos_pago = models.TextField(blank=True)
    
    # Tiempos
    tiempo_promedio_resolucion = models.CharField(max_length=100, blank=True)
    vigencia = models.CharField(max_length=100, default='Indefinido')
    plazo_prevencion = models.CharField(max_length=100, blank=True)
    plazo_para_prevenir = models.CharField(max_length=100, blank=True)
    plazo_maximo = models.CharField(max_length=100, blank=True)
    
    # ========== CANALES Y DIGITALIZACIÓN ==========
    canales_atencion = models.CharField(max_length=200, blank=True)
    es_en_linea = models.BooleanField(default=False)
    url_tramite = models.URLField(blank=True)
    es_presencial = models.BooleanField(default=True)
    lugar_atencion = models.TextField(blank=True)
    horario_atencion = models.CharField(max_length=200, blank=True)
    porcentaje_digital = models.IntegerField(default=0, help_text="0-100%")
    
    # Capacidades digitales
    permite_agendar_cita = models.BooleanField(default=False)
    agendar_cita_en_linea = models.BooleanField(default=False)
    descarga_formatos = models.BooleanField(default=False)
    llenar_en_linea = models.BooleanField(default=False)
    enviar_formatos = models.BooleanField(default=False)
    existe_app = models.BooleanField(default=False)
    existe_web = models.BooleanField(default=False)
    completamente_en_linea = models.BooleanField(default=False)
    cargar_documentos = models.BooleanField(default=False)
    dar_seguimiento_linea = models.BooleanField(default=False)
    enviar_recibir_info = models.BooleanField(default=False)
    resolucion_internet = models.BooleanField(default=False)
    firma_electronica = models.BooleanField(default=False)
    notificaciones_linea = models.BooleanField(default=False)
    notificaciones_plazo_prevencion = models.BooleanField(default=False)
    notificaciones_plazo_respuesta = models.BooleanField(default=False)
    resolucion_inmediata = models.BooleanField(default=False)
    
    # URLs adicionales
    formatos_url = models.URLField(blank=True, null=True)
    proceso_url = models.URLField(blank=True, null=True)
    tabulador_url = models.URLField(blank=True, null=True)
    liga_descarga = models.URLField(blank=True, null=True)
    
    # ========== REQUISITOS Y DOCUMENTACIÓN ==========
    requisitos_documentacion = models.JSONField(default=list, blank=True)
    num_requisitos = models.PositiveIntegerField(default=0)
    requisitos_texto = models.TextField(blank=True)
    num_formatos = models.PositiveIntegerField(default=0)
    
    # ========== INSPECCIONES ==========
    requiere_inspeccion = models.BooleanField(default=False)
    objetivo_inspeccion = models.TextField(blank=True)
    homoclave_inspeccion = models.CharField(max_length=100, blank=True)
    descripcion_inspeccion = models.TextField(blank=True)
    
    # ========== MARCO REGULATORIO ==========
    fundamentos_juridicos = models.TextField(blank=True)
    marco_regulatorio = models.JSONField(default=list, blank=True)
    
    # ========== ESTADÍSTICAS ==========
    frecuencia_anual = models.PositiveIntegerField(null=True, blank=True)
    resoluciones_favorables = models.PositiveIntegerField(default=0)
    resoluciones_negativas = models.PositiveIntegerField(default=0)
    tipo_ficta = models.CharField(max_length=50, blank=True)
    fecha_corte = models.DateField(null=True, blank=True)
    fecha_modificacion = models.DateField(null=True, blank=True)
    
    # ========== SECTOR ECONÓMICO ==========
    sector = models.CharField(max_length=200, blank=True)
    sub_sector = models.CharField(max_length=200, blank=True)
    
    # ========== PALABRAS CLAVE ==========
    palabras_clave = models.TextField(blank=True)
    
    # ========== REGLAS DE NEGOCIO ==========
    reglas_asignacion = models.JSONField(default=dict, blank=True)
    
    # ========== METADATOS ==========
    activo = models.BooleanField(default=True)
    fecha_actualizacion = models.DateField(auto_now=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Trámite"
        verbose_name_plural = "Trámites"
        indexes = [
            models.Index(fields=['nivel_gobierno', 'entidad']),
            models.Index(fields=['tipo_tramite']),
            models.Index(fields=['activo']),
            # Nuevos índices para optimizar consultas
            models.Index(fields=['tamano_empresa']),
            models.Index(fields=['etapa_empresa']),
            models.Index(fields=['es_obligatorio_general']),
        ]
    
    def __str__(self):
        return f"{self.homoclave} - {self.nombre}"
    
    def get_palabras_clave_lista(self):
        if self.palabras_clave:
            return [p.strip().lower() for p in self.palabras_clave.split('|')]
        return []
    
    @property
    def tasa_exito(self):
        total = self.resoluciones_favorables + self.resoluciones_negativas
        if total == 0:
            return None
        return (self.resoluciones_favorables / total) * 100
    
    # ============================================================
    # NUEVOS MÉTODOS PARA VERIFICAR REGLAS
    # ============================================================
    
    def aplica_por_empleados(self, num_empleados):
        """Verifica si el trámite aplica según número de empleados"""
        return self.requiere_empleados and num_empleados > 0
    
    def aplica_por_obra_nueva(self, es_obra_nueva):
        """Verifica si el trámite aplica por obra nueva"""
        return self.requiere_obra_nueva and es_obra_nueva
    
    def aplica_por_venta_alcohol(self, tipo_venta):
        """Verifica si el trámite aplica por venta de alcohol"""
        return self.requiere_venta_alcohol and tipo_venta != 'ninguno'
    
    def aplica_por_impacto_ambiental(self, tiene_impacto):
        """Verifica si el trámite aplica por impacto ambiental"""
        return self.requiere_impacto_ambiental and tiene_impacto
    
    def aplica_por_zona_federal(self, es_zona_federal):
        """Verifica si el trámite aplica por zona federal"""
        return self.requiere_zona_federal and es_zona_federal
    
    def aplica_por_zona_arqueologica(self, es_zona_arqueologica):
        """Verifica si el trámite aplica por zona arqueológica"""
        return self.requiere_zona_arqueologica and es_zona_arqueologica
    
    def aplica_por_anuncios(self, requiere_anuncios):
        """Verifica si el trámite aplica por anuncios"""
        return self.requiere_anuncios and requiere_anuncios != 'ninguno'
    
    def aplica_por_sector(self, sector):
        """Verifica si el trámite aplica por sector"""
        if not self.sectores_aplicables:
            return True
        return sector in self.sectores_aplicables
    
    def aplica_por_giro(self, giro):
        """Verifica si el trámite aplica por giro"""
        if not self.giros_especificos:
            return True
        return giro in self.giros_especificos


# ========== MODELO PARA PERFIL DEL INVERSIONISTA ==========

class PerfilInversionista(models.Model):
    """Perfil del inversionista para matching automático"""
    
    # ========== USAR LOS CHOICES DEFINIDOS EN Tramite ==========
    SECTORES = Tramite.SECTORES
    TAMANO_EMPRESA = Tramite.TAMANO_EMPRESA
    ETAPA = Tramite.ETAPA
    
    # Datos básicos
    nombre = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    telefono = models.CharField(max_length=20, blank=True)
    
    # Perfil de negocio
    tipo_persona = models.CharField(max_length=20, choices=[
        ('fisica', 'Persona Física'),
        ('moral', 'Persona Moral'),
    ])
    
    giro_negocio = models.CharField(max_length=200)
    sector = models.CharField(max_length=50, choices=SECTORES)
    tamano_empresa = models.CharField(max_length=20, choices=TAMANO_EMPRESA)
    etapa_negocio = models.CharField(max_length=50, choices=ETAPA)
    
    # Ubicación
    entidad = models.CharField(max_length=100)
    municipio = models.CharField(max_length=100, blank=True)
    
    # Detalles específicos (respuestas del formulario)
    respuestas_formulario = models.JSONField(default=dict)

    formulario_id = models.IntegerField(null=True, blank=True, help_text="ID del formulario completado")
    
    # Tramites asignados
    tramites_asignados = models.ManyToManyField(Tramite, through='AsignacionTramite', related_name='inversionistas')
    
    # Fechas
    fecha_registro = models.DateTimeField(auto_now_add=True)
    ultimo_match = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.nombre} - {self.giro_negocio}"


class AsignacionTramite(models.Model):
    """Registro de asignación de trámites a inversionistas"""
    
    inversionista = models.ForeignKey(PerfilInversionista, on_delete=models.CASCADE)
    tramite = models.ForeignKey(Tramite, on_delete=models.CASCADE)
    
    ESTADO = [
        ('pendiente', 'Pendiente'),
        ('en_proceso', 'En proceso'),
        ('completado', 'Completado'),
        ('no_requerido', 'No requerido'),
    ]
    estado = models.CharField(max_length=20, choices=ESTADO, default='pendiente')
    
    fecha_asignacion = models.DateTimeField(auto_now_add=True)
    fecha_inicio = models.DateTimeField(null=True, blank=True)
    fecha_completado = models.DateTimeField(null=True, blank=True)
    
    notas = models.TextField(blank=True)
    prioridad = models.IntegerField(default=1, help_text="1=Alta, 2=Media, 3=Baja")
    
    # ========== NUEVO: Puntaje de relevancia ==========
    puntaje_relevancia = models.IntegerField(
        default=0, 
        help_text="Puntaje calculado por el motor de recomendación (0-100)"
    )
    
    # ========== NUEVO: Razones de asignación ==========
    razones_asignacion = models.JSONField(
        default=dict, 
        blank=True,
        help_text="JSON con las razones por las que se asignó este trámite"
    )
    
    class Meta:
        unique_together = ['inversionista', 'tramite']
        ordering = ['prioridad', '-puntaje_relevancia', 'fecha_asignacion']
        indexes = [
            models.Index(fields=['estado', 'prioridad']),
            models.Index(fields=['puntaje_relevancia']),
        ]
    
    def __str__(self):
        return f"{self.inversionista} - {self.tramite} ({self.estado})"
    

class Rubro(models.Model):
    """Modelo para categorizar trámites por rubro o sector económico"""
    
    nombre = models.CharField(max_length=200, unique=True)
    descripcion = models.TextField(blank=True)
    sector = models.CharField(max_length=50, blank=True, help_text="Sector económico relacionado")
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Rubro"
        verbose_name_plural = "Rubros"
        ordering = ['nombre']
    
    def __str__(self):
        return self.nombre
    
    @property
    def total_tramites(self):
        """Cantidad de trámites asociados a este rubro"""
        return self.tramite_set.count()