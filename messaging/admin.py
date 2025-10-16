from django.contrib import admin
from .models import Chat, Message, TypingIndicator


@admin.register(Chat)
class ChatAdmin(admin.ModelAdmin):
    list_display = ('id', 'participants_list', 'is_active', 'created_at', 'updated_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('participants__username',)
    readonly_fields = ('created_at', 'updated_at')
    
    def participants_list(self, obj):
        return ', '.join([p.username for p in obj.participants.all()])
    participants_list.short_description = 'Participants'


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'chat', 'text_preview', 'is_read', 'is_delivered', 'created_at')
    list_filter = ('is_read', 'is_delivered', 'created_at')
    search_fields = ('sender__username', 'text')
    readonly_fields = ('created_at',)
    
    def text_preview(self, obj):
        return obj.text[:30] + '...' if len(obj.text) > 30 else obj.text
    text_preview.short_description = 'Message'


@admin.register(TypingIndicator)
class TypingIndicatorAdmin(admin.ModelAdmin):
    list_display = ('user', 'chat', 'is_typing', 'last_activity')
    list_filter = ('is_typing', 'last_activity')
    search_fields = ('user__username',)
    readonly_fields = ('last_activity',)
