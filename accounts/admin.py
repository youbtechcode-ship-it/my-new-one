from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Profile, UserSettings, Follow, XPLog, Analytics, UserDevice


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'xp', 'level', 'is_staff', 'date_joined')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'level')
    search_fields = ('username', 'email')
    ordering = ('-xp',)
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('XP & Level', {'fields': ('xp', 'level')}),
        ('Security', {'fields': ('failed_login_attempts', 'locked_until', 'last_activity')}),
    )


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'followers_count', 'following_count', 'posts_count', 'is_private')
    list_filter = ('is_private', 'created_at')
    search_fields = ('user__username', 'user__email', 'bio')
    readonly_fields = ('followers_count', 'following_count', 'posts_count')


@admin.register(UserSettings)
class UserSettingsAdmin(admin.ModelAdmin):
    list_display = ('user', 'theme', 'accent_color', 'notifications_enabled')
    list_filter = ('theme', 'notifications_enabled')


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ('follower', 'followed', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('follower__username', 'followed__username')


@admin.register(XPLog)
class XPLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'xp_gained', 'created_at')
    list_filter = ('action', 'created_at')
    search_fields = ('user__username',)
    readonly_fields = ('created_at',)


@admin.register(Analytics)
class AnalyticsAdmin(admin.ModelAdmin):
    list_display = ('user', 'posts_today', 'likes_today', 'messages_today', 'total_xp_today')
    search_fields = ('user__username',)
    readonly_fields = ('last_daily_reset',)


@admin.register(UserDevice)
class UserDeviceAdmin(admin.ModelAdmin):
    list_display = ('user', 'device_name', 'is_active', 'last_used')
    list_filter = ('is_active', 'last_used')
    search_fields = ('user__username', 'device_name')