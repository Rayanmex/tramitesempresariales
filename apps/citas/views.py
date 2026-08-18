from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse

from django.db import models
import json
from datetime import datetime, timedelta, timezone

from .models import Cita, ServicioCita, HorarioAtencion
from apps.municipios.models import Municipio
from .forms import CitaForm


from django.db.models import Count, Q
from datetime import datetime, timedelta
from django.utils import timezone




# ⬇️ NUEVA VISTA PARA DASHBOARD DE CITAS ⬇️
@login_required
def dashboard_citas(request):
    """Dashboard de citas para administradores"""
    
    # Verificar que sea admin
    if not request.user.is_staff:
        messages.error(request, '⛔ No tienes permisos para acceder a esta página.')
        return redirect('info_general:inicio')
    
    # ===== ESTADÍSTICAS =====
    total_citas = Cita.objects.count()
    citas_pendientes = Cita.objects.filter(estado='pendiente').count()
    citas_confirmadas = Cita.objects.filter(estado='confirmada').count()
    citas_canceladas = Cita.objects.filter(estado='cancelada').count()
    citas_completadas = Cita.objects.filter(estado='completada').count()
    
    # ===== CITAS POR ESTADO =====
    citas_por_estado = Cita.objects.values('estado').annotate(
        total=Count('id')
    ).order_by('-total')
    
    # ===== CITAS POR SERVICIO =====
    citas_por_servicio = Cita.objects.values('servicio__nombre').annotate(
        total=Count('id')
    ).order_by('-total')[:10]
    
    # ===== CITAS POR MUNICIPIO =====
    citas_por_municipio = Cita.objects.values('municipio__nombre').annotate(
        total=Count('id')
    ).order_by('-total')[:10]
    
    # ===== CITAS RECIENTES =====
    citas_recientes = Cita.objects.all().order_by('-fecha', '-hora')[:50]
    
    # ===== CITAS DE HOY =====
    hoy = timezone.now().date()
    citas_hoy = Cita.objects.filter(fecha=hoy).order_by('hora')
    
    # ===== CITAS DE ESTA SEMANA =====
    inicio_semana = hoy - timedelta(days=hoy.weekday())
    fin_semana = inicio_semana + timedelta(days=6)
    citas_semana = Cita.objects.filter(
        fecha__gte=inicio_semana,
        fecha__lte=fin_semana
    ).order_by('fecha', 'hora')
    
    # ===== FILTROS =====
    filtro_estado = request.GET.get('estado', '')
    filtro_fecha = request.GET.get('fecha', '')
    filtro_busqueda = request.GET.get('busqueda', '')
    
    citas_filtradas = Cita.objects.all()
    
    if filtro_estado:
        citas_filtradas = citas_filtradas.filter(estado=filtro_estado)
    
    if filtro_fecha:
        try:
            fecha_filtro = datetime.strptime(filtro_fecha, '%Y-%m-%d').date()
            citas_filtradas = citas_filtradas.filter(fecha=fecha_filtro)
        except:
            pass
    
    if filtro_busqueda:
        citas_filtradas = citas_filtradas.filter(
            Q(nombre__icontains=filtro_busqueda) |
            Q(email__icontains=filtro_busqueda) |
            Q(telefono__icontains=filtro_busqueda) |
            Q(empresa__icontains=filtro_busqueda)
        )
    
    context = {
        'total_citas': total_citas,
        'citas_pendientes': citas_pendientes,
        'citas_confirmadas': citas_confirmadas,
        'citas_canceladas': citas_canceladas,
        'citas_completadas': citas_completadas,
        'citas_por_estado': citas_por_estado,
        'citas_por_servicio': citas_por_servicio,
        'citas_por_municipio': citas_por_municipio,
        'citas_recientes': citas_recientes,
        'citas_hoy': citas_hoy,
        'citas_semana': citas_semana,
        'citas_filtradas': citas_filtradas,
        'filtro_estado': filtro_estado,
        'filtro_fecha': filtro_fecha,
        'filtro_busqueda': filtro_busqueda,
        'estados': Cita.ESTADO_CHOICES,
    }
    
    return render(request, 'dashboard/admin/citas_dashboard.html', context)


