from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from apps.municipios.models import Municipio

class ServicioCita(models.Model):
    """Servicios disponibles para agendar cita"""
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    duracion_minutos = models.PositiveIntegerField(default=30)
    activo = models.BooleanField(default=True)
    
    def __str__(self):
        return self.nombre

class Cita(models.Model):
    """Modelo principal de citas"""
    
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente de confirmar'),
        ('confirmada', 'Confirmada'),
        ('cancelada', 'Cancelada'),
        ('completada', 'Completada'),
        ('no_asistio', 'No asistió'),
    ]
    
    # ===== DATOS DEL USUARIO =====
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='citas', null=True, blank=True)
    nombre = models.CharField(max_length=200)
    email = models.EmailField()
    telefono = models.CharField(max_length=20)
    
    # ===== DATOS DE LA CITA =====
    servicio = models.ForeignKey(ServicioCita, on_delete=models.CASCADE, null=True, blank=True)
    municipio = models.ForeignKey(Municipio, on_delete=models.SET_NULL, null=True, blank=True)
    fecha = models.DateField()
    hora = models.TimeField()
    duracion_minutos = models.PositiveIntegerField(default=30)
    
    # ===== INFORMACIÓN ADICIONAL =====
    descripcion = models.TextField(blank=True, help_text="Describe brevemente el motivo de tu cita")
    empresa = models.CharField(max_length=200, blank=True, help_text="Nombre de tu empresa o proyecto")
    
    # ===== ESTADO Y SEGUIMIENTO =====
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='pendiente')
    notas_internas = models.TextField(blank=True, help_text="Notas para uso interno del equipo")
    
    # ===== FECHAS =====
    fecha_solicitud = models.DateTimeField(auto_now_add=True)
    fecha_confirmacion = models.DateTimeField(null=True, blank=True)
    fecha_cancelacion = models.DateTimeField(null=True, blank=True)
    fecha_completado = models.DateTimeField(null=True, blank=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-fecha', '-hora']
        indexes = [
            models.Index(fields=['estado', 'fecha']),
            models.Index(fields=['usuario', 'estado']),
        ]
    
    def __str__(self):
        return f"{self.nombre} - {self.fecha} {self.hora}"
    
    @property
    def estado_display(self):
        return dict(self.ESTADO_CHOICES).get(self.estado, self.estado)
    
    def confirmar(self):
        self.estado = 'confirmada'
        self.fecha_confirmacion = timezone.now()
        self.save()
    
    def cancelar(self):
        self.estado = 'cancelada'
        self.fecha_cancelacion = timezone.now()
        self.save()
    
    def completar(self):
        self.estado = 'completada'
        self.fecha_completado = timezone.now()
        self.save()
    
    @property
    def esta_pendiente(self):
        return self.estado == 'pendiente'
    
    @property
    def esta_confirmada(self):
        return self.estado == 'confirmada'
    
    @property
    def esta_cancelada(self):
        return self.estado == 'cancelada'
    
    @property
    def esta_completada(self):
        return self.estado == 'completada'


class HorarioAtencion(models.Model):
    """Horarios de atención para citas"""
    
    DIA_CHOICES = [
        (0, 'Lunes'),
        (1, 'Martes'),
        (2, 'Miércoles'),
        (3, 'Jueves'),
        (4, 'Viernes'),
        (5, 'Sábado'),
        (6, 'Domingo'),
    ]
    
    dia_semana = models.IntegerField(choices=DIA_CHOICES)
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    intervalo_minutos = models.PositiveIntegerField(default=30)
    activo = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['dia_semana', 'hora_inicio']
        unique_together = ['dia_semana', 'hora_inicio']
    
    def __str__(self):
        dias = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
        return f"{dias[self.dia_semana]} - {self.hora_inicio.strftime('%H:%M')} a {self.hora_fin.strftime('%H:%M')}"