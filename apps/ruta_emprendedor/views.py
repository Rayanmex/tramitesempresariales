from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.db import transaction
from django.db.models import Q, Count, Avg
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from apps.municipios.models import Municipio
from django.db import models  


from .models import Etapa, Tramite, ProgresoUsuario, FormularioEmprendedor
from .forms import (
    RegistroRapidoForm,
    Paso1DatosGeneralesForm, Paso2EmpresaForm, 
    Paso3InfraestructuraForm, Paso4OperacionForm, Paso5AmbientalForm
)
from apps.core.models import PerfilUsuario
from apps.tramites.models import PerfilInversionista, AsignacionTramite

# ========== IMPORTAR MOTOR V2 ==========
from .recommendations_v2 import MotorRecomendacionesV2


def registro_rapido(request):
    """Registro rápido solo con nombre, email y contraseña"""
    
    if request.user.is_authenticated:
        try:
            perfil = request.user.perfil
            if perfil.formulario_completado:
                return redirect('ruta_emprendedor:dashboard')
            else:
                return redirect('ruta_emprendedor:formulario_emprendedor')
        except PerfilUsuario.DoesNotExist:
            return redirect('ruta_emprendedor:formulario_emprendedor')
    
    if request.method == 'POST':
        form = RegistroRapidoForm(request.POST)
        if form.is_valid():
            try:
                email = form.cleaned_data['email']
                nombre = form.cleaned_data['nombre']
                password = form.cleaned_data['password']
                
                if User.objects.filter(email=email).exists():
                    messages.error(request, '⚠️ Este correo ya está registrado. Por favor inicia sesión.')
                    return render(request, 'ruta_emprendedor/registro_rapido.html', {'form': form})
                
                with transaction.atomic():
                    user = User.objects.create_user(
                        username=email,
                        email=email,
                        password=password,
                        first_name=nombre,
                        is_active=True
                    )
                    
                    user.refresh_from_db()
                    if not user.check_password(password):
                        user.set_password(password)
                        user.save()
                    
                    perfil_inversionista = PerfilInversionista.objects.create(
                        nombre=nombre,
                        email=email,
                        tipo_persona='fisica',
                        giro_negocio='Por definir',
                        sector='cualquier',
                        tamano_empresa='cualquier',
                        etapa_negocio='cualquier',
                        entidad='Tabasco',
                        municipio='',
                        respuestas_formulario={}
                    )
                    
                    PerfilUsuario.objects.create(
                        usuario=user,
                        rol='empresario',
                        perfil_inversionista_id=perfil_inversionista.id,
                        formulario_completado=False
                    )
                
                from django.contrib.auth import authenticate
                authenticated_user = authenticate(request, username=email, password=password)
                
                if authenticated_user is not None:
                    login(request, authenticated_user)
                else:
                    login(request, user)
                
                # ❌ ELIMINAR ESTE MENSAJE
                # messages.success(request, '✅ ¡Registro exitoso! Ahora completa el formulario de tu ruta emprendedora.')
                
                return redirect('ruta_emprendedor:formulario_emprendedor')
                    
            except Exception as e:
                messages.error(request, f'❌ Error al registrar: {str(e)}')
                return render(request, 'ruta_emprendedor/registro_rapido.html', {'form': form})
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error)
    else:
        form = RegistroRapidoForm()
    
    return render(request, 'ruta_emprendedor/registro_rapido.html', {'form': form})



