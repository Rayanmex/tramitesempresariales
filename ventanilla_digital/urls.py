# ventanilla_digital/urls.py

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from apps.core.views import (
    # ⬇️ Solo las que existen ⬇️
    login_view,
    logout_view,
    registro_empresario,
    empresario_dashboard,
    empresario_tramites,
    dashboard_admin,
    dashboard_tramites,
    dashboard_crear_tramite,
    dashboard_editar_tramite,
    dashboard_eliminar_tramite,
    dashboard_empresarios,
    dashboard_municipios,
    dashboard_municipio_editar,
    dashboard_municipio_eliminar_imagen,
    # ⬇️ ELIMINA ESTAS LÍNEAS (no existen) ⬇️
    # formulario_empresarial,
    # resultados_recomendacion,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('info_general.urls')),
    
    # Autenticación
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    
    # ⬇️ ELIMINA ESTAS URLS (no tienen vista) ⬇️
    # path('formulario/', formulario_empresarial, name='formulario_empresarial'),
    # path('resultados/<int:perfil_id>/', resultados_recomendacion, name='resultados_recomendacion'),
    
    # Dashboard Empresario
    path('mi-empresa/', empresario_dashboard, name='empresario_dashboard'),
    path('mi-empresa/tramites/', empresario_tramites, name='empresario_tramites'),
    
    # Dashboard Admin
    path('dashboard/', dashboard_admin, name='dashboard_admin'),
    path('dashboard/tramites/', dashboard_tramites, name='dashboard_tramites'),
    path('dashboard/tramites/crear/', dashboard_crear_tramite, name='dashboard_crear_tramite'),
    path('dashboard/tramites/editar/<int:tramite_id>/', dashboard_editar_tramite, name='dashboard_editar_tramite'),
    path('dashboard/tramites/eliminar/<int:tramite_id>/', dashboard_eliminar_tramite, name='dashboard_eliminar_tramite'),
    path('dashboard/empresarios/', dashboard_empresarios, name='dashboard_empresarios'),
    
    # Municipios
    path('dashboard/municipios/', dashboard_municipios, name='dashboard_municipios'),
    path('dashboard/municipios/editar/<int:municipio_id>/', dashboard_municipio_editar, name='dashboard_municipio_editar'),
    path('dashboard/municipios/eliminar-imagen/<int:municipio_id>/', dashboard_municipio_eliminar_imagen, name='dashboard_municipio_eliminar_imagen'),
    
    # Ruta Emprendedor
    path('ruta-emprendedor/', include('apps.ruta_emprendedor.urls')),
    
    # Citas
    path('citas/', include('apps.citas.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)