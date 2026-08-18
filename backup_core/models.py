from django.db import models
from django.contrib.auth.models import User

class PerfilInversionista(models.Model):
    """Perfil del inversionista para matching automático"""
    
    nombre = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    telefono = models.CharField(max_length=20, blank=True)
    
    tipo_persona = models.CharField(max_length=20, choices=[
        ('fisica', 'Persona Física'),
        ('moral', 'Persona Moral'),
    ])
    
    giro_negocio = models.CharField(max_length=200)
    sector = models.CharField(max_length=50, choices=[
        ('industrial', 'Industrial'),
        ('comercial', 'Comercial'),
        ('servicios', 'Servicios'),
        ('agropecuario', 'Agropecuario'),
        ('turismo', 'Turismo'),
        ('tecnologia', 'Tecnología'),
        ('construccion', 'Construcción'),
        ('energia', 'Energía'),
        ('cualquier', 'Cualquier sector'),
    ])
    
    tamano_empresa = models.CharField(max_length=20, choices=[
        ('micro', 'Microempresa (1-5 empleados)'),
        ('pequena', 'Pequeña empresa (6-30 empleados)'),
        ('mediana', 'Mediana empresa (31-100 empleados)'),
        ('grande', 'Gran empresa (más de 100 empleados)'),
        ('cualquier', 'Cualquier tamaño'),
    ])
    
    etapa_negocio = models.CharField(max_length=50, choices=[
        ('idea', 'Idea / Planeación'),
        ('constitucion', 'Constitución legal'),
        ('operacion', 'En operación'),
        ('expansion', 'Expansión'),
        ('cualquier', 'Cualquier etapa'),
    ])
    
    entidad = models.CharField(max_length=100, default='Tabasco')
    municipio = models.CharField(max_length=100, blank=True)
    respuestas_formulario = models.JSONField(default=dict, blank=True)
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    ultimo_match = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.nombre} - {self.giro_negocio}"


class AsignacionTramite(models.Model):
    inversionista = models.ForeignKey(PerfilInversionista, on_delete=models.CASCADE, related_name='tramites_asignados')
    tramite = models.ForeignKey('tramites.Tramite', on_delete=models.CASCADE)
    
    ESTADO = [
        ('pendiente', 'Pendiente'),
        ('en_proceso', 'En proceso'),
        ('completado', 'Completado'),
        ('no_requerido', 'No requerido'),
    ]
    estado = models.CharField(max_length=20, choices=ESTADO, default='pendiente')
    
    fecha_asignacion = models.DateTimeField(auto_now_add=True)
    fecha_inicio = models.DateTimeField(null=True, blank=True)
    fecha_completado = models.DateTimeField(null=True, blank=True)
    notas = models.TextField(blank=True)
    prioridad = models.IntegerField(default=1, help_text="1=Alta, 2=Media, 3=Baja")
    
    class Meta:
        unique_together = ['inversionista', 'tramite']
        ordering = ['prioridad', 'fecha_asignacion']
    
    def __str__(self):
        return f"{self.inversionista.nombre} - {self.tramite.nombre}"