from django.urls import path
from . import views

app_name = 'citas'

urlpatterns = [
    # URLs principales
    path('agendar/', views.agendar_cita, name='agendar_cita'),
    path('mis-citas/', views.mis_citas, name='mis_citas'),
    path('detalle/<int:cita_id>/', views.detalle_cita, name='detalle_cita'),
    path('cancelar/<int:cita_id>/', views.cancelar_cita, name='cancelar_cita'),
    path('confirmacion/<int:cita_id>/', views.confirmacion_cita, name='confirmacion_cita'),

    
    # ⬇️ APIs - CORREGIDAS ⬇️
    path('api/horarios-disponibles/', views.api_horarios_disponibles, name='api_horarios_disponibles'),
    path('api/horas-ocupadas/', views.api_horas_ocupadas, name='api_horas_ocupadas'),
    path('api/servicios/', views.api_servicios, name='api_servicios'),

    
    path('dashboard/', views.dashboard_citas, name='dashboard_citas'),
    path('confirmar/<int:cita_id>/', views.confirmar_cita, name='confirmar_cita'),
    path('rechazar/', views.rechazar_cita, name='rechazar_cita'),
  
    path('api/detalle/<int:cita_id>/', views.api_detalle_cita, name='api_detalle_cita'),


]