@login_required(login_url='login')
def formulario_emprendedor(request, paso=1):
    """Formulario por pasos para emprendedores - VERSIÓN CON V2"""
    from .models import FormularioEmprendedor
    from apps.tramites.models import AsignacionTramite
    
    try:
        formulario = FormularioEmprendedor.objects.get(usuario=request.user)
    except FormularioEmprendedor.DoesNotExist:
        formulario = FormularioEmprendedor.objects.create(usuario=request.user)
    
    if formulario.completado:
        return redirect('ruta_emprendedor:resultados_formulario')
    
    paso = int(paso)
    if paso < 1 or paso > 5:
        paso = 1
    
    form_class = get_paso_form(paso)
    
    if not form_class:
        return redirect('ruta_emprendedor:formulario_paso', paso=1)
    
    if request.method == 'POST':
        form = form_class(request.POST, instance=formulario)
        if form.is_valid():
            formulario = form.save(commit=False)
            formulario.paso_actual = paso
            formulario.save()
            
            if paso == 5:
                # ========== ÚLTIMO PASO: COMPLETAR FORMULARIO ==========
                formulario.completado = True
                formulario.save()
                
                creados = 0
                try:
                    perfil = request.user.perfil
                    perfil.formulario_completado = True
                    perfil.fecha_formulario_completado = timezone.now()
                    perfil.save()
                    
                    if perfil.perfil_inversionista:
                        pi = perfil.perfil_inversionista
                        pi.giro_negocio = formulario.giro or 'No especificado'
                        pi.sector = formulario.sector or 'No especificado'
                        pi.tamano_empresa = formulario.tamano_empresa or 'micro'
                        pi.etapa_negocio = formulario.constitucion or 'cualquier'
                        pi.municipio = formulario.municipio or ''
                        pi.formulario_id = formulario.id
                        
                        if formulario.tipo_operacion == 'empresa':
                            pi.tipo_persona = 'moral'
                        elif formulario.tipo_operacion == 'persona':
                            pi.tipo_persona = 'fisica'
                        
                        pi.save()

                        motor = MotorRecomendacionesV2(formulario)
                        recomendaciones_detalle = motor.get_recomendaciones_con_detalle(limite=25)
                        
                        with transaction.atomic():
                            for item in recomendaciones_detalle:
                                t = item['tramite']
                                peso = item['peso']
                                razones = item['razones']
                                prioridad = item['prioridad']
                                
                                asignacion, created = AsignacionTramite.objects.get_or_create(
                                    inversionista=pi,
                                    tramite=t,
                                    defaults={
                                        'estado': 'pendiente',
                                        'prioridad': prioridad,
                                        'puntaje_relevancia': int(peso),
                                        'razones_asignacion': {
                                            'razones': razones,
                                            'puntaje': peso,
                                            'fecha_asignacion': timezone.now().isoformat()
                                        },
                                        'fecha_asignacion': timezone.now()
                                    }
                                )
                                
                                if not created:
                                    asignacion.prioridad = prioridad
                                    asignacion.puntaje_relevancia = int(peso)
                                    asignacion.razones_asignacion = {
                                        'razones': razones,
                                        'puntaje': peso,
                                        'fecha_asignacion': timezone.now().isoformat()
                                    }
                                    asignacion.save()
                                
                                if created:
                                    creados += 1
                            
                            print(f"✅ {creados} trámites asignados con V2 para {request.user.username}")
                            
                except PerfilUsuario.DoesNotExist:
                    pass
                
                # ❌ ELIMINAR ESTE MENSAJE
                # messages.success(request, f'✅ ¡Formulario completado! Se han asignado {creados} trámites a tu expediente.')
                
                return redirect('ruta_emprendedor:resultados_formulario')
                
            else:
                # ❌ ELIMINAR ESTE MENSAJE
                # messages.success(request, f'✅ Paso {paso} completado. Continúa con el siguiente.')
                
                return redirect('ruta_emprendedor:formulario_paso', paso=paso+1)
    else:
        form = form_class(instance=formulario)
    
    context = {
        'form': form,
        'paso': paso,
        'total_pasos': 5,
        'formulario': formulario,
        'progreso': int((paso - 1) / 5 * 100),
        'campos_dependientes': ['es_obra_nueva', 'licencia_uso_suelo', 'multiple_predios', 
                            'desequilibrio_ecologico', 'opcion_ambiental', 'zona_federal',
                            'zona_arqueologica', 'centro_historico', 'afecta_transito',
                            'afecta_social_urbano', 'requiere_poda_tala', 'num_empleados',
                            'alta_imss', 'alta_fonacot', 'tipo_venta_alcohol', 
                            'residuos_alimentos', 'tipo_anuncios', 'tipo_anuncio_temporal'],
    }
    return render(request, 'ruta_emprendedor/formulario_paso.html', context)


def landing(request):
    return render(request, 'ruta_emprendedor/landing.html')


def iniciar_ruta(request):
    tipo = request.GET.get('tipo', 'nuevo')
    
    if request.user.is_authenticated:
        try:
            perfil = request.user.perfil
            if perfil.formulario_completado:
                return redirect('ruta_emprendedor:dashboard')
            else:
                return redirect('ruta_emprendedor:formulario_emprendedor')
        except PerfilUsuario.DoesNotExist:
            return redirect('ruta_emprendedor:formulario_emprendedor')
    
    messages.info(request, 'Para continuar con tu ruta, primero regístrate con tu correo y contraseña.')
    return redirect('ruta_emprendedor:registro_rapido')


