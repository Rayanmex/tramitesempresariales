from django.db import models

class ChatMessage(models.Model):
    user_name = models.CharField(max_length=100, verbose_name="Nombre")
    user_email = models.EmailField(blank=True, null=True, verbose_name="Email")
    user_phone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Teléfono")
    message = models.TextField(verbose_name="Mensaje")
    is_admin = models.BooleanField(default=False, verbose_name="Es admin")
    is_read = models.BooleanField(default=False, verbose_name="Leído")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="Fecha")
    
    class Meta:
        ordering = ['timestamp']
        verbose_name = "Mensaje de Chat"
        verbose_name_plural = "Mensajes de Chat"
    
    def __str__(self):
        return f"{self.user_name}: {self.message[:50]}"