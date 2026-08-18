from django.urls import path
from . import views

app_name = 'ruta_emprendedor'

urlpatterns = [
    # Landing page
    path('', views.landing, name='landing'),
    
    # Registro rápido
    path('registro/', views.registro_rapido, name='registro_rapido'),
    
    # Inicio de ruta
    path('iniciar/', views.iniciar_ruta, name='iniciar_ruta'),
    
    # Formulario de perfil
    
    
    # Formulario por pasos
    path('formulario-emprendedor/', views.formulario_emprendedor, name='formulario_emprendedor'),
    path('formulario-emprendedor/paso/<int:paso>/', views.formulario_emprendedor, name='formulario_paso'),
    
    # Resultados del formulario
    path('resultados/', views.resultados_formulario, name='resultados_formulario'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Etapas
    path('etapa/<slug:etapa_slug>/', views.etapa_detalle, name='etapa_detalle'),
    
    # Trámites
    path('tramite/<slug:tramite_slug>/', views.tramite_detalle, name='tramite_detalle'),
    path('tramite/<slug:tramite_slug>/actualizar/', views.actualizar_progreso, name='actualizar_progreso'),
    
    # API
    path('api/progreso/<slug:tramite_slug>/', views.api_actualizar_progreso, name='api_actualizar_progreso'),
    path('api/actualizar-estado-tramite/<int:tramite_id>/', views.api_actualizar_estado_tramite, name='api_actualizar_estado_tramite'),  # <--- Nueva
    
    # Preselección
    path('preseleccion/', views.preseleccion_tramites, name='preseleccion_tramites'),
    path('guardar-preseleccion/', views.guardar_preseleccion, name='guardar_preseleccion'),
    
    # Expediente
    path('mi-expediente/', views.mi_expediente, name='mi_expediente'),
    path('buscar-agregar-tramites/', views.buscar_agregar_tramites, name='buscar_agregar_tramites'),
    path('agregar-tramite/<int:tramite_id>/', views.agregar_tramite_expediente, name='agregar_tramite_expediente'),
    path('eliminar-tramite/<int:tramite_id>/', views.eliminar_tramite_expediente, name='eliminar_tramite_expediente'),

    # En ruta_emprendedor/urls.py
    path('api/tramite/<int:tramite_id>/', views.api_tramite_detalle, name='api_tramite_detalle'),
]