"""
Serializers for XP system app
"""

from rest_framework import serializers
from .models import XPLog, XPLeaderboard


class XPLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = XPLog
        fields = (
            'id', 'action', 'xp_amount', 'description',
            'related_user', 'post', 'comment', 'created_at'
        )
        read_only_fields = ('id', 'created_at')


class XPLeaderboardSerializer(serializers.ModelSerializer):
    class Meta:
        model = XPLeaderboard
        fields = (
            'week_start', 'week_end', 'leaderboard_data',
            'created_at', 'updated_at'
        )
        read_only_fields = ('week_start', 'week_end', 'created_at', 'updated_at')


class XPStatsSerializer(serializers.Serializer):
    current_xp = serializers.IntegerField()
    current_level = serializers.IntegerField()
    xp_to_next_level = serializers.IntegerField()
    weekly_xp = serializers.ListField()
    daily_xp = serializers.IntegerField()
    daily_limit = serializers.IntegerField()
    remaining_daily_xp = serializers.IntegerField()