@login_required(login_url='login')
def dashboard(request):
    """Dashboard actualizado para mostrar métricas"""
    from apps.core.models import PerfilUsuario
    from apps.tramites.models import AsignacionTramite
    
    try:
        perfil = request.user.perfil
        if not perfil.formulario_completado:
            
            return redirect('ruta_emprendedor:formulario_emprendedor')
    except PerfilUsuario.DoesNotExist:
        messages.warning(request, '⚠️ Completa tu perfil para comenzar.')
        return redirect('ruta_emprendedor:formulario_emprendedor')
    
    usuario = request.user
    perfil_inversionista = perfil.perfil_inversionista
    
    if not perfil_inversionista:
        messages.warning(request, '⚠️ Completa tu perfil de inversionista.')
        return redirect('ruta_emprendedor:formulario_perfil')
    
    asignaciones = AsignacionTramite.objects.filter(
        inversionista=perfil_inversionista
    ).select_related('tramite').order_by('-puntaje_relevancia', '-fecha_asignacion')
    
    total_asignaciones = asignaciones.count()
    completados = asignaciones.filter(estado='completado').count()
    en_progreso = asignaciones.filter(estado='en_proceso').count()
    pendientes = asignaciones.filter(estado='pendiente').count()
    
    estadisticas = {
        'total': total_asignaciones,
        'completados': completados,
        'en_progreso': en_progreso,
        'pendientes': pendientes,
        'porcentaje': int((completados / total_asignaciones * 100)) if total_asignaciones > 0 else 0,
        'puntaje_promedio': asignaciones.aggregate(
            promedio=models.Avg('puntaje_relevancia')
        )['promedio'] or 0,
    }
    
    recomendaciones = []
    if pendientes > 0:
        recomendaciones.append({
            'icono': 'fa-tasks',
            'titulo': f'Tienes {pendientes} trámites pendientes',
            'descripcion': 'Completa tus trámites pendientes para avanzar en tu ruta.',
            'accion': 'Ver pendientes',
            'url': 'ruta_emprendedor:mi_expediente'
        })
    
    if estadisticas['puntaje_promedio'] < 50:
        recomendaciones.append({
            'icono': 'fa-lightbulb',
            'titulo': '💡 Trámites con baja relevancia',
            'descripcion': 'Algunos trámites tienen baja relevancia. Revisa si realmente los necesitas.',
            'accion': 'Revisar',
            'url': 'ruta_emprendedor:mi_expediente'
        })
    
    if total_asignaciones == 0:
        recomendaciones.append({
            'icono': 'fa-rocket',
            'titulo': '¡Comienza tu ruta!',
            'descripcion': 'Selecciona los trámites que necesitas para tu negocio.',
            'accion': 'Ver recomendados',
            'url': 'ruta_emprendedor:preseleccion_tramites'
        })
    
    context = {
        'estadisticas': estadisticas,
        'ultimos_tramites': asignaciones.order_by('-fecha_asignacion')[:5],
        'recomendaciones': recomendaciones,
        'perfil': perfil_inversionista,
        'nombre_usuario': usuario.first_name or usuario.username,
        'municipio': perfil_inversionista.municipio,
    }
    return render(request, 'ruta_emprendedor/dashboard.html', context)


@login_required
def etapa_detalle(request, etapa_slug):
    etapa = get_object_or_404(Etapa, slug=etapa_slug, active=True)
    tramites = Tramite.objects.filter(etapa=etapa, active=True).order_by('orden')
    usuario = request.user
    
    progresos = ProgresoUsuario.objects.filter(
        usuario=usuario, 
        tramite__in=tramites
    ).select_related('tramite')
    
    progreso_dict = {p.tramite_id: p for p in progresos}
    
    tramites_con_estado = []
    for tramite in tramites:
        prog = progreso_dict.get(tramite.id)
        tramites_con_estado.append({
            'tramite': tramite,
            'progreso': prog,
            'estado': prog.estado if prog else 'PENDIENTE'
        })
    
    completados_count = sum(1 for t in tramites_con_estado if t['estado'] == 'COMPLETADO')
    
    context = {
        'etapa': etapa,
        'tramites': tramites_con_estado,
        'total': len(tramites_con_estado),
        'completados': completados_count,
        'porcentaje': int((completados_count / len(tramites_con_estado) * 100)) if len(tramites_con_estado) > 0 else 0,
    }
    return render(request, 'ruta_emprendedor/etapa_detalle.html', context)


@login_required
def tramite_detalle(request, tramite_slug):
    tramite = get_object_or_404(Tramite, slug=tramite_slug, active=True)
    usuario = request.user
    
    progreso, created = ProgresoUsuario.objects.get_or_create(
        usuario=usuario,
        tramite=tramite,
        defaults={'estado': 'PENDIENTE'}
    )
    
    todos_tramites = Tramite.objects.filter(etapa=tramite.etapa, active=True).order_by('orden')
    tramite_ids = list(todos_tramites.values_list('id', flat=True))
    
    try:
        current_index = tramite_ids.index(tramite.id)
        anterior = todos_tramites[current_index - 1] if current_index > 0 else None
        siguiente = todos_tramites[current_index + 1] if current_index < len(tramite_ids) - 1 else None
    except ValueError:
        anterior = None
        siguiente = None
    
    context = {
        'tramite': tramite,
        'progreso': progreso,
        'anterior': anterior,
        'siguiente': siguiente,
        'total_etapa': len(tramite_ids),
    }
    return render(request, 'ruta_emprendedor/tramite_detalle.html', context)


