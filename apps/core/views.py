from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Count, Sum, Q
from django.utils import timezone
from datetime import timedelta

# ⬇️ Importa tus decoradores personalizados ⬇️
from .decorators import (
    admin_required, 
    empresario_required, 
    superadmin_required,
    staff_member_required_custom
)

from apps.tramites.models import Tramite, PerfilInversionista, AsignacionTramite
from apps.core.models import PerfilUsuario
from apps.citas.models import Cita

# Formularios
from .forms import PerfilEmpresarialForm, TramiteRecomendacionForm, RegistroEmpresarioForm, LoginForm

# Recomendaciones
from .recommendations import MotorRecomendaciones


# ============================================
# DASHBOARD ADMINISTRATIVO
# ============================================

@login_required
@staff_member_required_custom
def dashboard_admin(request):
    """Panel principal del dashboard administrativo - Solo para administradores"""
    
    total_tramites = Tramite.objects.filter(activo=True).count()
    total_empresarios = PerfilInversionista.objects.count()
    total_asignaciones = AsignacionTramite.objects.count()
    total_usuarios = PerfilUsuario.objects.count()
    
    total_citas = Cita.objects.count()
    citas_recientes = Cita.objects.filter(
        fecha__gte=timezone.now().date() - timedelta(days=30)
    ).order_by('-fecha', '-hora')[:15]
    
    tramites_por_tipo = Tramite.objects.filter(activo=True).values('tipo_tramite').annotate(
        total=Count('id')
    ).order_by('-total')
    
    fecha_limite = timezone.now() - timedelta(days=7)
    empresarios_recientes = PerfilInversionista.objects.filter(
        fecha_registro__gte=fecha_limite
    ).order_by('-fecha_registro')[:10]
    
    tramites_populares = AsignacionTramite.objects.values(
        'tramite__nombre'
    ).annotate(
        total=Count('id')
    ).order_by('-total')[:5]
    
    context = {
        'total_tramites': total_tramites,
        'total_empresarios': total_empresarios,
        'total_asignaciones': total_asignaciones,
        'total_usuarios': total_usuarios,
        'total_citas': total_citas,
        'citas_recientes': citas_recientes,
        'tramites_por_tipo': tramites_por_tipo,
        'empresarios_recientes': empresarios_recientes,
        'tramites_populares': tramites_populares,
    }
    
    return render(request, 'dashboard/admin/dashboard.html', context)


@login_required
@staff_member_required_custom
def dashboard_tramites(request):
    """Lista de trámites para administrar con búsqueda, filtros y municipio"""
    
    tramites = Tramite.objects.filter(activo=True).order_by('-fecha_registro')
    
    search = request.GET.get('search', '')
    if search:
        tramites = tramites.filter(
            Q(nombre__icontains=search) |
            Q(homoclave__icontains=search) |
            Q(dependencia__icontains=search) |
            Q(municipio__icontains=search)
        )
    
    tipo = request.GET.get('tipo', '')
    if tipo:
        tramites = tramites.filter(tipo_tramite=tipo)
    
    nivel = request.GET.get('nivel', '')
    if nivel:
        tramites = tramites.filter(nivel_gobierno=nivel)
    
    municipio = request.GET.get('municipio', '')
    if municipio:
        tramites = tramites.filter(municipio__icontains=municipio)
    
    estado = request.GET.get('estado', '')
    if estado == 'activo':
        tramites = tramites.filter(activo=True)
    elif estado == 'inactivo':
        tramites = tramites.filter(activo=False)
    
    from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
    
    paginator = Paginator(tramites, 25)
    page_number = request.GET.get('page', 1)
    
    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)
    
    municipios_lista = Tramite.objects.filter(
        nivel_gobierno='municipal'
    ).values_list('municipio', flat=True).distinct().exclude(municipio='')
    municipios_lista = sorted([m for m in municipios_lista if m])
    
    context = {
        'tramites': page_obj,
        'page_obj': page_obj,
        'total': tramites.count(),
        'search': search,
        'tipo_selected': tipo,
        'nivel_selected': nivel,
        'municipio_selected': municipio,
        'estado_selected': estado,
        'tipos': Tramite.TIPO_TRAMITE,
        'niveles': Tramite.NIVEL_GOBIERNO,
        'municipios_lista': municipios_lista,
        'total_tramites': Tramite.objects.filter(activo=True).count(),
    }
    return render(request, 'dashboard/admin/tramites_list.html', context)


