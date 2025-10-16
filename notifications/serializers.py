from rest_framework import serializers
from .models import Notification
from accounts.serializers import UserSerializer


class NotificationSerializer(serializers.ModelSerializer):
    related_user = UserSerializer(read_only=True)
    related_post = serializers.SerializerMethodField()
    
    class Meta:
        model = Notification
        fields = ('id', 'type', 'message', 'is_read', 'created_at', 'related_user', 'related_post')
        read_only_fields = ('id', 'type', 'message', 'created_at', 'related_user', 'related_post')
    
    def get_related_post(self, obj):
        if obj.related_post:
            return {
                'id': obj.related_post.id,
                'text': obj.related_post.text[:50] + '...' if len(obj.related_post.text) > 50 else obj.related_post.text,
                'image': obj.related_post.image.url if obj.related_post.image else None
            }
        return None