@login_required
def actualizar_progreso(request, tramite_slug):
    if request.method != 'POST':
        return redirect('ruta_emprendedor:dashboard')
    
    tramite = get_object_or_404(Tramite, slug=tramite_slug, active=True)
    nuevo_estado = request.POST.get('estado')
    
    if nuevo_estado not in ['PENDIENTE', 'INICIADO', 'COMPLETADO']:
        messages.error(request, 'Estado no válido')
        return redirect('ruta_emprendedor:tramite_detalle', tramite_slug=tramite_slug)
    
    progreso, created = ProgresoUsuario.objects.get_or_create(
        usuario=request.user,
        tramite=tramite
    )
    
    progreso.estado = nuevo_estado
    if nuevo_estado == 'INICIADO' and not progreso.fecha_inicio:
        progreso.fecha_inicio = timezone.now()
    elif nuevo_estado == 'COMPLETADO':
        progreso.fecha_completado = timezone.now()
    
    progreso.save()
    
    estado_nombre = dict(ProgresoUsuario.ESTADO_CHOICES).get(nuevo_estado, nuevo_estado)
    messages.success(request, f'✅ Trámite "{tramite.nombre}" actualizado a "{estado_nombre}"')
    
    return redirect('ruta_emprendedor:tramite_detalle', tramite_slug=tramite_slug)


@login_required
def api_actualizar_progreso(request, tramite_slug):
    if request.method != 'POST':
        return JsonResponse({'error': 'Método no permitido'}, status=405)
    
    tramite = get_object_or_404(Tramite, slug=tramite_slug, active=True)
    nuevo_estado = request.POST.get('estado')
    
    if nuevo_estado not in ['PENDIENTE', 'INICIADO', 'COMPLETADO']:
        return JsonResponse({'error': 'Estado no válido'}, status=400)
    
    progreso, created = ProgresoUsuario.objects.get_or_create(
        usuario=request.user,
        tramite=tramite
    )
    
    progreso.estado = nuevo_estado
    if nuevo_estado == 'INICIADO' and not progreso.fecha_inicio:
        progreso.fecha_inicio = timezone.now()
    elif nuevo_estado == 'COMPLETADO':
        progreso.fecha_completado = timezone.now()
    
    progreso.save()
    
    return JsonResponse({
        'success': True,
        'estado': nuevo_estado,
        'mensaje': f'Trámite actualizado a {nuevo_estado}'
    })


@login_required(login_url='login')
def resultados_formulario(request):
    """Muestra los resultados del formulario - VERSIÓN CON V2"""
    from .models import FormularioEmprendedor
    from apps.municipios.models import Municipio
    from apps.tramites.models import AsignacionTramite
    
    try:
        formulario = FormularioEmprendedor.objects.get(usuario=request.user, completado=True)
    except FormularioEmprendedor.DoesNotExist:
        messages.warning(request, 'Primero completa el formulario')
        return redirect('ruta_emprendedor:formulario_emprendedor')
    
    # ========== USAR MOTOR V2 ==========
    motor = MotorRecomendacionesV2(formulario)
    recomendaciones_detalle = motor.get_recomendaciones_con_detalle(limite=50)
    
    # ========== GUARDAR ASIGNACIONES EN LA BASE DE DATOS ==========
    try:
        perfil = request.user.perfil
        perfil_inversionista = perfil.perfil_inversionista
        
        if perfil_inversionista:
            creados = 0
            for item in recomendaciones_detalle:
                t = item['tramite']
                peso = item['peso']
                razones = item['razones']
                prioridad = item['prioridad']
                
                asignacion, created = AsignacionTramite.objects.get_or_create(
                    inversionista=perfil_inversionista,
                    tramite=t,
                    defaults={
                        'estado': 'pendiente',
                        'prioridad': prioridad,
                        'puntaje_relevancia': int(peso),
                        'razones_asignacion': {
                            'razones': razones,
                            'puntaje': peso,
                            'fecha_asignacion': timezone.now().isoformat()
                        },
                        'fecha_asignacion': timezone.now()
                    }
                )
                
                if not created:
                    asignacion.prioridad = prioridad
                    asignacion.puntaje_relevancia = int(peso)
                    asignacion.razones_asignacion = {
                        'razones': razones,
                        'puntaje': peso,
                        'fecha_asignacion': timezone.now().isoformat()
                    }
                    asignacion.save()
                    
                if created:
                    creados += 1
            
            print(f"✅ {creados} trámites asignados en resultados para {request.user.username}")
            
    except Exception as e:
        print(f"❌ Error al guardar asignaciones: {e}")
    
    nivel_filter = request.GET.get('nivel', 'todos')
    
    if nivel_filter == 'federal':
        recomendaciones_filtradas = [r for r in recomendaciones_detalle if r['tramite'].nivel_gobierno == 'federal']
    elif nivel_filter == 'estatal':
        recomendaciones_filtradas = [r for r in recomendaciones_detalle if r['tramite'].nivel_gobierno == 'estatal']
    elif nivel_filter == 'municipal':
        recomendaciones_filtradas = [r for r in recomendaciones_detalle if r['tramite'].nivel_gobierno == 'municipal']
    else:
        recomendaciones_filtradas = recomendaciones_detalle
    
    total_federales = sum(1 for r in recomendaciones_detalle if r['tramite'].nivel_gobierno == 'federal')
    total_estatales = sum(1 for r in recomendaciones_detalle if r['tramite'].nivel_gobierno == 'estatal')
    total_municipales = sum(1 for r in recomendaciones_detalle if r['tramite'].nivel_gobierno == 'municipal')
    total_tramites = len(recomendaciones_detalle)
    
    paginator = Paginator(recomendaciones_filtradas, 20)
    page = request.GET.get('page', 1)
    
    try:
        recomendaciones_page = paginator.page(page)
    except PageNotAnInteger:
        recomendaciones_page = paginator.page(1)
    except EmptyPage:
        recomendaciones_page = paginator.page(paginator.num_pages)
    
    try:
        municipio_info = Municipio.objects.get(nombre=formulario.municipio)
    except Municipio.DoesNotExist:
        municipio_info = None
    
    context = {
        'formulario': formulario,
        'municipio_info': municipio_info,
        'recomendaciones_page': recomendaciones_page,
        'total_tramites': total_tramites,
        'total_federales': total_federales,
        'total_estatales': total_estatales,
        'total_municipales': total_municipales,
        'nivel_filter': nivel_filter,
        'paginator': paginator,
    }
    return render(request, 'ruta_emprendedor/resultados_formulario.html', context)