def agendar_cita(request):
    """Agendar cita - Público (sin login requerido)"""
    if request.method == 'POST':
        form = CitaForm(request.POST)
        if form.is_valid():
            cita = form.save(commit=False)
            # Si el usuario está autenticado, lo asociamos
            if request.user.is_authenticated:
                cita.usuario = request.user
            # Si no está autenticado, se guarda sin usuario
            cita.save()
            messages.success(request, f'✅ ¡Cita agendada exitosamente para {cita.fecha} a las {cita.hora.strftime("%H:%M")}!')
            return redirect('citas:confirmacion_cita', cita_id=cita.id)
    else:
        form = CitaForm()
    
    context = {
        'form': form,
    }
    return render(request, 'citas/agendar_cita.html', context)

@login_required
def confirmar_cita(request, cita_id):
    """Confirmar una cita"""
    if not request.user.is_staff:
        messages.error(request, 'No tienes permisos.')
        return redirect('info_general:inicio')
    
    cita = get_object_or_404(Cita, id=cita_id)
    cita.confirmar()
    messages.success(request, f'✅ Cita de {cita.nombre} confirmada exitosamente.')
    return redirect('citas:dashboard_citas')


@login_required
def rechazar_cita(request):
    """Rechazar una cita con motivo"""
    if not request.user.is_staff:
        messages.error(request, 'No tienes permisos.')
        return redirect('info_general:inicio')
    
    if request.method == 'POST':
        cita_id = request.POST.get('cita_id')
        motivo = request.POST.get('motivo', '').strip()
        
        if not motivo:
            messages.error(request, '❌ Debes escribir un motivo para rechazar la cita.')
            return redirect('citas:dashboard_citas')
        
        cita = get_object_or_404(Cita, id=cita_id)
        cita.cancelar()
        
        # Guardar motivo en notas_internas
        cita.notas_internas = f"RECHAZADA: {motivo}"
        cita.save()
        
        messages.warning(request, f'❌ Cita de {cita.nombre} rechazada. Motivo: {motivo}')
        return redirect('citas:dashboard_citas')
    
    return redirect('citas:dashboard_citas')

def api_detalle_cita(request, cita_id):
    """API para obtener detalles de una cita vía AJAX"""
    try:
        cita = Cita.objects.get(id=cita_id)
        
        # Mapeo de iconos por estado
        iconos = {
            'pendiente': 'fa-clock',
            'confirmada': 'fa-check-circle',
            'cancelada': 'fa-times-circle',
            'completada': 'fa-check-double',
            'no_asistio': 'fa-user-slash',
        }
        
        data = {
            'success': True,
            'nombre': cita.nombre,
            'email': cita.email,
            'telefono': cita.telefono,
            'fecha': cita.fecha.strftime('%d/%m/%Y'),
            'hora': cita.hora.strftime('%H:%M'),
            'empresa': cita.empresa or '',
            'descripcion': cita.descripcion or '',
            'estado': cita.estado,
            'estado_display': cita.get_estado_display(),
            'estado_icono': iconos.get(cita.estado, 'fa-question-circle'),
            'servicio': cita.servicio.nombre if cita.servicio else '',
            'municipio': cita.municipio.nombre if cita.municipio else '',
            'fecha_solicitud': cita.fecha_solicitud.strftime('%d/%m/%Y %H:%M') if cita.fecha_solicitud else '',
        }
        return JsonResponse(data)
    except Cita.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Cita no encontrada'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@login_required
def mis_citas(request):
    """Lista de citas del usuario - Solo para usuarios autenticados"""
    citas = Cita.objects.filter(usuario=request.user).order_by('-fecha', '-hora')
    
    context = {
        'citas': citas,
    }
    return render(request, 'citas/mis_citas.html', context)


