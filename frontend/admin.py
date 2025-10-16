from django.contrib import admin
from .models import UserSettings, FeedCache, SearchHistory


@admin.register(UserSettings)
class UserSettingsAdmin(admin.ModelAdmin):
    list_display = ('user', 'theme', 'accent_color', 'push_notifications', 'created_at')
    list_filter = ('theme', 'push_notifications', 'email_notifications', 'created_at')
    search_fields = ('user__username',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(FeedCache)
class FeedCacheAdmin(admin.ModelAdmin):
    list_display = ('user', 'cache_key', 'expires_at', 'created_at')
    list_filter = ('expires_at', 'created_at')
    search_fields = ('user__username', 'cache_key')
    readonly_fields = ('created_at',)


@admin.register(SearchHistory)
class SearchHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'query', 'search_type', 'created_at')
    list_filter = ('search_type', 'created_at')
    search_fields = ('user__username', 'query')
    readonly_fields = ('created_at',)
