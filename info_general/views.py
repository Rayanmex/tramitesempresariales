from django.shortcuts import render
from .models import EstadoTabasco, SectorEconomico, OportunidadInversion, VentajaCompetitiva
import json
from django.db import models

def inicio(request):
    """Vista para la página de inicio (landing page)"""
    from apps.municipios.models import Municipio
    
    estado = EstadoTabasco.objects.first()
    municipios = Municipio.objects.exclude(latitud__isnull=True).exclude(longitud__isnull=True)[:6]
    sectores = SectorEconomico.objects.all()
    ventajas = VentajaCompetitiva.objects.all()
    municipios_incentivos = Municipio.objects.filter(tiene_incentivos_fiscales=True)
    
    context = {
        'estado': estado,
        'municipios': municipios,
        'sectores': sectores,
        'ventajas': ventajas,
        'municipios_incentivos': municipios_incentivos,
        'total_municipios': Municipio.objects.count(),
        'total_empresas': sum(m.unidades_economicas or 0 for m in Municipio.objects.all()),
    }
    
    return render(request, 'info_general/inicio.html', context)


def dashboard_estado(request):
    from apps.municipios.models import Municipio
    
    estado = EstadoTabasco.objects.first()
    if not estado:
        estado = crear_datos_iniciales()
    
    municipios = Municipio.objects.exclude(latitud__isnull=True).exclude(longitud__isnull=True)
    
    context = {
        'estado': estado,
        'municipios': municipios,
        'total_municipios': Municipio.objects.count(),
        'total_empresas': sum(m.numero_empresas for m in Municipio.objects.all()),
        'municipios_destacados': Municipio.objects.order_by('-numero_empresas')[:5],
        'municipios_incentivos': Municipio.objects.filter(tiene_incentivos_fiscales=True),
    }
    
    return render(request, 'dashboard/dashboard_estado.html', context)


def comparativa_municipios(request):
    """Vista para explorar municipios"""
    from apps.municipios.models import Municipio
    
    municipios = Municipio.objects.all().order_by('nombre')
    municipios_json = []
    
    for m in municipios:
        municipios_json.append({
            'id': m.id,
            'nombre': m.nombre,
            'imagen': m.imagen.url if m.imagen else None,
            'cabecera_municipal': m.cabecera_municipal,
            'poblacion': m.poblacion,
            'superficie_km2': float(m.superficie_km2) if m.superficie_km2 else None,
            'densidad_poblacional': float(m.densidad_poblacional) if m.densidad_poblacional else None,
            'ranking_poblacion': m.ranking_poblacion,
            'actividad_economica_principal': m.actividad_economica_principal,
            'produccion_petrolera': m.produccion_petrolera,
            'refinería': m.refinería,
            'instalaciones_pemex': m.instalaciones_pemex,
            'oficinas_pemex': m.oficinas_pemex,
            'nodo_energetico_estatal': m.nodo_energetico_estatal,
            'campos_petroleros': m.campos_petroleros,
            'actividad_agricola': m.actividad_agricola,
            'actividad_ganadera': m.actividad_ganadera,
            'cultivos_principales': m.cultivos_principales,
            'puerto_maritimo': m.puerto_maritimo,
            'estacion_tren_maya': m.estacion_tren_maya,
            'distancia_villahermosa_km': m.distancia_villahermosa_km,
            'distancia_dos_bocas_km': m.distancia_dos_bocas_km,
            'atractivos_turisticos': m.atractivos_turisticos,
            'zona_arqueologica': m.zona_arqueologica,
            'sectores_recomendados': m.sectores_recomendados,
            'proyectos_federales': m.proyectos_federales,
        })
    
    context = {
        'municipios': municipios,
        'total_municipios': municipios.count(),
        'total_poblacion': sum(m.poblacion for m in municipios),
        'municipios_con_energia': Municipio.objects.filter(
            models.Q(produccion_petrolera=True) | 
            models.Q(refinería=True) | 
            models.Q(instalaciones_pemex=True) |
            models.Q(oficinas_pemex=True) |
            models.Q(nodo_energetico_estatal=True) |
            models.Q(campos_petroleros=True)
        ).count(),
        'municipios_con_tren': Municipio.objects.filter(estacion_tren_maya=True).count(),
        'municipios_json': json.dumps(municipios_json),
    }
    return render(request, 'municipios/comparativa.html', context)


def municipio_detail(request, municipio_nombre):
    """Vista detallada de cada municipio"""
    from apps.municipios.models import Municipio
    
    municipio = None
    try:
        municipio = Municipio.objects.get(nombre__iexact=municipio_nombre)
    except Municipio.DoesNotExist:
        pass
    
    context = {
        'municipio': municipio,
        'nombre_municipio': municipio_nombre,
    }
    return render(request, 'municipios/detalle.html', context)


