from django.contrib.auth.models import User
from django.db import models

class PerfilUsuario(models.Model):
    ROLES = [
        ('superadmin', 'Super Administrador'),
        ('admin', 'Administrador'),
        ('empresario', 'Empresario'),
    ]
    
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    rol = models.CharField(max_length=20, choices=ROLES, default='empresario')
    telefono = models.CharField(max_length=20, blank=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)
    
    perfil_inversionista_id = models.IntegerField(null=True, blank=True)
    
    # NUEVO: Campo para saber si ya completó el formulario
    formulario_completado = models.BooleanField(default=False)
    fecha_formulario_completado = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.usuario.username} - {self.get_rol_display()}"
    
    def es_superadmin(self):
        return self.rol == 'superadmin'
    
    def es_admin(self):
        return self.rol in ['superadmin', 'admin']
    
    def es_empresario(self):
        return self.rol == 'empresario'
    
    @property
    def perfil_inversionista(self):
        if self.perfil_inversionista_id:
            from apps.tramites.models import PerfilInversionista
            try:
                return PerfilInversionista.objects.get(id=self.perfil_inversionista_id)
            except PerfilInversionista.DoesNotExist:
                return None
        return None