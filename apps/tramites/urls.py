 # apps/tramites/urls.py
from django.urls import path
from . import views

app_name = 'tramites'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('lista/', views.lista_tramites, name='lista_tramites'),
    path('detalle/<str:homoclave>/', views.detalle_tramite, name='detalle_tramite'),
    path('analitica/', views.analitica_tramites, name='analitica'),
    path('onboarding/', views.onboarding_inversionista, name='onboarding'),
    path('mis-tramites/', views.mis_tramites, name='mis_tramites'),
    # API para matching (si necesitas endpoints)
    path('api/match/', views.api_match_tramites, name='api_match'),
]