# apps/dashboard/views.py

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Q
from django.contrib import messages
from apps.tramites.models import Tramite, Rubro

@staff_member_required
def dashboard_home(request):
    """Dashboard principal"""
    context = {
        'total_tramites': Tramite.objects.count(),
        'tramites_activos': Tramite.objects.filter(activo=True).count(),
        'tramites_inactivos': Tramite.objects.filter(activo=False).count(),
        'total_rubros': Rubro.objects.count(),
        'tramites_en_linea': Tramite.objects.filter(canal_en_linea=True).count(),
        'ultimos_tramites': Tramite.objects.order_by('-created_at')[:5],
        'tramites_por_rubro': Rubro.objects.annotate(
            total=Count('tramite')
        ).filter(total__gt=0),
    }
    return render(request, 'dashboard/home.html', context)

@staff_member_required
def tramite_list_admin(request):
    """Lista de trámites para administrar con filtros mejorados"""
    
    # Obtener parámetros de filtro
    busqueda = request.GET.get('busqueda', '')
    rubro_id = request.GET.get('rubro', '')
    nivel = request.GET.get('nivel', '')
    municipio = request.GET.get('municipio', '')
    tipo_tramite = request.GET.get('tipo_tramite', '')
    activo = request.GET.get('activo', '')
    
    # Base de la consulta
    tramites = Tramite.objects.select_related('rubro').all()
    
    # Aplicar filtros
    if busqueda:
        tramites = tramites.filter(
            Q(nombre__icontains=busqueda) |
            Q(homoclave__icontains=busqueda) |
            Q(dependencia__icontains=busqueda) |
            Q(descripcion__icontains=busqueda) |
            Q(unidad_administrativa__icontains=busqueda)
        )
    
    if rubro_id:
        tramites = tramites.filter(rubro_id=rubro_id)
    
    if nivel:
        tramites = tramites.filter(nivel_gobierno=nivel)
        # Si nivel es municipal, mostrar filtro de municipio
        if nivel == 'municipal' and municipio:
            tramites = tramites.filter(municipio=municipio)
        elif nivel == 'municipal':
            # Si se seleccionó municipal pero no municipio específico, mostrar todos los municipales
            pass
    else:
        # Si no hay filtro de nivel, el municipio no aplica
        pass
    
    if tipo_tramite:
        tramites = tramites.filter(tipo_tramite=tipo_tramite)
    
    if activo in ['True', 'False']:
        tramites = tramites.filter(activo=activo == 'True')
    
    # Obtener opciones para los filtros
    rubros = Rubro.objects.all()
    tipos_tramite = Tramite.TIPO_TRAMITE
    niveles = Tramite.NIVEL_GOBIERNO
    
    # Obtener municipios disponibles (solo de trámites municipales)
    municipios = Tramite.objects.filter(
        nivel_gobierno='municipal'
    ).exclude(
        municipio__isnull=True
    ).exclude(
        municipio=''
    ).values_list('municipio', flat=True).distinct().order_by('municipio')
    
    # Convertir a lista para el template
    municipios_lista = list(set(municipios))
    if '' in municipios_lista:
        municipios_lista.remove('')
    
    context = {
        'tramites': tramites,
        'rubros': rubros,
        'tipos_tramite': tipos_tramite,
        'niveles': niveles,
        'municipios': municipios_lista,
        'filtros': {
            'busqueda': busqueda,
            'rubro': rubro_id,
            'nivel': nivel,
            'municipio': municipio,
            'tipo_tramite': tipo_tramite,
            'activo': activo,
        },
        'total_tramites': tramites.count(),
    }
    return render(request, 'dashboard/tramite_list.html', context)

@staff_member_required
def catalogos_rubros(request):
    """Administrar rubros"""
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        descripcion = request.POST.get('descripcion')
        if nombre:
            Rubro.objects.create(nombre=nombre, descripcion=descripcion)
            messages.success(request, f'Rubro "{nombre}" creado correctamente')
    
    rubros = Rubro.objects.all().annotate(total_tramites=Count('tramite'))
    context = {'rubros': rubros}
    return render(request, 'dashboard/catalogos_rubros.html', context)

@staff_member_required
def estadisticas(request):
    """Estadísticas detalladas"""
    
    # Estadísticas por nivel de gobierno
    niveles_stats = Tramite.objects.values('nivel_gobierno').annotate(
        total=Count('id')
    ).order_by('nivel_gobierno')
    
    # Estadísticas por municipio (solo municipales)
    municipios_stats = Tramite.objects.filter(
        nivel_gobierno='municipal'
    ).exclude(
        municipio__isnull=True
    ).exclude(
        municipio=''
    ).values('municipio').annotate(
        total=Count('id')
    ).order_by('-total')
    
    # Estadísticas por tipo de trámite
    tipos_stats = Tramite.objects.values('tipo_tramite').annotate(
        total=Count('id')
    ).order_by('-total')
    
    # Estadísticas por dependencia
    dependencias_stats = Tramite.objects.exclude(
        dependencia__isnull=True
    ).exclude(
        dependencia=''
    ).exclude(
        dependencia='No especificada'
    ).values('dependencia').annotate(
        total=Count('id')
    ).order_by('-total')[:10]
    
    # Estadísticas de formato y canales
    con_formato = Tramite.objects.filter(tiene_formato=True).count()
    sin_formato = Tramite.objects.filter(tiene_formato=False).count()
    en_linea = Tramite.objects.filter(canal_en_linea=True).count()
    presencial = Tramite.objects.filter(canal_presencial=True).count()
    usa_umas = Tramite.objects.filter(usa_umas=True).count()
    sujeto_tabulador = Tramite.objects.filter(sujeto_tabulador=True).count()
    
    context = {
        'total_tramites': Tramite.objects.count(),
        'con_formato': con_formato,
        'sin_formato': sin_formato,
        'usa_umas': usa_umas,
        'sujeto_tabulador': sujeto_tabulador,
        'en_linea': en_linea,
        'presencial': presencial,
        'niveles_stats': niveles_stats,
        'municipios_stats': municipios_stats,
        'tipos_stats': tipos_stats,
        'dependencias_stats': dependencias_stats,
    }
    return render(request, 'dashboard/estadisticas.html', context)