def get_formulario_o_crear(usuario):
    try:
        return FormularioEmprendedor.objects.get(usuario=usuario)
    except FormularioEmprendedor.DoesNotExist:
        return FormularioEmprendedor.objects.create(usuario=usuario)


def get_paso_form(paso):
    from .forms import (
        Paso1DatosGeneralesForm, Paso2EmpresaForm,
        Paso3InfraestructuraForm, Paso4OperacionForm, Paso5AmbientalForm
    )
    
    forms_mapping = {
        1: Paso1DatosGeneralesForm,
        2: Paso2EmpresaForm,
        3: Paso3InfraestructuraForm,
        4: Paso4OperacionForm,
        5: Paso5AmbientalForm,
    }
    return forms_mapping.get(paso)


@login_required(login_url='login')
def preseleccion_tramites(request):
    """Vista de preselección de trámites - VERSIÓN CON V2"""
    from .models import FormularioEmprendedor
    from apps.tramites.models import AsignacionTramite
    
    try:
        formulario = FormularioEmprendedor.objects.get(usuario=request.user, completado=True)
    except FormularioEmprendedor.DoesNotExist:
        messages.warning(request, 'Primero completa el formulario')
        return redirect('ruta_emprendedor:formulario_emprendedor')
    
    # ========== USAR MOTOR V2 ==========
    motor = MotorRecomendacionesV2(formulario)
    recomendaciones_detalle = motor.get_recomendaciones_con_detalle(limite=50)
    
    tramites_agrupados = {
        'federal': [],
        'estatal': [],
        'municipal': []
    }
    
    perfil_inversionista = request.user.perfil.perfil_inversionista if hasattr(request.user, 'perfil') else None
    
    for item in recomendaciones_detalle:
        t = item['tramite']
        nivel = t.nivel_gobierno.lower() if t.nivel_gobierno else 'estatal'
        if nivel in tramites_agrupados:
            seleccionado = False
            if perfil_inversionista:
                seleccionado = AsignacionTramite.objects.filter(
                    inversionista=perfil_inversionista,
                    tramite=t,
                    estado__in=['pendiente', 'en_proceso']
                ).exists()
            
            tramites_agrupados[nivel].append({
                'tramite': t,
                'seleccionado': seleccionado,
                'peso': item['peso'],
                'razones': item['razones'],
                'prioridad': item['prioridad'],
            })
    
    context = {
        'formulario': formulario,
        'tramites_agrupados': tramites_agrupados,
        'total_recomendados': len(recomendaciones_detalle),
        'total_federales': len(tramites_agrupados['federal']),
        'total_estatales': len(tramites_agrupados['estatal']),
        'total_municipales': len(tramites_agrupados['municipal']),
    }
    return render(request, 'ruta_emprendedor/preseleccion_tramites.html', context)


@login_required(login_url='login')
def guardar_preseleccion(request):
    if request.method != 'POST':
        return redirect('ruta_emprendedor:preseleccion_tramites')
    
    from apps.tramites.models import AsignacionTramite
    from apps.core.models import PerfilUsuario
    
    try:
        perfil = request.user.perfil
        perfil_inversionista = perfil.perfil_inversionista
    except (PerfilUsuario.DoesNotExist, AttributeError):
        messages.error(request, 'Error al cargar tu perfil')
        return redirect('ruta_emprendedor:preseleccion_tramites')
    
    tramites_ids = request.POST.getlist('tramites_seleccionados')
    
    if not tramites_ids:
        messages.warning(request, 'Selecciona al menos un trámite para continuar')
        return redirect('ruta_emprendedor:preseleccion_tramites')
    
    tramites = Tramite.objects.filter(id__in=tramites_ids, active=True)
    
    creados = 0
    for tramite in tramites:
        asignacion, created = AsignacionTramite.objects.get_or_create(
            inversionista=perfil_inversionista,
            tramite=tramite,
            defaults={
                'estado': 'pendiente',
                'prioridad': 2,
                'puntaje_relevancia': 50,
            }
        )
        if created:
            creados += 1
    
    messages.success(request, f'✅ {creados} trámites agregados a tu ruta')
    return redirect('ruta_emprendedor:dashboard')


