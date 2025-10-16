"""
Serializers for ads app
"""

from rest_framework import serializers
from .models import Ad, AdClick


class AdSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Ad
        fields = (
            'id', 'title', 'caption', 'image', 'image_url',
            'link', 'impressions', 'clicks', 'created_at'
        )
        read_only_fields = ('id', 'impressions', 'clicks', 'created_at')
    
    def get_image_url(self, obj):
        if obj.image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None


class AdClickSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdClick
        fields = ('id', 'ad', 'user', 'clicked_at', 'ip_address')
        read_only_fields = ('id', 'clicked_at')