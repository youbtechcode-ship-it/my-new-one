"""
Serializers for notifications app
"""

from rest_framework import serializers
from .models import Notification
from authentication.serializers import UserSerializer


class NotificationSerializer(serializers.ModelSerializer):
    from_user = UserSerializer(read_only=True)
    
    class Meta:
        model = Notification
        fields = (
            'id', 'notification_type', 'title', 'message',
            'from_user', 'post_id', 'comment_id', 'message_id',
            'is_read', 'created_at'
        )
        read_only_fields = ('id', 'created_at')
    
    def get_post_id(self, obj):
        return obj.post.id if obj.post else None
    
    def get_comment_id(self, obj):
        return obj.comment.id if obj.comment else None
    
    def get_message_id(self, obj):
        return obj.message_obj.id if obj.message_obj else None


class NotificationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ('notification_type', 'title', 'message', 'from_user', 'post', 'comment', 'message_obj')
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)