# apps/ruta_emprendedor/views.py

@login_required(login_url='login')
def mi_expediente(request):
    """Expediente del emprendedor - ORDEN CORRECTO PARA EMPRESARIO"""
    from apps.tramites.models import AsignacionTramite
    from apps.core.models import PerfilUsuario

    try:
        perfil = request.user.perfil
        perfil_inversionista = perfil.perfil_inversionista
    except (PerfilUsuario.DoesNotExist, AttributeError):
        messages.warning(request, 'Completa tu perfil primero')
        return redirect('ruta_emprendedor:formulario_emprendedor')

    asignaciones = AsignacionTramite.objects.filter(
        inversionista=perfil_inversionista
    ).select_related('tramite')

    # ============================================================
    # ORDEN CORRECTO PARA EMPRESARIO (Flujo normal en México)
    # ============================================================
    # 1. Constitución legal
    # 2. Fiscal (RFC, e.firma, RESICO)
    # 3. Registro Público de Comercio
    # 4. Estatales (Padrón, Libertad de Gravamen)
    # 5. Municipales (Licencia, Uso de Suelo, Alineamiento, etc.)
    # 6. Laborales (IMSS, INFONAVIT)
    # 7. Ambientales
    # 8. Otros

    orden_tramites = {
        'constitucion': 1,
        'fiscal_rfc': 2,
        'fiscal_efirma': 3,
        'registro_publico': 4,
        'estatal_padron': 5,
        'estatal_libertad': 6,
        'municipal_licencia': 7,
        'municipal_uso_suelo': 8,
        'municipal_alineamiento': 9,
        'municipal_ambiental': 10,
        'municipal_proteccion_civil': 11,
        'municipal_construccion': 12,
        'laboral_imss': 13,
        'laboral_infonavit': 14,
        'ambiental': 15,
        'otros': 99,
    }

    def get_orden_tramite(tramite):
        nombre = tramite.nombre.lower()
        homoclave = tramite.homoclave.lower()
        
        # Constitución
        if 'acta constitutiva' in nombre or 'constitución de empresa' in nombre:
            return orden_tramites['constitucion']
        
        # Fiscal - RFC
        if 'rfc' in nombre or 'registro federal de contribuyentes' in nombre:
            return orden_tramites['fiscal_rfc']
        
        # Fiscal - e.firma
        if 'e.firma' in nombre or 'firma electrónica' in nombre:
            return orden_tramites['fiscal_efirma']
        
        # Fiscal - RESICO
        if 'resico' in nombre or 'régimen simplificado' in nombre:
            return orden_tramites['fiscal_rfc']
        
        # Registro Público de Comercio
        if 'registro público de comercio' in nombre:
            return orden_tramites['registro_publico']
        
        # Estatal - Padrón
        if 'padrón de contribuyentes estatales' in nombre:
            return orden_tramites['estatal_padron']
        
        # Estatal - Libertad de Gravamen
        if 'libertad de gravamen' in nombre:
            return orden_tramites['estatal_libertad']
        
        # Municipal - Licencia de Funcionamiento
        if 'licencia de funcionamiento' in nombre or 'factibilidad' in nombre:
            return orden_tramites['municipal_licencia']
        
        # Municipal - Uso de Suelo
        if 'uso de suelo' in nombre or 'factibilidad de uso' in nombre:
            return orden_tramites['municipal_uso_suelo']
        
        # Municipal - Alineamiento
        if 'alineamiento' in nombre or 'número oficial' in nombre:
            return orden_tramites['municipal_alineamiento']
        
        # Municipal - Ambiental
        if 'no alteración al medio ambiente' in nombre or 'entorno ecológico' in nombre:
            return orden_tramites['municipal_ambiental']
        
        # Municipal - Protección Civil
        if 'seguridad y protección' in nombre or 'protección civil' in nombre:
            return orden_tramites['municipal_proteccion_civil']
        
        # Municipal - Construcción
        if 'construcción' in nombre or 'construccion' in nombre or 'terminación de obra' in nombre:
            return orden_tramites['municipal_construccion']
        
        # Laboral - IMSS
        if 'imss' in homoclave or 'imss' in nombre:
            return orden_tramites['laboral_imss']
        
        # Laboral - INFONAVIT
        if 'infonavit' in nombre:
            return orden_tramites['laboral_infonavit']
        
        # Ambiental
        if 'emisiones' in nombre or 'residuos' in nombre or 'impacto ambiental' in nombre:
            return orden_tramites['ambiental']
        
        return orden_tramites['otros']

    # Construir lista con orden
    tramites_list = []
    for asignacion in asignaciones:
        tramite = asignacion.tramite
        orden = get_orden_tramite(tramite)
        
        tramites_list.append({
            'asignacion': asignacion,
            'tramite': tramite,
            'orden': orden,
            'estado': asignacion.estado,
            'puntaje': asignacion.puntaje_relevancia,
            'razones': asignacion.razones_asignacion.get('razones', []) if asignacion.razones_asignacion else [],
        })

    # Ordenar por orden
    tramites_list.sort(key=lambda x: x['orden'])

    # Asignar número secuencial
    for idx, item in enumerate(tramites_list, 1):
        item['numero'] = idx

    # Agrupar por nivel
    tramites_agrupados = {
        'federal': [],
        'estatal': [],
        'municipal': []
    }

    for item in tramites_list:
        tramite = item['tramite']
        nivel = tramite.nivel_gobierno.lower() if tramite.nivel_gobierno else 'estatal'
        if nivel in tramites_agrupados:
            tramites_agrupados[nivel].append(item)

    total = len(tramites_list)
    completados = sum(1 for t in tramites_list if t['estado'] == 'completado')
    en_progreso = sum(1 for t in tramites_list if t['estado'] == 'en_proceso')
    pendientes = sum(1 for t in tramites_list if t['estado'] == 'pendiente')

    context = {
        'tramites_agrupados': tramites_agrupados,
        'tramites_list': tramites_list,
        'total_tramites': total,
        'total_federales': len(tramites_agrupados['federal']),
        'total_estatales': len(tramites_agrupados['estatal']),
        'total_municipales': len(tramites_agrupados['municipal']),
        'completados': completados,
        'en_progreso': en_progreso,
        'pendientes': pendientes,
        'porcentaje': int((completados / total * 100)) if total > 0 else 0,
        'perfil': perfil_inversionista,
    }
    return render(request, 'ruta_emprendedor/mi_expediente.html', context)


