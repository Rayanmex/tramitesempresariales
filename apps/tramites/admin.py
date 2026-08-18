# apps/tramites/admin.py

from django.contrib import admin
from .models import Tramite, PerfilInversionista, AsignacionTramite, Rubro

@admin.register(Tramite)
class TramiteAdmin(admin.ModelAdmin):
    list_display = [
        'homoclave', 
        'nombre', 
        'tipo_tramite', 
        'nivel_gobierno', 
        'sector',          # ✅ ANTES: sector_economico
        'municipio',
        'activo'
    ]
    
    list_filter = [
        'tipo_tramite', 
        'nivel_gobierno', 
        'sector',          # ✅ ANTES: sector_economico
        'municipio',
        'activo', 
        'tiene_costo',
        'es_en_linea',
    ]
    
    search_fields = [
        'homoclave', 
        'nombre', 
        'descripcion', 
        'dependencia',
        'unidad_administrativa',
        'municipio',
        'palabras_clave',
    ]
    
    list_editable = ['activo']
    list_per_page = 20
    
    fieldsets = (
        ('Identificación Básica', {
            'fields': ('homoclave', 'nombre', 'descripcion', 'descripcion_ciudadana')
        }),
        ('Clasificación Gubernamental', {
            'fields': ('nivel_gobierno', 'entidad', 'municipio', 'dependencia', 
                      'unidad_administrativa', 'siglas_dependencia', 'tipo_sujeto')
        }),
        ('Tipo y Sector', {
            'fields': ('tipo_tramite', 'sector', 'etapa_empresa', 'tipo_persona'),  # ✅ ANTES: sector_economico, etapa_requerida
        }),
        ('Perfil del Inversionista (Matching)', {
            'fields': ('quien_solicita', 'palabras_clave', 'reglas_asignacion'),  # ✅ ANTES: aplica_persona_fisica, aplica_persona_moral
            'classes': ('collapse',)
        }),
        ('Costos y Tiempos', {
            'fields': ('tiene_costo', 'costo_promedio', 'moneda', 'descripcion_costo',
                      'monto_fijo', 'rango_monto_inicial', 'rango_monto_final',
                      'metodo_calculo_monto', 'momento_pago',
                      'pago_oficinas', 'pago_banco', 'pago_en_linea', 'pago_tiendas',
                      'tiempo_promedio_resolucion', 'vigencia', 'plazo_maximo', 
                      'plazo_prevencion', 'plazo_para_prevenir')
        }),
        ('Canales y Digitalización', {
            'fields': ('canales_atencion', 'es_en_linea', 'url_tramite', 'es_presencial', 
                      'lugar_atencion', 'horario_atencion', 'porcentaje_digital',
                      'permite_agendar_cita', 'agendar_cita_en_linea',
                      'descarga_formatos', 'llenar_en_linea', 'enviar_formatos',
                      'existe_app', 'existe_web', 'completamente_en_linea',
                      'cargar_documentos', 'dar_seguimiento_linea', 'enviar_recibir_info',
                      'resolucion_internet', 'firma_electronica',
                      'notificaciones_linea', 'notificaciones_plazo_prevencion',
                      'notificaciones_plazo_respuesta', 'resolucion_inmediata',
                      'formatos_url', 'proceso_url', 'tabulador_url', 'liga_descarga')
        }),
        ('Requisitos', {
            'fields': ('num_requisitos', 'requisitos_documentacion', 'requisitos_texto', 'num_formatos'),
            'classes': ('collapse',)
        }),
        ('Inspecciones', {
            'fields': ('requiere_inspeccion', 'objetivo_inspeccion',
                      'homoclave_inspeccion', 'descripcion_inspeccion'),
            'classes': ('collapse',)
        }),
        ('Marco Regulatorio', {
            'fields': ('fundamentos_juridicos', 'marco_regulatorio'),
            'classes': ('collapse',)
        }),
        ('Estadísticas', {
            'fields': ('frecuencia_anual', 'resoluciones_favorables', 'resoluciones_negativas',
                      'tipo_ficta', 'fecha_corte', 'fecha_modificacion'),
            'classes': ('collapse',)
        }),
        ('Estado y Auditoría', {
            'fields': ('activo', 'fecha_actualizacion', 'fecha_registro'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('fecha_registro', 'fecha_actualizacion')


@admin.register(PerfilInversionista)
class PerfilInversionistaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'email', 'giro_negocio', 'sector', 'tamano_empresa', 'etapa_negocio']
    list_filter = ['sector', 'etapa_negocio', 'tamano_empresa', 'tipo_persona']
    search_fields = ['nombre', 'email', 'giro_negocio', 'telefono']
    readonly_fields = ['fecha_registro', 'ultimo_match']
    
    fieldsets = (
        ('Datos Personales', {
            'fields': ('nombre', 'email', 'telefono', 'tipo_persona')
        }),
        ('Perfil del Negocio', {
            'fields': ('giro_negocio', 'sector', 'tamano_empresa', 'etapa_negocio')
        }),
        ('Ubicación', {
            'fields': ('entidad', 'municipio')
        }),
        ('Respuestas del Formulario', {
            'fields': ('respuestas_formulario',),
            'classes': ('collapse',)
        }),
        ('Auditoría', {
            'fields': ('fecha_registro', 'ultimo_match'),
            'classes': ('collapse',)
        }),
    )


class AsignacionTramiteInline(admin.TabularInline):
    """Inline para ver asignaciones desde el perfil del inversionista"""
    model = AsignacionTramite
    extra = 0
    fields = ['tramite', 'estado', 'prioridad', 'fecha_asignacion']
    readonly_fields = ['fecha_asignacion']
    can_delete = False
    show_change_link = True


# Agregar el inline al admin de PerfilInversionista
PerfilInversionistaAdmin.inlines = [AsignacionTramiteInline]


@admin.register(AsignacionTramite)
class AsignacionTramiteAdmin(admin.ModelAdmin):
    list_display = ['inversionista', 'tramite', 'estado', 'prioridad', 'fecha_asignacion']
    list_filter = ['estado', 'prioridad', 'fecha_asignacion']
    search_fields = ['inversionista__nombre', 'inversionista__email', 'tramite__nombre']
    readonly_fields = ['fecha_asignacion']
    list_editable = ['estado', 'prioridad']
    
    fieldsets = (
        ('Asignación', {
            'fields': ('inversionista', 'tramite')
        }),
        ('Estado', {
            'fields': ('estado', 'prioridad', 'notas')
        }),
        ('Fechas', {
            'fields': ('fecha_asignacion', 'fecha_inicio', 'fecha_completado')
        }),
    )
    
    autocomplete_fields = ['inversionista', 'tramite']