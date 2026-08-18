 # apps/tramites/views.py
from django.shortcuts import render, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Q, Sum, Avg
from django.db.models.functions import TruncMonth
from django.utils import timezone
from .models import (
    Tramite, Entidad, Dependencia, Rubro, 
    TipoTramite, Requisito, FundamentoJuridico
)

@staff_member_required
def dashboard(request):
    """Dashboard principal con estadísticas generales"""
    
    # Estadísticas básicas
    total_tramites = Tramite.objects.count()
    tramites_activos = Tramite.objects.filter(activo=True).count()
    tramites_con_costo = Tramite.objects.filter(tiene_costo=True).count()
    tramites_en_linea = Tramite.objects.filter(existe_web=True).count()
    
    # Trámites por entidad
    tramites_por_entidad = Entidad.objects.annotate(
        total=Count('tramites')
    ).filter(total__gt=0)
    
    # Trámites por dependencia (top 5)
    tramites_por_dependencia = Dependencia.objects.annotate(
        total=Count('tramites')
    ).filter(total__gt=0).order_by('-total')[:5]
    
    # Trámites por tipo
    tramites_por_tipo = TipoTramite.objects.annotate(
        total=Count('tramites')
    ).filter(total__gt=0)
    
    # Trámites recientes
    tramites_recientes = Tramite.objects.all().order_by('-created_at')[:10]
    
    # Trámites con alta demanda (más requisitos)
    tramites_destacados = Tramite.objects.filter(
        activo=True
    ).order_by('-num_requisitos')[:5]
    
    # Porcentaje de digitalización
    total_con_web = Tramite.objects.filter(existe_web=True).count()
    porcentaje_digital = (total_con_web / total_tramites * 100) if total_tramites > 0 else 0
    
    context = {
        'total_tramites': total_tramites,
        'tramites_activos': tramites_activos,
        'tramites_inactivos': total_tramites - tramites_activos,
        'tramites_con_costo': tramites_con_costo,
        'tramites_en_linea': tramites_en_linea,
        'porcentaje_digital': round(porcentaje_digital, 1),
        'tramites_por_entidad': tramites_por_entidad,
        'tramites_por_dependencia': tramites_por_dependencia,
        'tramites_por_tipo': tramites_por_tipo,
        'tramites_recientes': tramites_recientes,
        'tramites_destacados': tramites_destacados,
    }
    
    return render(request, 'tramites/dashboard.html', context)

@staff_member_required
def lista_tramites(request):
    """Lista de trámites con filtros y búsqueda"""
    tramites = Tramite.objects.all().select_related(
        'entidad', 'dependencia', 'tipo_tramite'
    ).prefetch_related('requisitos')
    
    # Filtros
    entidad_id = request.GET.get('entidad')
    if entidad_id:
        tramites = tramites.filter(entidad_id=entidad_id)
    
    dependencia_id = request.GET.get('dependencia')
    if dependencia_id:
        tramites = tramites.filter(dependencia_id=dependencia_id)
    
    tipo_id = request.GET.get('tipo_tramite')
    if tipo_id:
        tramites = tramites.filter(tipo_tramite_id=tipo_id)
    
    tiene_costo = request.GET.get('tiene_costo')
    if tiene_costo == 'true':
        tramites = tramites.filter(tiene_costo=True)
    elif tiene_costo == 'false':
        tramites = tramites.filter(tiene_costo=False)
    
    activo = request.GET.get('activo')
    if activo == 'true':
        tramites = tramites.filter(activo=True)
    elif activo == 'false':
        tramites = tramites.filter(activo=False)
    
    # Búsqueda
    search = request.GET.get('search')
    if search:
        tramites = tramites.filter(
            Q(nombre__icontains=search) |
            Q(homoclave__icontains=search) |
            Q(descripcion_ciudadana__icontains=search)
        )
    
    context = {
        'tramites': tramites,
        'entidades': Entidad.objects.all(),
        'dependencias': Dependencia.objects.all(),
        'tipos_tramite': TipoTramite.objects.all(),
        'total_resultados': tramites.count(),
        'filtros': {
            'entidad': entidad_id,
            'dependencia': dependencia_id,
            'tipo_tramite': tipo_id,
            'tiene_costo': tiene_costo,
            'activo': activo,
            'search': search,
        }
    }
    
    return render(request, 'tramites/lista_tramites.html', context)

@staff_member_required
def detalle_tramite(request, homoclave):
    """Detalle completo de un trámite"""
    tramite = get_object_or_404(Tramite, homoclave=homoclave)
    
    context = {
        'tramite': tramite,
        'requisitos': tramite.requisitos.all(),
        'fundamentos': tramite.fundamentos.all(),
    }
    
    return render(request, 'tramites/detalle_tramite.html', context)

@staff_member_required
def analitica_tramites(request):
    """Página de analítica avanzada"""
    
    # Estadísticas por mes
    tramites_por_mes = Tramite.objects.annotate(
        mes=TruncMonth('created_at')
    ).values('mes').annotate(
        total=Count('id')
    ).order_by('-mes')[:12]
    
    # Distribución por tipo de ficta
    ficta_stats = Tramite.objects.values('tipo_ficta__nombre').annotate(
        total=Count('id')
    )
    
    # Promedio de requisitos
    promedio_requisitos = Tramite.objects.aggregate(
        avg=Avg('num_requisitos')
    )['avg'] or 0
    
    # Trámites con resolución inmediata
    resolucion_inmediata = Tramite.objects.filter(resolucion_inmediata=True).count()
    
    context = {
        'tramites_por_mes': tramites_por_mes,
        'ficta_stats': ficta_stats,
        'promedio_requisitos': round(promedio_requisitos, 1),
        'resolucion_inmediata': resolucion_inmediata,
        'total_tramites': Tramite.objects.count(),
    }
    
    return render(request, 'tramites/analitica.html', context)