@login_required
@staff_member_required_custom
def dashboard_editar_tramite(request, tramite_id):
    """Editar un trámite existente - Versión completa"""
    tramite = get_object_or_404(Tramite, id=tramite_id)
    
    if request.method == 'POST':
        try:
            # ========== IDENTIFICACIÓN BÁSICA ==========
            tramite.homoclave = request.POST.get('homoclave', '')
            tramite.nombre = request.POST.get('nombre', '')
            tramite.descripcion = request.POST.get('descripcion', '')
            tramite.descripcion_ciudadana = request.POST.get('descripcion_ciudadana', '')
            
            # ========== CLASIFICACIÓN JERÁRQUICA ==========
            tramite.nivel_gobierno = request.POST.get('nivel_gobierno', 'estatal')
            tramite.municipio = request.POST.get('municipio', '')
            tramite.entidad = request.POST.get('entidad', 'Tabasco')
            tramite.dependencia = request.POST.get('dependencia', '')
            tramite.unidad_administrativa = request.POST.get('unidad_administrativa', '')
            tramite.siglas_dependencia = request.POST.get('siglas_dependencia', '')
            tramite.tipo_sujeto = request.POST.get('tipo_sujeto', 'estatal')
            
            # ========== CONTACTO ==========
            tramite.telefono = request.POST.get('telefono', '')
            tramite.direccion = request.POST.get('direccion', '')
            
            # ========== TIPO Y SECTOR ==========
            tramite.tipo_tramite = request.POST.get('tipo_tramite', 'otros')
            tramite.tipo_persona = request.POST.get('tipo_persona', 'ambos')
            tramite.quien_solicita = request.POST.get('quien_solicita', '')
            tramite.etapa_empresa = request.POST.get('etapa_empresa', 'cualquier')
            tramite.sector = request.POST.get('sector', '')
            tramite.sub_sector = request.POST.get('sub_sector', '')
            
            # ========== RECURSOS ONLINE ==========
            tramite.url_tramite = request.POST.get('url_tramite', '')
            tramite.formatos_url = request.POST.get('formatos_url', '')
            tramite.proceso_url = request.POST.get('proceso_url', '')
            tramite.tabulador_url = request.POST.get('tabulador_url', '')
            tramite.liga_descarga = request.POST.get('liga_descarga', '')
            
            # ========== COSTOS ==========
            tramite.tiene_costo = request.POST.get('tiene_costo') == 'on'
            costo_promedio = request.POST.get('costo_promedio', '')
            tramite.costo_promedio = float(costo_promedio) if costo_promedio else None
            tramite.moneda = request.POST.get('moneda', 'MXN')
            tramite.descripcion_costo = request.POST.get('descripcion_costo', '')
            tramite.monto_fijo = request.POST.get('monto_fijo') == '1'
            
            # ========== CANALES Y DIGITALIZACIÓN ==========
            tramite.canales_atencion = request.POST.get('canales_atencion', '')
            tramite.lugar_atencion = request.POST.get('lugar_atencion', '')
            tramite.horario_atencion = request.POST.get('horario_atencion', '')
            tramite.porcentaje_digital = int(request.POST.get('porcentaje_digital', 0))
            
            # Capacidades digitales
            tramite.es_en_linea = request.POST.get('es_en_linea') == 'on'
            tramite.es_presencial = request.POST.get('es_presencial') == 'on'
            tramite.permite_agendar_cita = request.POST.get('permite_agendar_cita') == 'on'
            tramite.agendar_cita_en_linea = request.POST.get('agendar_cita_en_linea') == 'on'
            tramite.descarga_formatos = request.POST.get('descarga_formatos') == 'on'
            tramite.llenar_en_linea = request.POST.get('llenar_en_linea') == 'on'
            tramite.enviar_formatos = request.POST.get('enviar_formatos') == 'on'
            tramite.existe_app = request.POST.get('existe_app') == 'on'
            tramite.existe_web = request.POST.get('existe_web') == 'on'
            tramite.completamente_en_linea = request.POST.get('completamente_en_linea') == 'on'
            tramite.cargar_documentos = request.POST.get('cargar_documentos') == 'on'
            tramite.dar_seguimiento_linea = request.POST.get('dar_seguimiento_linea') == 'on'
            tramite.enviar_recibir_info = request.POST.get('enviar_recibir_info') == 'on'
            tramite.resolucion_internet = request.POST.get('resolucion_internet') == 'on'
            tramite.firma_electronica = request.POST.get('firma_electronica') == 'on'
            tramite.notificaciones_linea = request.POST.get('notificaciones_linea') == 'on'
            tramite.notificaciones_plazo_prevencion = request.POST.get('notificaciones_plazo_prevencion') == 'on'
            tramite.notificaciones_plazo_respuesta = request.POST.get('notificaciones_plazo_respuesta') == 'on'
            tramite.resolucion_inmediata = request.POST.get('resolucion_inmediata') == 'on'
            
            # ========== REQUISITOS ==========
            tramite.requisitos_texto = request.POST.get('requisitos_texto', '')
            tramite.num_requisitos = int(request.POST.get('num_requisitos', 0))
            tramite.num_formatos = int(request.POST.get('num_formatos', 0))
            
            # ========== INSPECCIONES ==========
            tramite.requiere_inspeccion = request.POST.get('requiere_inspeccion') == 'on'
            tramite.homoclave_inspeccion = request.POST.get('homoclave_inspeccion', '')
            tramite.objetivo_inspeccion = request.POST.get('objetivo_inspeccion', '')
            tramite.descripcion_inspeccion = request.POST.get('descripcion_inspeccion', '')
            
            # ========== MARCO REGULATORIO ==========
            tramite.fundamentos_juridicos = request.POST.get('fundamentos_juridicos', '')
            # tramite.marco_regulatorio = request.POST.get('marco_regulatorio', '[]')  # JSON
            
            # ========== ESTADÍSTICAS ==========
            tramite.frecuencia_anual = request.POST.get('frecuencia_anual', None)
            if tramite.frecuencia_anual:
                tramite.frecuencia_anual = int(tramite.frecuencia_anual)
            tramite.resoluciones_favorables = int(request.POST.get('resoluciones_favorables', 0))
            tramite.resoluciones_negativas = int(request.POST.get('resoluciones_negativas', 0))
            tramite.tipo_ficta = request.POST.get('tipo_ficta', '')
            tramite.fecha_corte = request.POST.get('fecha_corte', None)
            tramite.fecha_modificacion = request.POST.get('fecha_modificacion', None)
            
            # ========== CONFIGURACIÓN ==========
            tramite.palabras_clave = request.POST.get('palabras_clave', '')
            tramite.activo = request.POST.get('activo') == 'on'
            tramite.es_obligatorio_general = request.POST.get('es_obligatorio_general') == 'on'
            
            # ========== GUARDAR ==========
            tramite.save()
            
            messages.success(request, f'✅ Trámite "{tramite.nombre}" actualizado correctamente')
            return redirect('dashboard_tramites')
            
        except Exception as e:
            messages.error(request, f'❌ Error al actualizar el trámite: {str(e)}')
            import traceback
            traceback.print_exc()
    
    context = {
        'tramite': tramite,
    }
    return render(request, 'dashboard/admin/tramite_form.html', context)



