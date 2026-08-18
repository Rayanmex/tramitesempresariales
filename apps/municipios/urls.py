from django.urls import path
from . import views

app_name = 'municipios'

urlpatterns = [
    path('', views.home, name='home'),
    path('mapa-3d/', views.mapa_3d, name='mapa_3d'),  # ← Esta es la línea que necesitas
    path('municipio/<str:nombre>/', views.detalle_municipio, name='detalle_municipio'),
    path('api/municipio/<int:id>/', views.api_municipio, name='api_municipio'),
    path('dashboard/', views.listar_municipios, name='dashboard_municipios'),
    path('dashboard/crear/', views.crear_municipio, name='crear_municipio'),
    path('dashboard/editar/<int:municipio_id>/', views.editar_municipio, name='editar_municipio'),
    path('dashboard/eliminar/<int:municipio_id>/', views.eliminar_municipio, name='eliminar_municipio'),

]