def crear_datos_iniciales():
    """Crear datos iniciales de Tabasco"""
    from apps.municipios.models import Municipio
    
    estado = EstadoTabasco.objects.create(
        nombre='Tabasco',
        descripcion='Estado ubicado en el sureste de México, con una ubicación privilegiada y un ecosistema empresarial en crecimiento.',
        poblacion=2402598,
        superficie_km2=24738,
        capital='Villahermosa',
        lema='"Todo en Tabasco parece haber sido hecho con generosidad" - Carlos Pellicer',
        pib_millones=764785,
        ief_inversiones=7786.92,
        exportaciones=179988.42
    )
    print("✓ Estado creado")
    
    municipios_data = [
        {'nombre': 'Centro', 'cabecera': 'Villahermosa', 'poblacion': 683607, 'empresas': 15000},
        {'nombre': 'Cárdenas', 'cabecera': 'Cárdenas', 'poblacion': 248845, 'empresas': 3200},
        {'nombre': 'Comalcalco', 'cabecera': 'Comalcalco', 'poblacion': 214877, 'empresas': 2800},
        {'nombre': 'Paraíso', 'cabecera': 'Paraíso', 'poblacion': 125000, 'empresas': 1800},
        {'nombre': 'Balancán', 'cabecera': 'Balancán', 'poblacion': 58000, 'empresas': 500, 'incentivos': True},
        {'nombre': 'Tenosique', 'cabecera': 'Tenosique', 'poblacion': 62000, 'empresas': 550, 'incentivos': True},
        {'nombre': 'Nacajuca', 'cabecera': 'Nacajuca', 'poblacion': 115000, 'empresas': 1100},
        {'nombre': 'Cunduacán', 'cabecera': 'Cunduacán', 'poblacion': 126416, 'empresas': 1500},
        {'nombre': 'Macuspana', 'cabecera': 'Macuspana', 'poblacion': 156000, 'empresas': 1200},
        {'nombre': 'Huimanguillo', 'cabecera': 'Huimanguillo', 'poblacion': 179000, 'empresas': 950},
        {'nombre': 'Jalpa de Méndez', 'cabecera': 'Jalpa de Méndez', 'poblacion': 91000, 'empresas': 900},
        {'nombre': 'Teapa', 'cabecera': 'Teapa', 'poblacion': 93000, 'empresas': 850},
        {'nombre': 'Centla', 'cabecera': 'Frontera', 'poblacion': 102000, 'empresas': 600},
        {'nombre': 'Jonuta', 'cabecera': 'Jonuta', 'poblacion': 30000, 'empresas': 250},
        {'nombre': 'Emiliano Zapata', 'cabecera': 'Emiliano Zapata', 'poblacion': 32000, 'empresas': 280},
        {'nombre': 'Tacotalpa', 'cabecera': 'Tacotalpa', 'poblacion': 48000, 'empresas': 400},
        {'nombre': 'Jalapa', 'cabecera': 'Jalapa', 'poblacion': 83000, 'empresas': 600},
    ]
    
    for data in municipios_data:
        Municipio.objects.create(
            nombre=data['nombre'],
            cabecera_municipal=data['cabecera'],
            poblacion=data['poblacion'],
            numero_empresas=data['empresas'],
            tiene_incentivos_fiscales=data.get('incentivos', False),
            incentivo_isr='1/3 del ISR' if data.get('incentivos') else '',
            incentivo_iva='50% del IVA' if data.get('incentivos') else ''
        )
    print(f"✓ {len(municipios_data)} municipios creados")
    
    sectores_data = [
        {'nombre': 'Energía', 'icono': 'fa-oil-can', 'descripcion': 'Petróleo, gas y energías renovables', 'datos_clave': 'Planta A3T: 230 MW', 'porcentaje_nacional': 25},
        {'nombre': 'Agroindustria', 'icono': 'fa-seedling', 'descripcion': 'Cacao, palma, plátano y más', 'datos_clave': '31% producción nacional de palma', 'porcentaje_nacional': 31},
        {'nombre': 'Logística', 'icono': 'fa-truck', 'descripcion': 'Distribución y comercio', 'datos_clave': '+70 centros de distribución', 'porcentaje_nacional': 40},
        {'nombre': 'Turismo', 'icono': 'fa-umbrella-beach', 'descripcion': 'Ecoturismo y turismo cultural', 'datos_clave': '191 km de costa', 'porcentaje_nacional': 15},
        {'nombre': 'Tecnología', 'icono': 'fa-microchip', 'descripcion': 'Industria 4.0 y software', 'datos_clave': 'Electromovilidad, semiconductores', 'porcentaje_nacional': 10},
        {'nombre': 'Pesca', 'icono': 'fa-fish', 'descripcion': 'Acuacultura y procesamiento', 'datos_clave': '29,800 ha de lagunas costeras', 'porcentaje_nacional': 8},
    ]
    
    for data in sectores_data:
        SectorEconomico.objects.create(**data)
    print(f"✓ {len(sectores_data)} sectores creados")
    
    ventajas_data = [
        {'titulo': 'Agua', 'descripcion': '34% del agua de México', 'valor': '34%', 'porcentaje': 34, 'icono': 'fa-water'},
        {'titulo': 'Gas Natural', 'descripcion': '318 millones de pies cúbicos/día', 'valor': '318 MMPCD', 'porcentaje': 85, 'icono': 'fa-fire'},
        {'titulo': 'Talento Humano', 'descripcion': '1.1M de PEA', 'valor': '1.1M', 'porcentaje': 70, 'icono': 'fa-graduation-cap'},
        {'titulo': 'Electricidad', 'descripcion': '230 MW de cogeneración', 'valor': '230 MW', 'porcentaje': 75, 'icono': 'fa-bolt'},
    ]
    
    for data in ventajas_data:
        VentajaCompetitiva.objects.create(**data)
    print(f"✓ {len(ventajas_data)} ventajas creadas")
    
    print("\n🎉 ¡Todos los datos han sido creados exitosamente!")
    
    return estado

def mapa_interactivo(request):
    return render(request, 'mapa/mapa_interactivo.html')