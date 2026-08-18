# apps/tramites/views_inversionista.py
from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone
from .forms import FormularioInversionista
from .matching import MatchTramites
from .models import PerfilInversionista, AsignacionTramite

def onboarding_inversionista(request):
    """Formulario paso a paso para inversionistas"""
    
    if request.method == 'POST':
        form = FormularioInversionista(request.POST)
        if form.is_valid():
            perfil = form.save()
            
            # Asignar trámites automáticamente
            asignaciones = MatchTramites.asignar_tramites_automaticamente(perfil.id)
            
            # Guardar en sesión
            request.session['perfil_inversionista_id'] = perfil.id
            
            messages.success(request, f'¡Perfecto! Hemos encontrado {len(asignaciones)} trámites para tu negocio.')
            return redirect('tramites:mis_tramites')
    else:
        form = FormularioInversionista()
    
    context = {
        'form': form,
        'pasos': ['Datos básicos', 'Perfil de negocio', 'Ubicación'],
        'paso_actual': 1
    }
    return render(request, 'tramites/onboarding.html', context)

def mis_tramites(request):
    """Lista de trámites asignados al inversionista"""
    
    perfil_id = request.session.get('perfil_inversionista_id')
    if not perfil_id:
        return redirect('tramites:onboarding')
    
    perfil = PerfilInversionista.objects.get(id=perfil_id)
    asignaciones = AsignacionTramite.objects.filter(
        inversionista=perfil
    ).select_related('tramite').order_by('prioridad', 'fecha_asignacion')
    
    # Estadísticas
    stats = {
        'total': asignaciones.count(),
        'pendientes': asignaciones.filter(estado='pendiente').count(),
        'en_proceso': asignaciones.filter(estado='en_proceso').count(),
        'completados': asignaciones.filter(estado='completado').count(),
    }
    
    context = {
        'perfil': perfil,
        'asignaciones': asignaciones,
        'stats': stats,
    }
    return render(request, 'tramites/mis_tramites.html', context)