from django.shortcuts import render, redirect
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count
from django.contrib import messages
from apps.tramites.models import Tramite, Rubro, TipoOrdenamiento, FundamentoJuridico, Requisito

@staff_member_required
def admin_dashboard(request):
    """Dashboard administrativo para gestión de trámites"""
    context = {
        'total_tramites': Tramite.objects.count(),
        'tramites_activos': Tramite.objects.filter(activo=True).count(),
        'tramites_inactivos': Tramite.objects.filter(activo=False).count(),
        'total_rubros': Rubro.objects.count(),
        'tramites_en_linea': Tramite.objects.filter(canal_en_linea=True).count(),
        'ultimos_tramites': Tramite.objects.order_by('-created_at')[:10],
        'tramites_por_rubro': Rubro.objects.annotate(
            total=Count('tramite')
        ).filter(total__gt=0),
        'tramites_por_tipo': Tramite.objects.values('tipo').annotate(total=Count('id')),
    }
    return render(request, 'dashboard/admin/home.html', context)

@staff_member_required
def admin_tramites(request):
    """Lista de trámites para administrar"""
    tramites = Tramite.objects.select_related('rubro').all()
    
    # Filtros
    rubro_id = request.GET.get('rubro')
    if rubro_id:
        tramites = tramites.filter(rubro_id=rubro_id)
    
    activo = request.GET.get('activo')
    if activo in ['True', 'False']:
        tramites = tramites.filter(activo=activo == 'True')
    
    context = {
        'tramites': tramites,
        'rubros': Rubro.objects.all(),
        'filtro_rubro': rubro_id,
        'filtro_activo': activo,
    }
    return render(request, 'dashboard/admin/tramites.html', context)

@staff_member_required
def admin_catalogos