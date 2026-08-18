from django.urls import path
from . import views

app_name = 'chatbot'

urlpatterns = [
    path('admin-panel/', views.admin_chat_dashboard, name='admin_dashboard'),
]