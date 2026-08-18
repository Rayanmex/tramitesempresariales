# info_general/models.py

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
    nombre = models.CharField(max_length=100)
    cabecera_municipal = models.CharField(max_length=100)
    poblacion = models.IntegerField()
    latitud = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitud = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    
    # Datos económicos
    numero_empresas = models.IntegerField(default=0)
    pib_municipal = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    
    # Incentivos fiscales especiales
    tiene_incentivos_fiscales = models.BooleanField(default=False)
    incentivo_isr = models.CharField(max_length=100, blank=True)
    incentivo_iva = models.CharField(max_length=100, blank=True)
    
    def __str__(self):
        return self.nombre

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