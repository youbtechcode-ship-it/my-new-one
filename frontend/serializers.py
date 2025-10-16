"""
Serializers for frontend app
"""

from rest_framework import serializers
from .models import UserSettings, FeedCache, SearchHistory


class UserSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSettings
        fields = (
            'theme', 'accent_color', 'posts_per_page', 'auto_refresh',
            'show_animations', 'push_notifications', 'email_notifications',
            'sound_notifications', 'show_online_status', 'allow_direct_messages',
            'show_last_seen', 'cache_feed', 'cache_images'
        )
    
    def validate_accent_color(self, value):
        # Validate hex color format
        if not value.startswith('#') or len(value) != 7:
            raise serializers.ValidationError("Invalid color format. Use #RRGGBB format.")
        return value


class FeedCacheSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeedCache
        fields = ('cache_key', 'data', 'created_at', 'expires_at')
        read_only_fields = ('created_at',)


class SearchHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = SearchHistory
        fields = ('query', 'search_type', 'created_at')
        read_only_fields = ('created_at',)