from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.core.validators import MaxValueValidator, MinValueValidator

class Etapa(models.Model):
    """Etapas del emprendedor (1, 2, 3)"""
    nombre = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True)
    descripcion = models.TextField()
    icono = models.CharField(max_length=50, help_text="Clase de Font Awesome", default='fa-rocket')
    orden = models.PositiveIntegerField(default=0)
    color = models.CharField(max_length=20, default="#991547")
    active = models.BooleanField(default=True)
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.nombre
    
    class Meta:
        ordering = ['orden']
        verbose_name = 'Etapa'
        verbose_name_plural = 'Etapas'

class Tramite(models.Model):
    """Catálogo de trámites"""
    NIVEL_CHOICES = [
        ('FEDERAL', 'Federal'),
        ('ESTATAL', 'Estatal'),
        ('MUNICIPAL', 'Municipal'),
    ]
    
    TIPO_CHOICES = [
        ('OBLIGATORIO', 'Obligatorio'),
        ('RECOMENDADO', 'Recomendado'),
        ('OPCIONAL', 'Opcional'),
    ]

    TAMANO_EMPRESA = [
        ('micro', 'Microempresa (1-10 empleados)'),
        ('pequena', 'Pequeña empresa (11-50 empleados)'),
        ('mediana', 'Mediana empresa (51-250 empleados)'),
        ('grande', 'Gran empresa (251+ empleados)'),
        ('cualquier', 'Cualquier tamaño'),
    ]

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
    
    tamano_empresa = models.CharField(
        max_length=20, 
        choices=TAMANO_EMPRESA, 
        default='cualquier',
        help_text="Tamaño de empresa al que aplica este trámite"
    )
    
    etapa = models.ForeignKey(Etapa, on_delete=models.CASCADE, related_name='tramites')
    nombre = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    descripcion = models.TextField()
    dependencia = models.CharField(max_length=200)
    nivel = models.CharField(max_length=20, choices=NIVEL_CHOICES, default='ESTATAL')
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='OBLIGATORIO')
    requisitos = models.TextField(blank=True, help_text="Lista de requisitos (separados por saltos de línea)")
    costo = models.CharField(max_length=100, blank=True, help_text="Costo estimado o 'Gratuito'")
    tiempo_resolucion = models.CharField(max_length=100, blank=True, help_text="Tiempo estimado")
    fundamento_legal = models.TextField(blank=True)
    url_guia = models.URLField(blank=True, help_text="Enlace a guía o información")
    url_tramite = models.URLField(blank=True, help_text="Enlace para realizar el trámite")
    telefono = models.CharField(max_length=50, blank=True)
    direccion = models.TextField(blank=True)
    icono = models.CharField(max_length=50, default='fa-file-alt')
    orden = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)

    # ========== CAMPOS PARA PESOS DINÁMICOS ==========
    peso_micro = models.PositiveIntegerField(default=0, help_text="Peso para microempresas (0-100)")
    peso_pequena = models.PositiveIntegerField(default=0, help_text="Peso para pequeñas empresas (0-100)")
    peso_mediana = models.PositiveIntegerField(default=0, help_text="Peso para medianas empresas (0-100)")
    peso_grande = models.PositiveIntegerField(default=0, help_text="Peso para grandes empresas (0-100)")
    
    peso_basico = models.PositiveIntegerField(default=0, help_text="Peso para trámites básicos (0-100)")
    peso_medio = models.PositiveIntegerField(default=0, help_text="Peso para trámites medios (0-100)")
    peso_alto = models.PositiveIntegerField(default=0, help_text="Peso para trámites altos (0-100)")
    peso_muy_alto = models.PositiveIntegerField(default=0, help_text="Peso para trámites muy altos (0-100)")
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.nombre
    
    class Meta:
        ordering = ['etapa', 'orden']
        verbose_name = 'Trámite'
        verbose_name_plural = 'Trámites'