@login_required(login_url='login')
def buscar_agregar_tramites(request):
    from apps.tramites.models import Tramite, AsignacionTramite
    from apps.core.models import PerfilUsuario
    from django.db.models import Q
    
    try:
        perfil = request.user.perfil
        perfil_inversionista = perfil.perfil_inversionista
    except (PerfilUsuario.DoesNotExist, AttributeError):
        messages.warning(request, 'Completa tu perfil primero')
        return redirect('ruta_emprendedor:formulario_emprendedor')
    
    asignados_ids = AsignacionTramite.objects.filter(
        inversionista=perfil_inversionista
    ).values_list('tramite_id', flat=True)
    
    search = request.GET.get('search', '')
    nivel = request.GET.get('nivel', '')
    
    tramites = Tramite.objects.filter(activo=True).exclude(id__in=asignados_ids)
    
    if perfil_inversionista.municipio:
        tramites = tramites.filter(
            Q(nivel_gobierno='federal') |
            Q(nivel_gobierno='estatal') |
            Q(nivel_gobierno='municipal', municipio__iexact=perfil_inversionista.municipio)
        )
    else:
        tramites = tramites.filter(
            Q(nivel_gobierno='federal') |
            Q(nivel_gobierno='estatal')
        )
    
    if nivel:
        if nivel.lower() == 'federal':
            tramites = tramites.filter(nivel_gobierno='federal')
        elif nivel.lower() == 'estatal':
            tramites = tramites.filter(nivel_gobierno='estatal')
        elif nivel.lower() == 'municipal':
            tramites = tramites.filter(
                nivel_gobierno='municipal',
                municipio__iexact=perfil_inversionista.municipio
            )
    
    if search:
        tramites = tramites.filter(
            Q(nombre__icontains=search) |
            Q(dependencia__icontains=search)
        )
    
    paginator = Paginator(tramites.order_by('nombre'), 20)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    federales_count = Tramite.objects.filter(
        activo=True,
        nivel_gobierno='federal'
    ).exclude(id__in=asignados_ids).count()
    
    estatales_count = Tramite.objects.filter(
        activo=True,
        nivel_gobierno='estatal'
    ).exclude(id__in=asignados_ids).count()
    
    municipales_count = 0
    if perfil_inversionista.municipio:
        municipales_count = Tramite.objects.filter(
            activo=True,
            nivel_gobierno='municipal',
            municipio__iexact=perfil_inversionista.municipio
        ).exclude(id__in=asignados_ids).count()
    
    context = {
        'tramites': page_obj,
        'page_obj': page_obj,
        'search': search,
        'nivel_selected': nivel,
        'total_resultados': tramites.count(),
        'municipio_usuario': perfil_inversionista.municipio,
        'federales_count': federales_count,
        'estatales_count': estatales_count,
        'municipales_count': municipales_count,
        'total_count': federales_count + estatales_count + municipales_count,
    }
    return render(request, 'ruta_emprendedor/buscar_agregar_tramites.html', context)


