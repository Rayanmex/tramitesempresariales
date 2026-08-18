from django.urls import path
from . import views

app_name = 'info_general'

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('municipio/<str:municipio_nombre>/', views.municipio_detail, name='municipio_detalle'),
    path('municipios/comparativa/', views.comparativa_municipios, name='comparativa_municipios'),
    path('mapa/', views.mapa_interactivo, name='mapa_interactivo'),
]