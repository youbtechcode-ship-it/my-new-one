from rest_framework import serializers
from .models import Ad, AdClick, AdImpression


class AdSerializer(serializers.ModelSerializer):
    ctr = serializers.SerializerMethodField()
    
    class Meta:
        model = Ad
        fields = ('id', 'title', 'caption', 'image', 'link', 'is_active', 
                 'impressions', 'clicks', 'ctr', 'created_at')
        read_only_fields = ('id', 'impressions', 'clicks', 'ctr', 'created_at')
    
    def get_ctr(self, obj):
        return obj.get_ctr()


class AdClickSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdClick
        fields = ('id', 'ad', 'clicked_at', 'ip_address')
        read_only_fields = ('id', 'clicked_at')


class AdImpressionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdImpression
        fields = ('id', 'ad', 'shown_at')
        read_only_fields = ('id', 'shown_at')