@login_required
@staff_member_required_custom
def dashboard_crear_tramite(request):
    """Crear un nuevo trámite - Versión completa"""
    if request.method == 'POST':
        try:
            tramite = Tramite()
            
            # ========== IDENTIFICACIÓN BÁSICA ==========
            tramite.homoclave = request.POST.get('homoclave', '')
            tramite.nombre = request.POST.get('nombre', '')
            tramite.descripcion = request.POST.get('descripcion', '')
            tramite.descripcion_ciudadana = request.POST.get('descripcion_ciudadana', '')
            
            # ========== CLASIFICACIÓN JERÁRQUICA ==========
            tramite.nivel_gobierno = request.POST.get('nivel_gobierno', 'estatal')
            tramite.municipio = request.POST.get('municipio', '')
            tramite.entidad = request.POST.get('entidad', 'Tabasco')
            tramite.dependencia = request.POST.get('dependencia', '')
            tramite.unidad_administrativa = request.POST.get('unidad_administrativa', '')
            tramite.siglas_dependencia = request.POST.get('siglas_dependencia', '')
            tramite.tipo_sujeto = request.POST.get('tipo_sujeto', 'estatal')
            
            # ========== CONTACTO ==========
            tramite.telefono = request.POST.get('telefono', '')
            tramite.direccion = request.POST.get('direccion', '')
            
            # ========== TIPO Y SECTOR ==========
            tramite.tipo_tramite = request.POST.get('tipo_tramite', 'otros')
            tramite.tipo_persona = request.POST.get('tipo_persona', 'ambos')
            tramite.quien_solicita = request.POST.get('quien_solicita', '')
            tramite.etapa_empresa = request.POST.get('etapa_empresa', 'cualquier')
            tramite.sector = request.POST.get('sector', '')
            tramite.sub_sector = request.POST.get('sub_sector', '')
            
            # ========== RECURSOS ONLINE ==========
            tramite.url_tramite = request.POST.get('url_tramite', '')
            tramite.formatos_url = request.POST.get('formatos_url', '')
            tramite.proceso_url = request.POST.get('proceso_url', '')
            tramite.tabulador_url = request.POST.get('tabulador_url', '')
            tramite.liga_descarga = request.POST.get('liga_descarga', '')
            
            # ========== COSTOS ==========
            tramite.tiene_costo = request.POST.get('tiene_costo') == 'on'
            costo_promedio = request.POST.get('costo_promedio', '')
            tramite.costo_promedio = float(costo_promedio) if costo_promedio else None
            tramite.moneda = request.POST.get('moneda', 'MXN')
            tramite.descripcion_costo = request.POST.get('descripcion_costo', '')
            tramite.monto_fijo = request.POST.get('monto_fijo') == '1'
            
            # ========== CANALES Y DIGITALIZACIÓN ==========
            tramite.canales_atencion = request.POST.get('canales_atencion', '')
            tramite.lugar_atencion = request.POST.get('lugar_atencion', '')
            tramite.horario_atencion = request.POST.get('horario_atencion', '')
            tramite.porcentaje_digital = int(request.POST.get('porcentaje_digital', 0))
            
            # Capacidades digitales
            tramite.es_en_linea = request.POST.get('es_en_linea') == 'on'
            tramite.es_presencial = request.POST.get('es_presencial') == 'on'
            tramite.permite_agendar_cita = request.POST.get('permite_agendar_cita') == 'on'
            tramite.agendar_cita_en_linea = request.POST.get('agendar_cita_en_linea') == 'on'
            tramite.descarga_formatos = request.POST.get('descarga_formatos') == 'on'
            tramite.llenar_en_linea = request.POST.get('llenar_en_linea') == 'on'
            tramite.enviar_formatos = request.POST.get('enviar_formatos') == 'on'
            tramite.existe_app = request.POST.get('existe_app') == 'on'
            tramite.existe_web = request.POST.get('existe_web') == 'on'
            tramite.completamente_en_linea = request.POST.get('completamente_en_linea') == 'on'
            tramite.cargar_documentos = request.POST.get('cargar_documentos') == 'on'
            tramite.dar_seguimiento_linea = request.POST.get('dar_seguimiento_linea') == 'on'
            tramite.enviar_recibir_info = request.POST.get('enviar_recibir_info') == 'on'
            tramite.resolucion_internet = request.POST.get('resolucion_internet') == 'on'
            tramite.firma_electronica = request.POST.get('firma_electronica') == 'on'
            tramite.notificaciones_linea = request.POST.get('notificaciones_linea') == 'on'
            tramite.notificaciones_plazo_prevencion = request.POST.get('notificaciones_plazo_prevencion') == 'on'
            tramite.notificaciones_plazo_respuesta = request.POST.get('notificaciones_plazo_respuesta') == 'on'
            tramite.resolucion_inmediata = request.POST.get('resolucion_inmediata') == 'on'
            
            # ========== REQUISITOS ==========
            tramite.requisitos_texto = request.POST.get('requisitos_texto', '')
            tramite.num_requisitos = int(request.POST.get('num_requisitos', 0))
            tramite.num_formatos = int(request.POST.get('num_formatos', 0))
            
            # ========== INSPECCIONES ==========
            tramite.requiere_inspeccion = request.POST.get('requiere_inspeccion') == 'on'
            tramite.homoclave_inspeccion = request.POST.get('homoclave_inspeccion', '')
            tramite.objetivo_inspeccion = request.POST.get('objetivo_inspeccion', '')
            tramite.descripcion_inspeccion = request.POST.get('descripcion_inspeccion', '')
            
            # ========== MARCO REGULATORIO ==========
            tramite.fundamentos_juridicos = request.POST.get('fundamentos_juridicos', '')
            
            # ========== ESTADÍSTICAS ==========
            tramite.frecuencia_anual = request.POST.get('frecuencia_anual', None)
            if tramite.frecuencia_anual:
                tramite.frecuencia_anual = int(tramite.frecuencia_anual)
            tramite.resoluciones_favorables = int(request.POST.get('resoluciones_favorables', 0))
            tramite.resoluciones_negativas = int(request.POST.get('resoluciones_negativas', 0))
            tramite.tipo_ficta = request.POST.get('tipo_ficta', '')
            tramite.fecha_corte = request.POST.get('fecha_corte', None)
            tramite.fecha_modificacion = request.POST.get('fecha_modificacion', None)
            
            # ========== CONFIGURACIÓN ==========
            tramite.palabras_clave = request.POST.get('palabras_clave', '')
            tramite.activo = request.POST.get('activo') == 'on'
            tramite.es_obligatorio_general = request.POST.get('es_obligatorio_general') == 'on'
            
            # ========== GUARDAR ==========
            tramite.save()
            
            messages.success(request, f'✅ Trámite "{tramite.nombre}" creado correctamente')
            return redirect('dashboard_tramites')
            
        except Exception as e:
            messages.error(request, f'❌ Error al crear el trámite: {str(e)}')
            import traceback
            traceback.print_exc()
    
    return render(request, 'dashboard/admin/tramite_form.html')


