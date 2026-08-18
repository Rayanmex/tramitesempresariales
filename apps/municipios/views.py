from django.shortcuts import render
from django.http import JsonResponse
from .models import Municipio, EstadoTabasco, SectorEconomico, VentajaCompetitiva, OportunidadInversion
import json
from .forms import MunicipioForm 

def mapa_3d(request):
    """Vista del mapa 3D interactivo"""
    municipios = Municipio.objects.all()
    
    municipios_json = []
    for m in municipios:
        municipios_json.append({
            'nombre': m.nombre,
            'cabecera': m.cabecera_municipal,
            'poblacion': m.poblacion,
            'empresas': m.numero_empresas,
            'latitud': float(m.latitud) if m.latitud else 0,
            'longitud': float(m.longitud) if m.longitud else 0,
            'incentivos': m.tiene_incentivos_fiscales,
        })
    
    context = {
        'municipios_json': json.dumps(municipios_json),
    }
    return render(request, 'municipios/mapa_3d.html', context)

def home(request):
    # Datos del estado
    estado = EstadoTabasco.objects.first()
    
    # Municipios con coordenadas (para el mapa)
    municipios = Municipio.objects.all()
    municipios_con_coordenadas = [m for m in municipios if m.latitud and m.longitud]
    
    # Municipios con incentivos fiscales
    municipios_incentivos = municipios.filter(tiene_incentivos_fiscales=True)
    
    # Sectores económicos
    sectores = SectorEconomico.objects.all()
    
    # Ventajas competitivas
    ventajas = VentajaCompetitiva.objects.all()
    
    # Convertir municipios a JSON para el mapa
    municipios_json = []
    for m in municipios_con_coordenadas:
        municipios_json.append({
            'id': m.id,
            'nombre': m.nombre,
            'cabecera': m.cabecera_municipal,
            'poblacion': m.poblacion,
            'empresas': m.numero_empresas,
            'latitud': float(m.latitud),
            'longitud': float(m.longitud),
            'tiene_incentivos': m.tiene_incentivos_fiscales,
            'incentivo_isr': m.incentivo_isr,
            'incentivo_iva': m.incentivo_iva,
        })
    
    context = {
        'estado': estado,
        'municipios': municipios,
        'municipios_incentivos': municipios_incentivos,
        'municipios_json': json.dumps(municipios_json),
        'sectores': sectores,
        'ventajas': ventajas,
        'total_municipios': municipios.count(),
        'total_empresas': sum(m.numero_empresas for m in municipios),
        'total_poblacion': sum(m.poblacion for m in municipios),
    }
    return render(request, 'municipios/home.html', context)

def api_municipio(request, id):
    """API para obtener detalles de un municipio"""
    try:
        m = Municipio.objects.get(id=id)
        data = {
            'id': m.id,
            'nombre': m.nombre,
            'cabecera': m.cabecera_municipal,
            'poblacion': m.poblacion,
            'empresas': m.numero_empresas,
            'latitud': float(m.latitud) if m.latitud else None,
            'longitud': float(m.longitud) if m.longitud else None,
            'tiene_incentivos': m.tiene_incentivos_fiscales,
            'incentivo_isr': m.incentivo_isr,
            'incentivo_iva': m.incentivo_iva,
            'color_mapa': getattr(m, 'color_mapa', '#8b5cf6'),
            'icono_mapa': getattr(m, 'icono_mapa', '🏙️'),
        }
        return JsonResponse(data)
    except Municipio.DoesNotExist:
        return JsonResponse({'error': 'Municipio no encontrado'}, status=404)
    
def detalle_municipio(request, nombre):
    """Vista detalle de un municipio específico"""
    nombre_limpio = nombre.replace('-', ' ').title()
    try:
        municipio = Municipio.objects.get(nombre__iexact=nombre_limpio)
        context = {
            'municipio': municipio,
        }
    except Municipio.DoesNotExist:
        context = {
            'municipio': None,
            'error': 'Municipio no encontrado'
        }
    return render(request, 'municipios/detalle.html', context)


def editar_municipio(request, municipio_id):
    """
    Vista para editar un municipio específico
    """
    municipio = get_object_or_404(Municipio, id=municipio_id)
    
    if request.method == 'POST':
        # IMPORTANTE: Incluir request.FILES para manejar la imagen
        form = MunicipioForm(request.POST, request.FILES, instance=municipio)
        if form.is_valid():
            form.save()
            messages.success(request, f'✅ Municipio "{municipio.nombre}" actualizado correctamente')
            return redirect('dashboard_municipios')  # Ajusta según tu URL name
        else:
            messages.error(request, '❌ Error al actualizar el municipio. Verifica los datos.')
    else:
        form = MunicipioForm(instance=municipio)
    
    context = {
        'municipio': municipio,
        'form': form,
        'titulo': f'Editar {municipio.nombre}',
    }
    return render(request, 'dashboard/municipio_form.html', context)


def crear_municipio(request):
    """
    Vista para crear un nuevo municipio
    """
    if request.method == 'POST':
        form = MunicipioForm(request.POST, request.FILES)
        if form.is_valid():
            municipio = form.save()
            messages.success(request, f'✅ Municipio "{municipio.nombre}" creado correctamente')
            return redirect('dashboard_municipios')
    else:
        form = MunicipioForm()
    
    context = {
        'form': form,
        'titulo': 'Crear Nuevo Municipio',
        'municipio': None,
    }
    return render(request, 'dashboard/municipio_form.html', context)


def listar_municipios(request):
    """
    Vista para listar todos los municipios (dashboard)
    """
    municipios = Municipio.objects.all().order_by('nombre')
    context = {
        'municipios': municipios,
        'total_municipios': municipios.count(),
    }
    return render(request, 'dashboard/municipios_list.html', context)


def eliminar_municipio(request, municipio_id):
    """
    Vista para eliminar un municipio
    """
    municipio = get_object_or_404(Municipio, id=municipio_id)
    
    if request.method == 'POST':
        nombre = municipio.nombre
        # Eliminar también la imagen si existe
        if municipio.imagen:
            municipio.imagen.delete(save=False)
        municipio.delete()
        messages.success(request, f'✅ Municipio "{nombre}" eliminado correctamente')
        return redirect('dashboard_municipios')
    
    context = {
        'municipio': municipio,
    }
    return render(request, 'dashboard/municipio_confirm_delete.html', context)