class ProgresoUsuario(models.Model):
    """Seguimiento del usuario en cada trámite"""
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente'),
        ('INICIADO', 'Iniciado'),
        ('COMPLETADO', 'Completado'),
    ]
    
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    tramite = models.ForeignKey(Tramite, on_delete=models.CASCADE)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='PENDIENTE')
    fecha_inicio = models.DateTimeField(null=True, blank=True)
    fecha_completado = models.DateTimeField(null=True, blank=True)
    notas = models.TextField(blank=True)
    documentos = models.FileField(upload_to='tramites_progreso/', null=True, blank=True)
    
    class Meta:
        unique_together = ('usuario', 'tramite')
        verbose_name = 'Progreso'
        verbose_name_plural = 'Progresos'
    
    def __str__(self):
        return f"{self.usuario.username} - {self.tramite.nombre}: {self.estado}"


class FormularioEmprendedor(models.Model):
    """Modelo para almacenar todas las respuestas del formulario"""
    
    # ============================================================
    # CHOICES GLOBALES
    # ============================================================
    SI_NO_CHOICES = [
        ('', 'Selecciona una opción'),
        ('si', 'Sí'),
        ('no', 'No'),
    ]
    
    TIPO_OPERACION_CHOICES = [
        ('empresa', 'Como empresa (separar responsabilidades)'),
        ('persona', 'Como persona (a tu nombre)'),
    ]
    
    CONSTITUCION_CHOICES = [
        ('', 'Selecciona una opción'),
        ('ya_constituida', 'Ya estoy constituida'),
        ('me_quiero_constituir', 'Me quiero constituir'),
    ]
    
    TIPO_EMPRESA_CHOICES = [
        ('', 'Selecciona un tipo de empresa'),
        ('sas', 'Sociedad por Acciones Simplificadas'),
        ('snc', 'Sociedad en nombre colectivo'),
        ('scs', 'Sociedad en comandita simple'),
        ('srl', 'Sociedad de responsabilidad limitada'),
        ('sa', 'Sociedad anónima'),
        ('sca', 'Sociedad en comandita por acciones'),
        ('cooperativa', 'Sociedad cooperativa'),
    ]
    
    TIPO_PERSONA_CHOICES = [
        ('', 'Selecciona un tipo de persona'),
        ('fisica', 'Persona Física'),
        ('moral', 'Persona Moral'),
    ]
    
    TAMANO_EMPRESA_CHOICES = [
        ('', 'Selecciona el tamaño'),
        ('micro', 'Microempresa (1-10 empleados)'),
        ('pequena', 'Pequeña empresa (11-50 empleados)'),
        ('mediana', 'Mediana empresa (51-250 empleados)'),
        ('grande', 'Gran empresa (251+ empleados)'),
    ]
    
    MODIFICACIONES_CHOICES = [
        ('', 'Selecciona el tipo de modificación'),
        ('menores', 'Modificaciones menores'),
        ('mayores', 'Modificaciones mayores'),
    ]
    
    TIPO_VENTA_ALCOHOL_CHOICES = [
        ('', 'Selecciona una opción'),
        ('envase_cerrado', 'Envase cerrado, sin consumo en el lugar'),
        ('envase_abierto_alimentos', 'Envase abierto con alimentos'),
        ('envase_abierto_sin_alimentos', 'Envase abierto sin alimentos'),
    ]
    
    TIPO_ANUNCIO_TEMPORAL_CHOICES = [
        ('', 'Selecciona una opción'),
        ('temporal', 'Temporal'),
        ('permanente', 'Permanente'),
    ]
    
    # ============================================================
    # RELACIONES
    # ============================================================
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='formulario_emprendedor')
    
    # ============================================================
    # BLOQUE 1: DATOS GENERALES (Paso 1)
    # ============================================================
    nombre_proyecto = models.CharField(max_length=200, blank=True)
    municipio = models.CharField(max_length=100, blank=True)
    sector = models.CharField(max_length=100, blank=True)
    giro = models.CharField(max_length=50, blank=True)
    
    # ============================================================
    # BLOQUE 2: INFORMACIÓN DE LA EMPRESA (Paso 2)
    # ============================================================
    tipo_operacion = models.CharField(
        max_length=20, 
        choices=TIPO_OPERACION_CHOICES, 
        blank=False,
        default=''
    )
    
    constitucion = models.CharField(
        max_length=20, 
        choices=CONSTITUCION_CHOICES, 
        blank=True
    )
    
    tipo_empresa = models.CharField(
        max_length=50, 
        choices=TIPO_EMPRESA_CHOICES, 
        blank=True
    )
    
    tamano_empresa = models.CharField(
        max_length=20, 
        choices=TAMANO_EMPRESA_CHOICES, 
        blank=True
    )
    
    inversion_extranjera = models.CharField(
        max_length=10, 
        choices=SI_NO_CHOICES, 
        blank=True
    )
    
    porcentaje_inversion_extranjera = models.PositiveIntegerField(
        null=True, 
        blank=True,
        default=0,
        validators=[MaxValueValidator(100), MinValueValidator(0)],
        help_text="Porcentaje de inversión extranjera (0-100)"
    )
    
    actividades_especificas = models.JSONField(default=list, blank=True)
    
    # ============================================================
    # BLOQUE 3: INFRAESTRUCTURA (Paso 3)
    # ============================================================
    tiene_espacio_fisico = models.CharField(
        max_length=10, 
        choices=SI_NO_CHOICES, 
        blank=True
    )

    horario_unico = models.CharField(
        max_length=10, 
        choices=SI_NO_CHOICES, 
        blank=True
    )
    
    # ✅ Horarios para todos los días
    horario_apertura = models.TimeField(
        null=True, 
        blank=True,
        help_text="Hora de apertura (ej: 09:00)"
    )
    horario_cierre = models.TimeField(
        null=True, 
        blank=True,
        help_text="Hora de cierre (ej: 18:00)"
    )

    # ✅ Horarios específicos por día (JSON)
    horarios_especificos = models.JSONField(
        default=dict, 
        blank=True,
        help_text="Horarios específicos por día de la semana"
    )
    
    # ✅ SOLO UN CAMPO superficie (eliminar duplicado)
    superficie = models.PositiveIntegerField(
        null=True, 
        blank=True,
        help_text="Superficie en metros cuadrados"
    )
    
    # ✅ SOLO UN CAMPO aforo (eliminar duplicado)
    aforo = models.PositiveIntegerField(
        null=True, 
        blank=True,
        help_text="Número máximo de personas"
    )
    
    requiere_construccion = models.CharField(
        max_length=10, 
        choices=SI_NO_CHOICES, 
        blank=True
    )
    requiere_remodelacion = models.CharField(
        max_length=10, 
        choices=SI_NO_CHOICES, 
        blank=True
    )
    modificaciones = models.CharField(
        max_length=20, 
        choices=MODIFICACIONES_CHOICES, 
        blank=True
    )



    # Campos para filtrado por espacio físico
    requiere_espacio_fisico = models.BooleanField(
        default=False,
        help_text="¿Este trámite requiere que el negocio tenga espacio físico?"
    )

    # Campos para filtrado por obra/construcción
    requiere_obra_nueva = models.BooleanField(
        default=False,
        help_text="¿Este trámite aplica solo si hay obra nueva?"
    )

    # Campo para orden de pasos
    paso_sugerido = models.IntegerField(
        null=True, 
        blank=True,
        help_text="Orden sugerido para la ruta del emprendedor (1=primero, 2=segundo, etc.)"
    )

    # Campo para grupo de trámites
    grupo_tramite = models.CharField(
        max_length=50,
        blank=True,
        choices=[
            ('licencia_funcionamiento', 'Licencia de Funcionamiento'),
            ('construccion', 'Construcción'),
            ('fiscal', 'Fiscal'),
            ('constitucion', 'Constitución'),
            ('laboral', 'Laboral'),
            ('ambiental', 'Ambiental'),
        ],
        default=''
    )
    
    # ============================================================
    # PREGUNTAS DEPENDIENTES DE CONSTRUCCIÓN (Paso 3 - Hijas)
    # ============================================================
    es_obra_nueva = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    licencia_uso_suelo = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    multiple_predios = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    desequilibrio_ecologico = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    opcion_ambiental = models.CharField(max_length=200, blank=True)
    zona_federal = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    zona_arqueologica = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    centro_historico = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    afecta_transito = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    afecta_social_urbano = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    requiere_poda_tala = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)

    # ============================================================
    # BLOQUE 4: OPERACIÓN Y PERSONAL (Paso 4)
    # ============================================================
    tiene_personal = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    num_empleados = models.PositiveIntegerField(
        null=True, 
        blank=True,
        help_text="Número de personas a tu cargo"
    )
    alta_imss = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    alta_fonacot = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    
    ya_operando = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    
    registro_estatal_contribuyentes = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    programa_proteccion_civil = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    
    venta_bebidas_alcoholicas = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    tipo_venta_alcohol = models.CharField(
        max_length=50, 
        choices=TIPO_VENTA_ALCOHOL_CHOICES, 
        blank=True
    )
    
    genera_residuos = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    residuos_alimentos = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    
    requiere_anuncios = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    tipo_anuncios = models.JSONField(default=list, blank=True)
    
    tipo_anuncio_temporal = models.CharField(
        max_length=20, 
        choices=TIPO_ANUNCIO_TEMPORAL_CHOICES, 
        blank=True
    )
    
    # ============================================================
    # BLOQUE 5: IMPACTO AMBIENTAL (Paso 5)
    # ============================================================
    genera_emisiones = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    co2_25000 = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    residuos_10ton = models.CharField(max_length=10, choices=SI_NO_CHOICES, blank=True)
    
    # ============================================================
    # METADATOS
    # ============================================================
    fecha_inicio = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    completado = models.BooleanField(default=False)
    paso_actual = models.PositiveIntegerField(default=1)
    
    # ============================================================
    # MÉTODOS
    # ============================================================
    def __str__(self):
        return f"{self.nombre_proyecto} - {self.usuario.email}"
    
    def get_horarios_display(self):
        """Retorna los horarios en formato legible"""
        if not self.horarios_especificos:
            return "No definido"
        
        dias = {
            'lunes': 'Lunes',
            'martes': 'Martes',
            'miercoles': 'Miércoles',
            'jueves': 'Jueves',
            'viernes': 'Viernes',
            'sabado': 'Sábado',
            'domingo': 'Domingo'
        }
        
        horario_texto = []
        for dia_key, dia_nombre in dias.items():
            if dia_key in self.horarios_especificos:
                h = self.horarios_especificos[dia_key]
                if h and h.get('apertura') and h.get('cierre'):
                    horario_texto.append(
                        f"{dia_nombre}: {h['apertura']} - {h['cierre']}"
                    )
                else:
                    horario_texto.append(f"{dia_nombre}: Cerrado")
        
        return ", ".join(horario_texto) if horario_texto else "No definido"
    
    def get_porcentaje_inversion_display(self):
        """Retorna el porcentaje de inversión extranjera en formato legible"""
        if self.inversion_extranjera == 'si':
            return f"{self.porcentaje_inversion_extranjera}%"
        return "Sin inversión extranjera"
    
    def get_resumen_respuestas(self):
        """Retorna un resumen de todas las respuestas del formulario"""
        return {
            'nombre_proyecto': self.nombre_proyecto,
            'municipio': self.municipio,
            'sector': self.sector,
            'giro': self.giro,
            'tipo_operacion': self.get_tipo_operacion_display(),
            'constitucion': self.get_constitucion_display(),
            'tipo_empresa': self.get_tipo_empresa_display(),
            'tamano_empresa': self.get_tamano_empresa_display(),
            'inversion_extranjera': self.get_porcentaje_inversion_display(),
            'tiene_espacio_fisico': self.get_tiene_espacio_fisico_display(),
            'horario_unico': self.get_horario_unico_display(),
            'horarios': self.get_horarios_display(),
            'superficie': f"{self.superficie} m²" if self.superficie else "No especificado",
            'aforo': f"{self.aforo} personas" if self.aforo else "No especificado",
            'requiere_construccion': self.get_requiere_construccion_display(),
            'tiene_personal': self.get_tiene_personal_display(),
            'num_empleados': self.num_empleados or 0,
            'ya_operando': self.get_ya_operando_display(),
            'venta_bebidas_alcoholicas': self.get_venta_bebidas_alcoholicas_display(),
            'genera_residuos': self.get_genera_residuos_display(),
            'requiere_anuncios': self.get_requiere_anuncios_display(),
            'genera_emisiones': self.get_genera_emisiones_display(),
        }
    
    class Meta:
        verbose_name = 'Formulario del Emprendedor'
        verbose_name_plural = 'Formularios de Emprendedores'
        ordering = ['-fecha_inicio']