@login_required
@staff_member_required_custom
def dashboard_eliminar_tramite(request, tramite_id):
    """Eliminar (desactivar) un trámite"""
    tramite = get_object_or_404(Tramite, id=tramite_id)
    
    if request.method == 'POST':
        tramite.activo = False
        tramite.save()
        return redirect('dashboard_tramites')
    
    context = {
        'tramite': tramite,
    }
    return render(request, 'dashboard/admin/tramite_confirm_delete.html', context)


@login_required
@staff_member_required_custom
def dashboard_empresarios(request):
    """Lista de empresarios registrados"""
    empresarios = PerfilInversionista.objects.all().order_by('-fecha_registro')
    
    search = request.GET.get('search', '')
    if search:
        empresarios = empresarios.filter(
            Q(nombre__icontains=search) |
            Q(email__icontains=search) |
            Q(giro_negocio__icontains=search)
        )
    
    context = {
        'empresarios': empresarios,
        'total': empresarios.count(),
        'search': search,
    }
    return render(request, 'dashboard/admin/empresarios_list.html', context)


@login_required
@staff_member_required_custom
def dashboard_municipios(request):
    """Lista de municipios para administrar"""
    from apps.municipios.models import Municipio
    
    municipios = Municipio.objects.all().order_by('nombre')
    
    search = request.GET.get('search', '')
    if search:
        municipios = municipios.filter(
            Q(nombre__icontains=search) |
            Q(cabecera_municipal__icontains=search)
        )
    
    context = {
        'municipios': municipios,
        'total': municipios.count(),
        'search': search,
    }
    return render(request, 'dashboard/admin/municipios_list.html', context)


