from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import PerfilEmpresarialForm, TramiteRecomendacionForm
from .models import PerfilInversionista, AsignacionTramite
from .recommendations import MotorRecomendaciones
from apps.tramites.models import Tramite

def formulario_empresarial(request):
    """
    Vista para el formulario de registro de empresarios
    y recomendación de trámites
    """
    if request.method == 'POST':
        # 1. Procesar el formulario principal
        form = PerfilEmpresarialForm(request.POST)
        recomendacion_form = TramiteRecomendacionForm(request.POST)
        
        if form.is_valid():
            # Guardar el perfil
            perfil = form.save(commit=False)
            if request.user.is_authenticated:
                perfil.usuario = request.user
            perfil.save()
            
            # Guardar las respuestas del formulario de recomendaciones
            if recomendacion_form.is_valid():
                datos_recomendacion = {
                    'tipo_inmueble': recomendacion_form.cleaned_data.get('tipo_inmueble'),
                    'tiene_inmueble': recomendacion_form.cleaned_data.get('tiene_inmueble'),
                    'servicios_necesarios': recomendacion_form.cleaned_data.get('servicios_necesarios', []),
                    'permisos_necesarios': recomendacion_form.cleaned_data.get('permisos_necesarios', []),
                    'servicios_adicionales': recomendacion_form.cleaned_data.get('servicios_adicionales', []),
                    'actividades': recomendacion_form.cleaned_data.get('actividades', ''),
                }
                perfil.respuestas_formulario = datos_recomendacion
                perfil.save()
            
            # Generar recomendaciones
            motor = MotorRecomendaciones()
            recomendaciones = motor.recomendar_tramites(
                perfil,
                tipo_inmueble=datos_recomendacion.get('tipo_inmueble'),
                servicios_necesarios=datos_recomendacion.get('servicios_necesarios'),
                permisos_necesarios=datos_recomendacion.get('permisos_necesarios'),
                servicios_adicionales=datos_recomendacion.get('servicios_adicionales'),
                actividades=datos_recomendacion.get('actividades')
            )
            
            # Guardar en sesión para mostrarlos en la siguiente página
            request.session['perfil_id'] = perfil.id
            
            return redirect('resultados_recomendacion', perfil_id=perfil.id)
        else:
            messages.error(request, 'Por favor corrige los errores en el formulario.')
    else:
        form = PerfilEmpresarialForm()
        recomendacion_form = TramiteRecomendacionForm()
    
    context = {
        'form': form,
        'recomendacion_form': recomendacion_form,
    }
    return render(request, 'core/formulario_empresarial.html', context)


def resultados_recomendacion(request, perfil_id):
    """
    Vista para mostrar los resultados de las recomendaciones
    """
    try:
        perfil = PerfilInversionista.objects.get(id=perfil_id)
    except PerfilInversionista.DoesNotExist:
        messages.error(request, 'Perfil no encontrado')
        return redirect('formulario_empresarial')
    
    # Obtener las asignaciones de trámites
    asignaciones = AsignacionTramite.objects.filter(
        inversionista=perfil
    ).order_by('prioridad', 'fecha_asignacion')
    
    # Organizar por prioridad
    alta = asignaciones.filter(prioridad=1)[:5]
    media = asignaciones.filter(prioridad=2)[:5]
    baja = asignaciones.filter(prioridad=3)[:5]
    
    # Recomendaciones de servicios básicos
    servicios_necesarios = perfil.respuestas_formulario.get('servicios_necesarios', [])
    motor = MotorRecomendaciones()
    servicios_basicos = motor.recomendar_servicios_basicos(perfil, servicios_necesarios)
    
    context = {
        'perfil': perfil,
        'tramites_alta_prioridad': alta,
        'tramites_media_prioridad': media,
        'tramites_baja_prioridad': baja,
        'total_tramites': asignaciones.count(),
        'servicios_basicos': servicios_basicos,
    }
    return render(request, 'core/resultados_recomendacion.html', context)