@login_required(login_url='login')
def api_actualizar_estado_tramite(request, tramite_id):
    from apps.tramites.models import AsignacionTramite
    from apps.core.models import PerfilUsuario
    from django.http import JsonResponse
    import json
    
    if request.method != 'POST':
        return JsonResponse({'error': 'Método no permitido'}, status=405)
    
    try:
        perfil = request.user.perfil
        perfil_inversionista = perfil.perfil_inversionista
    except (PerfilUsuario.DoesNotExist, AttributeError):
        return JsonResponse({'error': 'Perfil no encontrado'}, status=404)
    
    try:
        data = json.loads(request.body)
        nuevo_estado = data.get('estado', 'pendiente')
    except:
        return JsonResponse({'error': 'Datos inválidos'}, status=400)
    
    asignacion = get_object_or_404(
        AsignacionTramite,
        inversionista=perfil_inversionista,
        tramite_id=tramite_id
    )
    
    asignacion.estado = nuevo_estado
    if nuevo_estado == 'completado':
        asignacion.fecha_completado = timezone.now()
    else:
        asignacion.fecha_completado = None
    
    asignacion.save()
    
    return JsonResponse({
        'success': True,
        'estado': nuevo_estado,
        'mensaje': f'Trámite actualizado a {nuevo_estado}'
    })


@login_required(login_url='login')
def agregar_tramite_expediente(request, tramite_id):
    from apps.tramites.models import Tramite, AsignacionTramite
    from apps.core.models import PerfilUsuario
    
    if request.method != 'POST':
        return redirect('ruta_emprendedor:buscar_agregar_tramites')
    
    try:
        perfil = request.user.perfil
        perfil_inversionista = perfil.perfil_inversionista
    except (PerfilUsuario.DoesNotExist, AttributeError):
        messages.error(request, 'Error al cargar tu perfil')
        return redirect('ruta_emprendedor:buscar_agregar_tramites')
    
    tramite = get_object_or_404(Tramite, id=tramite_id, activo=True)
    
    asignacion, created = AsignacionTramite.objects.get_or_create(
        inversionista=perfil_inversionista,
        tramite=tramite,
        defaults={
            'estado': 'pendiente',
            'prioridad': 2,
            'puntaje_relevancia': 50,
        }
    )
    
    if created:
        messages.success(request, f'✅ "{tramite.nombre}" agregado a tu expediente')
    else:
        messages.info(request, f'ℹ️ "{tramite.nombre}" ya estaba en tu expediente')
    
    return redirect('ruta_emprendedor:mi_expediente')


@login_required(login_url='login')
def eliminar_tramite_expediente(request, tramite_id):
    from apps.tramites.models import AsignacionTramite
    from apps.core.models import PerfilUsuario
    
    if request.method != 'POST':
        return redirect('ruta_emprendedor:mi_expediente')
    
    try:
        perfil = request.user.perfil
        perfil_inversionista = perfil.perfil_inversionista
    except (PerfilUsuario.DoesNotExist, AttributeError):
        messages.error(request, 'Error al cargar tu perfil')
        return redirect('ruta_emprendedor:mi_expediente')
    
    asignacion = get_object_or_404(
        AsignacionTramite,
        inversionista=perfil_inversionista,
        tramite_id=tramite_id
    )
    
    nombre_tramite = asignacion.tramite.nombre
    asignacion.delete()
    messages.success(request, f'🗑️ "{nombre_tramite}" eliminado de tu expediente')
    
    return redirect('ruta_emprendedor:mi_expediente')


@login_required(login_url='login')
def api_tramite_detalle(request, tramite_id):
    from django.http import JsonResponse
    from apps.tramites.models import Tramite
    from apps.tramites.models import AsignacionTramite
    from apps.core.models import PerfilUsuario
    
    try:
        tramite = Tramite.objects.get(id=tramite_id, activo=True)
        
        estado = 'pendiente'
        try:
            perfil = request.user.perfil
            perfil_inversionista = perfil.perfil_inversionista
            if perfil_inversionista:
                asignacion = AsignacionTramite.objects.get(
                    inversionista=perfil_inversionista,
                    tramite_id=tramite_id
                )
                estado = asignacion.estado
        except (PerfilUsuario.DoesNotExist, AttributeError, AsignacionTramite.DoesNotExist):
            pass
        
        data = {
            'success': True,
            'tramite': {
                'id': tramite.id,
                'nombre': tramite.nombre,
                'dependencia': tramite.dependencia,
                'nivel_gobierno': tramite.nivel_gobierno or 'estatal',
                'municipio': tramite.municipio or '',
                'direccion': tramite.direccion or '',
                'telefono': tramite.telefono or '',
                'url_tramite': tramite.url_tramite or '',
                'descripcion_ciudadana': tramite.descripcion_ciudadana or 'Información del trámite disponible en el portal oficial.',
                'estado': estado,
            }
        }
        return JsonResponse(data)
        
    except Tramite.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Trámite no encontrado'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)