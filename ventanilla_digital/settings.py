"""
Django settings for ventanilla_digital project.
"""

from pathlib import Path
import os

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-q=@n5&)_2_tc9@p7j%*iu!w9)v@a^f8sm5ja#kuz*vta9j3+pm'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False  # ← CAMBIA A False en producción

# ✓ IMPORTANTE: Agrega tu dominio aquí
ALLOWED_HOSTS = [
    'chatbot-sigef.tabasco.gob.mx',
    '127.0.0.1',
    'localhost',
]

# ✓ Para producción con proxy inverso (Nginx/Apache)
USE_X_FORWARDED_HOST = True
USE_X_FORWARDED_PORT = True
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Cambia DEBUG a False (cuando estés en producción)
DEBUG = True

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'info_general',
    'apps.core',
    'apps.tramites',
    'apps.municipios', 
    'apps.ruta_emprendedor',
    'apps.citas',
    'django.contrib.humanize',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'ventanilla_digital.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# Archivos estáticos y media
STATIC_URL = '/static/'  # ← Cambia a '/static/' con slash
STATICFILES_DIRS = [BASE_DIR / 'static']
# ✓ Descomenta para producción
STATIC_ROOT = BASE_DIR / 'staticfiles'  # ← Descomenta esta línea

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

WSGI_APPLICATION = 'ventanilla_digital.wsgi.application'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
LANGUAGE_CODE = 'es-mx'
TIME_ZONE = 'America/Mexico_City'
USE_I18N = True
USE_TZ = True

# Configuraciones adicionales
APPEND_SLASH = True

# Configuración de autenticación
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'ruta_emprendedor:dashboard'
LOGOUT_REDIRECT_URL = 'inicio'

# Mensajes
from django.contrib.messages import constants as messages
MESSAGE_TAGS = {
    messages.DEBUG: 'debug',
    messages.INFO: 'info',
    messages.SUCCESS: 'success',
    messages.WARNING: 'warning',
    messages.ERROR: 'danger',
}