@login_required
@staff_member_required_custom
def dashboard_municipio_editar(request, municipio_id):
    """Editar un municipio"""
    from apps.municipios.models import Municipio
    import os
    
    municipio = get_object_or_404(Municipio, id=municipio_id)
    
    if request.method == 'POST':
        try:
            if 'imagen' in request.FILES:
                if municipio.imagen:
                    try:
                        os.remove(municipio.imagen.path)
                    except:
                        pass
                municipio.imagen = request.FILES['imagen']
            
            municipio.nombre = request.POST.get('nombre', municipio.nombre)
            municipio.cabecera_municipal = request.POST.get('cabecera_municipal', municipio.cabecera_municipal)
            municipio.poblacion = request.POST.get('poblacion', municipio.poblacion) or 0
            municipio.superficie_km2 = request.POST.get('superficie_km2', municipio.superficie_km2) or None
            municipio.densidad_poblacional = request.POST.get('densidad_poblacional', municipio.densidad_poblacional) or None
            municipio.ranking_poblacion = request.POST.get('ranking_poblacion', municipio.ranking_poblacion) or None
            municipio.actividad_economica_principal = request.POST.get('actividad_economica_principal', municipio.actividad_economica_principal)
            municipio.numero_localidades = request.POST.get('numero_localidades', municipio.numero_localidades) or None
            
            municipio.produccion_petrolera = request.POST.get('produccion_petrolera') == 'on'
            municipio.refinería = request.POST.get('refinería') == 'on'
            municipio.instalaciones_pemex = request.POST.get('instalaciones_pemex') == 'on'
            municipio.oficinas_pemex = request.POST.get('oficinas_pemex') == 'on'
            municipio.nodo_energetico_estatal = request.POST.get('nodo_energetico_estatal') == 'on'
            municipio.campos_petroleros = request.POST.get('campos_petroleros') == 'on'
            municipio.distancia_refineria_km = request.POST.get('distancia_refineria_km', municipio.distancia_refineria_km) or None
            
            municipio.actividad_agricola = request.POST.get('actividad_agricola') == 'on'
            municipio.actividad_ganadera = request.POST.get('actividad_ganadera') == 'on'
            municipio.cultivos_principales = request.POST.get('cultivos_principales', municipio.cultivos_principales)
            
            municipio.puerto_maritimo = request.POST.get('puerto_maritimo') == 'on'
            municipio.puerto_nombre = request.POST.get('puerto_nombre', municipio.puerto_nombre)
            municipio.estacion_tren_maya = request.POST.get('estacion_tren_maya') == 'on'
            municipio.distancia_villahermosa_km = request.POST.get('distancia_villahermosa_km', municipio.distancia_villahermosa_km) or None
            municipio.distancia_dos_bocas_km = request.POST.get('distancia_dos_bocas_km', municipio.distancia_dos_bocas_km) or None
            municipio.distancia_coatzacoalcos_km = request.POST.get('distancia_coatzacoalcos_km', municipio.distancia_coatzacoalcos_km) or None
            
            municipio.atractivos_turisticos = request.POST.get('atractivos_turisticos', municipio.atractivos_turisticos)
            municipio.zona_arqueologica = request.POST.get('zona_arqueologica') == 'on'
            municipio.turismo_naturaleza = request.POST.get('turismo_naturaleza') == 'on'
            municipio.ecoturismo = request.POST.get('ecoturismo') == 'on'
            
            municipio.sectores_recomendados = request.POST.get('sectores_recomendados', municipio.sectores_recomendados)
            municipio.proyectos_federales = request.POST.get('proyectos_federales', municipio.proyectos_federales)
            
            municipio.tiene_incentivos_fiscales = request.POST.get('tiene_incentivos_fiscales') == 'on'
            municipio.incentivo_isr = request.POST.get('incentivo_isr', municipio.incentivo_isr)
            municipio.incentivo_iva = request.POST.get('incentivo_iva', municipio.incentivo_iva)
            
            municipio.latitud = request.POST.get('latitud', municipio.latitud) or None
            municipio.longitud = request.POST.get('longitud', municipio.longitud) or None
            
            municipio.save()
            return redirect('dashboard_municipios')
            
        except Exception as e:
            messages.error(request, f'Error al actualizar: {str(e)}')
    
    context = {
        'municipio': municipio,
    }
    return render(request, 'dashboard/admin/municipio_form.html', context)


