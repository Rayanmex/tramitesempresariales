from django.apps import AppConfig

class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.core'  # <-- Cambiado de 'core' a 'apps.core'
    verbose_name = 'Core'