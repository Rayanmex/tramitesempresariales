from django.db import models

class EstadoTabasco(models.Model):
    nombre = models.CharField(max_length=100, default='Tabasco')
    descripcion = models.TextField()
    poblacion = models.IntegerField()
    superficie_km2 = models.DecimalField(max_digits=10, decimal_places=2)
    capital = models.CharField(max_length=100)
    lema = models.CharField(max_length=200, blank=True)
    pib_millones = models.DecimalField(max_digits=15, decimal_places=2)
    ief_inversiones = models.DecimalField(max_digits=15, decimal_places=2, help_text="Inversión Extranjera")
    exportaciones = models.DecimalField(max_digits=15, decimal_places=2)
    
    def __str__(self):
        return self.nombre



class Municipio(models.Model):
    # ========== DATOS GENERALES ==========
    nombre = models.CharField(max_length=100)
    cabecera_municipal = models.CharField(max_length=100)
    superficie_km2 = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    participacion_territorial = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="% del territorio estatal")
    numero_localidades = models.IntegerField(null=True, blank=True)
    
    # ========== DATOS DE POBLACIÓN ==========
    poblacion = models.IntegerField()
    ranking_poblacion = models.IntegerField(null=True, blank=True, help_text="Ranking estatal por población")
    densidad_poblacional = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="hab/km²")
    crecimiento_poblacional = models.DecimalField(max_digits=5, decimal_places=3, null=True, blank=True, help_text="Crecimiento 2010-2020")
    participacion_poblacion_estatal = models.DecimalField(max_digits=5, decimal_places=3, null=True, blank=True, help_text="% de la población estatal")
    viviendas = models.IntegerField(null=True, blank=True)
    pea = models.IntegerField(null=True, blank=True, help_text="Población Económicamente Activa")
    
    # ========== ECONOMÍA ==========
    actividad_economica_principal = models.TextField(blank=True, help_text="Principales actividades económicas")
    unidades_economicas = models.IntegerField(null=True, blank=True)
    participacion_unidades_economicas = models.DecimalField(max_digits=5, decimal_places=3, null=True, blank=True)
    pib_municipal = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    
    # ========== CAPITAL HUMANO ==========
    universidades = models.TextField(blank=True, help_text="Instituciones de educación superior")
    hospitales = models.TextField(blank=True, help_text="Hospitales y servicios de salud")
    
    # ========== INFRAESTRUCTURA ==========
    aeropuerto_comercial = models.BooleanField(default=False)
    aeropuerto_nombre = models.CharField(max_length=200, blank=True)
    aeropuerto_pasajeros = models.IntegerField(null=True, blank=True)
    estacion_tren_maya = models.BooleanField(default=False)
    ferrocarril_carga = models.BooleanField(default=False)
    puerto_maritimo = models.BooleanField(default=False)
    puerto_nombre = models.CharField(max_length=200, blank=True)
    
    # ========== LOGÍSTICA ==========
    distancia_villahermosa_km = models.IntegerField(null=True, blank=True)
    distancia_dos_bocas_km = models.IntegerField(null=True, blank=True)
    distancia_coatzacoalcos_km = models.IntegerField(null=True, blank=True)
    distancia_palenque_km = models.IntegerField(null=True, blank=True)
    frontera_internacional = models.BooleanField(default=False)
    conectividad_carretera = models.CharField(max_length=20, choices=[
        ('BAJA', 'Baja'),
        ('MEDIA', 'Media'),
        ('MEDIA_ALTA', 'Media-Alta'),
        ('ALTA', 'Alta'),
    ], default='MEDIA', blank=True)
    
    # ========== ENERGÍA E HIDROCARBUROS ==========
    refinería = models.BooleanField(default=False)
    refinería_nombre = models.CharField(max_length=200, blank=True)
    distancia_refineria_km = models.IntegerField(null=True, blank=True)
    produccion_petrolera = models.BooleanField(default=False)
    campos_petroleros = models.BooleanField(default=False)
    instalaciones_pemex = models.BooleanField(default=False)
    oficinas_pemex = models.BooleanField(default=False)
    nodo_energetico_estatal = models.BooleanField(default=False)
    empresas_servicios_petroleros = models.BooleanField(default=False)
    
    # ========== AGRICULTURA ==========
    actividad_agricola = models.BooleanField(default=False)
    superficie_sembrada_ha = models.IntegerField(null=True, blank=True)
    valor_produccion_agricola_mxn = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    produccion_agricola_total_ton = models.IntegerField(null=True, blank=True)
    cultivos_principales = models.TextField(blank=True, help_text="Principales cultivos")
    
    # ========== GANADERÍA ==========
    actividad_ganadera = models.BooleanField(default=False)
    inventario_bovino = models.IntegerField(null=True, blank=True)
    produccion_carne_bovina = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    produccion_leche = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    inventario_porcino = models.IntegerField(null=True, blank=True)
    inventario_avicola = models.IntegerField(null=True, blank=True)
    
    # ========== PESCA Y RECURSOS ==========
    actividad_pesquera = models.BooleanField(default=False)
    produccion_pesquera = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    litoral_maritimo = models.BooleanField(default=False)
    rios_principales = models.TextField(blank=True)
    lagunas = models.TextField(blank=True)
    
    # ========== TURISMO ==========
    atractivos_turisticos = models.TextField(blank=True, help_text="Principales atractivos turísticos")
    turismo_naturaleza = models.BooleanField(default=False)
    turismo_cultural = models.BooleanField(default=False)
    turismo_gastronomico = models.BooleanField(default=False)
    zona_arqueologica = models.BooleanField(default=False)
    pueblo_magico = models.BooleanField(default=False)
    ecoturismo = models.BooleanField(default=False)
    
    # ========== COMPETITIVIDAD ==========
    ranking_superficie = models.IntegerField(null=True, blank=True)
    ranking_agricola = models.IntegerField(null=True, blank=True)
    ranking_ganadero = models.IntegerField(null=True, blank=True)
    ranking_petrolero = models.IntegerField(null=True, blank=True)
    ranking_turistico = models.IntegerField(null=True, blank=True)
    ranking_logistico = models.IntegerField(null=True, blank=True)
    
    # ========== OPORTUNIDADES ==========
    sectores_recomendados = models.TextField(blank=True, help_text="Sectores recomendados para invertir")
    proyectos_federales = models.TextField(blank=True, help_text="Proyectos federales vinculados")
    potencial_comercio_exterior = models.TextField(blank=True)
    
    # ========== INCENTIVOS ==========
    tiene_incentivos_fiscales = models.BooleanField(default=False)
    incentivo_isr = models.CharField(max_length=100, blank=True)
    incentivo_iva = models.CharField(max_length=100, blank=True)
    
    # ========== MAPA ==========
    latitud = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitud = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    color_mapa = models.CharField(max_length=20, default="#3B82F6", help_text="Color para el municipio en el mapa")
    icono_mapa = models.CharField(max_length=10, default="🏙️", help_text="Icono emoji para el municipio")
    
    # ========== IMAGEN DEL MUNICIPIO (NUEVO) ==========
    imagen = models.ImageField(
        upload_to='municipios/', 
        null=True, 
        blank=True,
        verbose_name="Imagen del municipio",
        help_text="Imagen que se mostrará en la tarjeta del municipio"
    )
    
    # ========== METADATOS ==========
    fuente_datos = models.TextField(blank=True, help_text="Fuentes de los datos")
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.nombre
    
    @property
    def densidad_poblacion_calc(self):
        if self.poblacion and self.superficie_km2:
            return round(self.poblacion / float(self.superficie_km2), 2)
        return 0

# ... (resto de tus modelos)


class SectorEconomico(models.Model):
    nombre = models.CharField(max_length=100)
    icono = models.CharField(max_length=50, help_text="Clase de Font Awesome")
    descripcion = models.TextField()
    datos_clave = models.CharField(max_length=200)
    porcentaje_nacional = models.IntegerField(null=True, blank=True)
    
    def __str__(self):
        return self.nombre


class OportunidadInversion(models.Model):
    sector = models.ForeignKey(SectorEconomico, on_delete=models.CASCADE, related_name='oportunidades')
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField()
    requisitos = models.TextField(blank=True)
    impacto = models.CharField(max_length=200, blank=True)
    
    def __str__(self):
        return self.titulo


class VentajaCompetitiva(models.Model):
    titulo = models.CharField(max_length=100)
    descripcion = models.TextField()
    valor = models.CharField(max_length=100)
    porcentaje = models.IntegerField(help_text="Porcentaje para la barra de progreso")
    icono = models.CharField(max_length=50)
    
    def __str__(self):
        return self.titulo