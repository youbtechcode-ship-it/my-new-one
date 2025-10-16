from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User, Profile, Post, Like, Comment, Message, 
    Notification, Ad, AdClick, XPLog, Analytics, Settings, RateLimit
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'xp', 'level', 'last_activity']
    list_filter = ['level', 'last_activity']
    search_fields = ['username', 'email']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('XP & Level', {'fields': ('xp', 'level')}),
        ('Security', {'fields': ('devices', 'failed_login_attempts', 'locked_until')}),
    )


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'bio', 'is_public', 'created_at']
    list_filter = ['is_public', 'created_at']
    search_fields = ['user__username', 'bio']


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'text', 'likes_count', 'comments_count', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'text']
    readonly_fields = ['likes_count', 'comments_count', 'shares_count']


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ['user', 'post', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'post__text']


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'post', 'text', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'text']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['sender', 'receiver', 'text', 'is_seen', 'created_at']
    list_filter = ['is_seen', 'created_at']
    search_fields = ['sender__username', 'receiver__username', 'text']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'notification_type', 'message', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['user__username', 'message']


@admin.register(Ad)
class AdAdmin(admin.ModelAdmin):
    list_display = ['title', 'caption', 'link', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['title', 'caption']


@admin.register(AdClick)
class AdClickAdmin(admin.ModelAdmin):
    list_display = ['user', 'ad', 'clicked_at']
    list_filter = ['clicked_at']
    search_fields = ['user__username', 'ad__title']


@admin.register(XPLog)
class XPLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'xp_amount', 'created_at']
    list_filter = ['action', 'created_at']
    search_fields = ['user__username']


@admin.register(Analytics)
class AnalyticsAdmin(admin.ModelAdmin):
    list_display = ['user', 'week_start', 'total_weekly_xp']
    list_filter = ['week_start']
    search_fields = ['user__username']


@admin.register(Settings)
class SettingsAdmin(admin.ModelAdmin):
    list_display = ['user', 'theme', 'accent_color']
    list_filter = ['theme']
    search_fields = ['user__username']


@admin.register(RateLimit)
class RateLimitAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'count', 'date']
    list_filter = ['action', 'date']
    search_fields = ['user__username', 'action']
