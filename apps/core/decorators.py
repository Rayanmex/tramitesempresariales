from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth import REDIRECT_FIELD_NAME
from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps

def admin_required(function=None, redirect_field_name=REDIRECT_FIELD_NAME, login_url='login'):
    """
    Decorador que verifica si el usuario tiene rol de admin o superadmin
    """
    def check_admin(user):
        if not user.is_authenticated:
            return False
        try:
            return hasattr(user, 'perfil') and user.perfil.es_admin()
        except:
            return False
    
    actual_decorator = user_passes_test(
        check_admin,
        login_url=login_url,
        redirect_field_name=redirect_field_name
    )
    
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Debes iniciar sesión para acceder a esta página.')
                return redirect('login')
            
            try:
                if not (request.user.is_staff or (hasattr(request.user, 'perfil') and request.user.perfil.es_admin())):
                    messages.error(request, '⛔ No tienes permisos para acceder al panel de administración.')
                    
                    # Redirigir según el tipo de usuario
                    if hasattr(request.user, 'perfil') and request.user.perfil.es_empresario():
                        return redirect('empresario_dashboard')
                    return redirect('info_general:inicio')
            except:
                messages.error(request, '⛔ No tienes permisos para acceder al panel de administración.')
                return redirect('info_general:inicio')
            
            return view_func(request, *args, **kwargs)
        return wrapper
    
    if function:
        return decorator(function)
    return decorator


def superadmin_required(function=None, redirect_field_name=REDIRECT_FIELD_NAME, login_url='login'):
    """
    Decorador que verifica si el usuario es superadmin
    """
    actual_decorator = user_passes_test(
        lambda u: u.is_authenticated and hasattr(u, 'perfil') and u.perfil.es_superadmin(),
        login_url=login_url,
        redirect_field_name=redirect_field_name
    )
    if function:
        return actual_decorator(function)
    return actual_decorator


def empresario_required(function=None, redirect_field_name=REDIRECT_FIELD_NAME, login_url='login'):
    """
    Decorador que verifica si el usuario es empresario
    """
    def check_empresario(user):
        if not user.is_authenticated:
            return False
        try:
            return hasattr(user, 'perfil') and user.perfil.es_empresario()
        except:
            return False
    
    actual_decorator = user_passes_test(
        check_empresario,
        login_url=login_url,
        redirect_field_name=redirect_field_name
    )
    
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Debes iniciar sesión para acceder a esta página.')
                return redirect('login')
            
            try:
                if not (hasattr(request.user, 'perfil') and request.user.perfil.es_empresario()):
                    messages.error(request, '⛔ No tienes permisos de empresario para acceder a esta página.')
                    return redirect('info_general:inicio')
            except:
                messages.error(request, '⛔ No tienes permisos de empresario para acceder a esta página.')
                return redirect('info_general:inicio')
            
            return view_func(request, *args, **kwargs)
        return wrapper
    
    if function:
        return decorator(function)
    return decorator


def staff_member_required_custom(function=None, login_url='login'):
    """
    Decorador personalizado para verificar que el usuario es staff/admin
    (sin redirigir al admin de Django)
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Debes iniciar sesión para acceder a esta página.')
                return redirect(login_url)
            
            if not request.user.is_staff:
                messages.error(request, '⛔ No tienes permisos para acceder a esta página.')
                return redirect('info_general:inicio')
            
            return view_func(request, *args, **kwargs)
        return wrapper
    
    if function:
        return decorator(function)
    return decorator