@login_required
@staff_member_required_custom
def dashboard_municipio_eliminar_imagen(request, municipio_id):
    """Eliminar la imagen de un municipio"""
    from apps.municipios.models import Municipio
    import os
    
    municipio = get_object_or_404(Municipio, id=municipio_id)
    
    if municipio.imagen:
        try:
            os.remove(municipio.imagen.path)
            municipio.imagen.delete(save=False)
            municipio.save()
        except Exception as e:
            messages.error(request, f'Error al eliminar: {str(e)}')
    
    return redirect('dashboard_municipio_editar', municipio_id=municipio_id)


# ============================================
# AUTENTICACIÓN
# ============================================

def login_view(request):
    """Vista para iniciar sesión"""
    if request.user.is_authenticated:
        try:
            perfil = request.user.perfil
            if perfil.es_admin() or request.user.is_staff:
                return redirect('dashboard_admin')
            elif perfil.es_empresario():
                return redirect('ruta_emprendedor:dashboard')
            else:
                return redirect('info_general:inicio')
        except PerfilUsuario.DoesNotExist:
            return redirect('info_general:inicio')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            
            user = authenticate(request, username=username, password=password)
            
            if user is None:
                try:
                    user_obj = User.objects.get(email=username)
                    user = authenticate(request, username=user_obj.username, password=password)
                    if user is None and user_obj.check_password(password):
                        user = user_obj
                except User.DoesNotExist:
                    pass
            
            if user is not None:
                if not user.is_active:
                    messages.error(request, '⚠️ Tu cuenta está inactiva. Contacta al administrador.')
                    return render(request, 'accounts/login.html', {'form': form})
                
                login(request, user)
                
                try:
                    perfil = user.perfil
                    if perfil.es_admin() or user.is_staff:
                        return redirect('dashboard_admin')
                    elif perfil.es_empresario():
                        return redirect('ruta_emprendedor:dashboard')
                    else:
                        return redirect('info_general:inicio')
                except PerfilUsuario.DoesNotExist:
                    PerfilUsuario.objects.create(
                        usuario=user,
                        rol='empresario'
                    )
                    return redirect('ruta_emprendedor:dashboard')
            else:
                messages.error(request, '❌ Usuario o contraseña incorrectos')
        else:
            messages.error(request, '❌ Por favor corrige los errores en el formulario')
    else:
        form = LoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    """Cerrar sesión"""
    logout(request)
    return redirect('info_general:inicio')


