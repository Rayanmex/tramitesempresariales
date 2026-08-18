from django.contrib import admin
from .models import ChatMessage

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('user_name', 'message_preview', 'is_admin', 'is_read', 'timestamp')
    list_filter = ('is_admin', 'is_read', 'timestamp')
    search_fields = ('user_name', 'user_email', 'message')
    readonly_fields = ('timestamp',)
    
    def message_preview(self, obj):
        return obj.message[:50] + '...' if len(obj.message) > 50 else obj.message
    message_preview.short_description = 'Mensaje'