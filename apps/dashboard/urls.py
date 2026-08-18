 
from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_home, name='home'),
    path('tramites/', views.tramite_list_admin, name='tramite_list'),
    path('catalogos/rubros/', views.catalogos_rubros, name='catalogos_rubros'),
    path('estadisticas/', views.estadisticas, name='estadisticas'),
]