# ============================================
# REGISTRO Y EMPRESARIO
# ============================================

@transaction.atomic
def registro_empresario(request):
    """Registro de nuevos empresarios"""
    if request.user.is_authenticated:
        return redirect('empresario_dashboard')
    
    if request.method == 'POST':
        form = RegistroEmpresarioForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['email'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password']
            )
            user.first_name = form.cleaned_data['nombre']
            user.save()
            
            perfil_usuario = PerfilUsuario.objects.create(
                usuario=user,
                rol='empresario',
                telefono=form.cleaned_data.get('telefono', '')
            )
            
            perfil_inversionista = PerfilInversionista.objects.create(
                nombre=form.cleaned_data['nombre'],
                email=form.cleaned_data['email'],
                telefono=form.cleaned_data.get('telefono', ''),
                tipo_persona=form.cleaned_data.get('tipo_persona', 'fisica'),
                giro_negocio=form.cleaned_data.get('giro_negocio', ''),
                sector=form.cleaned_data.get('sector', 'cualquier'),
                tamano_empresa=form.cleaned_data.get('tamano_empresa', 'cualquier'),
                etapa_negocio=form.cleaned_data.get('etapa_negocio', 'idea'),
                entidad=form.cleaned_data.get('entidad', 'Tabasco'),
                municipio=form.cleaned_data.get('municipio', ''),
            )
            
            perfil_usuario.perfil_inversionista = perfil_inversionista
            perfil_usuario.save()
            
            login(request, user)
            return redirect('empresario_dashboard')
        else:
            messages.error(request, 'Por favor corrige los errores en el formulario')
    else:
        form = RegistroEmpresarioForm()
    
    return render(request, 'accounts/registro.html', {'form': form})



