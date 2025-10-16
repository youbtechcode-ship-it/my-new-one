from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, UserSession


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'xp', 'level', 'is_active', 'created_at')
    list_filter = ('is_active', 'is_staff', 'is_superuser', 'created_at', 'level')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-created_at',)
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('YouBGram Info', {
            'fields': ('xp', 'level', 'device_count', 'max_devices')
        }),
        ('Security', {
            'fields': ('failed_login_attempts', 'locked_until', 'last_login_ip')
        }),
        ('Settings', {
            'fields': ('is_private', 'theme', 'accent_color')
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at', 'last_activity')


@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'device_info', 'ip_address', 'created_at', 'is_active')
    list_filter = ('is_active', 'created_at')
    search_fields = ('user__username', 'ip_address')
    readonly_fields = ('created_at', 'last_activity')