def detalle_cita(request, cita_id):
    """Detalle de una cita específica - Público (solo si llegas con el ID)"""
    cita = get_object_or_404(Cita, id=cita_id)
    
    # Si el usuario está autenticado, solo muestra si es su cita
    if request.user.is_authenticated and cita.usuario != request.user:
        messages.error(request, 'No tienes permiso para ver esta cita.')
        return redirect('citas:mis_citas')
    
    return render(request, 'citas/detalle_cita.html', {'cita': cita})


@login_required
def cancelar_cita(request, cita_id):
    """Cancelar una cita - Solo usuarios autenticados pueden cancelar sus citas"""
    cita = get_object_or_404(Cita, id=cita_id, usuario=request.user)
    
    if request.method == 'POST':
        cita.cancelar()
        messages.success(request, '✅ Cita cancelada exitosamente')
        return redirect('citas:mis_citas')
    
    return render(request, 'citas/cancelar_cita.html', {'cita': cita})


def confirmacion_cita(request, cita_id):
    """Página de confirmación después de agendar - Público"""
    cita = get_object_or_404(Cita, id=cita_id)
    return render(request, 'citas/confirmacion_cita.html', {'cita': cita})


def obtener_horarios_disponibles(fecha=None):
    """Obtiene los horarios disponibles para una fecha"""
    if fecha is None:
        fecha = timezone.now().date()
    
    # Verificar que sea día de semana (Lunes=0, Viernes=4)
    dia_semana = fecha.weekday()
    if dia_semana > 4:  # Sábado o Domingo
        return []
    
    # Obtener horarios para ese día
    horarios = HorarioAtencion.objects.filter(dia_semana=dia_semana, activo=True)
    
    if not horarios.exists():
        return []
    
    # Generar slots de tiempo
    slots = []
    for h in horarios:
        hora_actual = datetime.combine(fecha, h.hora_inicio)
        hora_fin = datetime.combine(fecha, h.hora_fin)
        
        while hora_actual < hora_fin:
            slots.append(hora_actual.time())
            hora_actual += timedelta(minutes=h.intervalo_minutos)
    
    return slots


# ⬇️ QUITAR @login_required - AHORA ES PÚBLICA ⬇️
def api_horarios_disponibles(request):
    """API para obtener horarios disponibles vía AJAX - Pública"""
    fecha_str = request.GET.get('fecha')
    if not fecha_str:
        return JsonResponse({'error': 'Fecha requerida'}, status=400)
    
    try:
        fecha = datetime.strptime(fecha_str, '%Y-%m-%d').date()
        horarios = obtener_horarios_disponibles(fecha)
        
        # Convertir a string
        horarios_str = [h.strftime('%H:%M') for h in horarios]
        
        return JsonResponse({
            'success': True,
            'horarios': horarios_str
        })
    except ValueError:
        return JsonResponse({'error': 'Formato de fecha inválido'}, status=400)


# ⬇️ QUITAR @login_required - AHORA ES PÚBLICA ⬇️
def api_horas_ocupadas(request):
    """API para obtener horas ocupadas de una fecha - Pública"""
    fecha_str = request.GET.get('fecha')
    if not fecha_str:
        return JsonResponse({'error': 'Fecha requerida'}, status=400)
    
    try:
        fecha = datetime.strptime(fecha_str, '%Y-%m-%d').date()
        citas_ocupadas = Cita.objects.filter(
            fecha=fecha,
            estado__in=['pendiente', 'confirmada']
        ).values_list('hora', flat=True)
        
        horas_ocupadas = [h.strftime('%H:%M') for h in citas_ocupadas]
        
        return JsonResponse({
            'success': True,
            'horas_ocupadas': horas_ocupadas
        })
    except ValueError:
        return JsonResponse({'error': 'Formato de fecha inválido'}, status=400)


# ⬇️ QUITAR @login_required - AHORA ES PÚBLICA ⬇️
def api_servicios(request):
    """API para obtener servicios vía AJAX - Pública"""
    servicios = ServicioCita.objects.filter(activo=True).values('id', 'nombre', 'duracion_minutos')
    return JsonResponse(list(servicios), safe=False)