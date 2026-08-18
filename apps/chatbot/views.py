from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from .models import ChatMessage

@staff_member_required
def admin_chat_dashboard(request):
    """Panel de administración para ver y responder mensajes del chat"""
    messages = ChatMessage.objects.all().order_by('-timestamp')[:100]
    return render(request, 'chat/admin_dashboard.html', {'messages': messages})