# apps/core/views.py - Reemplaza toda la función

@login_required
@empresario_required
def empresario_dashboard(request):
    """Dashboard del empresario"""
    try:
        perfil = request.user.perfil
        perfil_inversionista = perfil.perfil_inversionista
    except (PerfilUsuario.DoesNotExist, AttributeError):
        messages.warning(request, 'Completa tu perfil para ver tus trámites')
        return redirect('ruta_emprendedor:formulario_emprendedor')
    
    # Si no hay perfil_inversionista, redirigir al formulario
    if not perfil_inversionista:
        messages.warning(request, 'Completa tu perfil de inversionista.')
        return redirect('ruta_emprendedor:formulario_emprendedor')
    
    asignaciones = AsignacionTramite.objects.filter(
        inversionista=perfil_inversionista
    )
    
    from apps.ruta_emprendedor.models import ProgresoUsuario, Etapa
    
    etapas = Etapa.objects.filter(active=True)
    total_tramites_ruta = 0
    completados_ruta = 0
    
    for etapa in etapas:
        tramites = etapa.tramites.filter(active=True)
        total_tramites_ruta += tramites.count()
        completados_ruta += ProgresoUsuario.objects.filter(
            usuario=request.user,
            tramite__in=tramites,
            estado='COMPLETADO'
        ).count()
    
    porcentaje_ruta = int((completados_ruta / total_tramites_ruta * 100)) if total_tramites_ruta > 0 else 0
    
    context = {
        'perfil': perfil_inversionista,
        'total_tramites': asignaciones.count(),
        'pendientes': asignaciones.filter(estado='pendiente').count(),
        'en_proceso': asignaciones.filter(estado='en_proceso').count(),
        'completados': asignaciones.filter(estado='completado').count(),
        'tramites': asignaciones.order_by('prioridad', 'fecha_asignacion')[:10],
        'total_tramites_ruta': total_tramites_ruta,
        'completados_ruta': completados_ruta,
        'porcentaje_ruta': porcentaje_ruta,
    }
    return render(request, 'dashboard/empresario/dashboard.html', context)



@login_required
@empresario_required
def empresario_tramites(request):
    """Lista de trámites del empresario"""
    try:
        perfil = request.user.perfil
        perfil_inversionista = perfil.perfil_inversionista
    except (PerfilUsuario.DoesNotExist, AttributeError):
        messages.warning(request, 'Completa tu perfil para ver tus trámites')
        return redirect('ruta_emprendedor:formulario_emprendedor')
    
    if not perfil_inversionista:
        messages.warning(request, 'Completa tu perfil de inversionista.')
        return redirect('ruta_emprendedor:formulario_emprendedor')
    
    estado = request.GET.get('estado', '')
    asignaciones = AsignacionTramite.objects.filter(
        inversionista=perfil_inversionista
    )
    
    if estado:
        asignaciones = asignaciones.filter(estado=estado)
    
    # Si no hay trámites, redirigir al dashboard con un mensaje
    if asignaciones.count() == 0:
        messages.info(request, 'Aún no tienes trámites asignados. Completa tu formulario para recibir recomendaciones.')
        return redirect('ruta_emprendedor:dashboard')
    
    context = {
        'tramites': asignaciones.order_by('prioridad', 'fecha_asignacion'),
        'estado_actual': estado,
        'total': asignaciones.count(),
    }
    return render(request, 'dashboard/empresario/mis_tramites.html', context)