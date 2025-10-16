"""
Serializers for messaging app
"""

from rest_framework import serializers
from .models import Chat, Message, TypingIndicator
from authentication.serializers import UserSerializer


class MessageSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)
    
    class Meta:
        model = Message
        fields = (
            'id', 'sender', 'text', 'is_read', 'is_delivered',
            'created_at'
        )
        read_only_fields = ('id', 'is_read', 'is_delivered', 'created_at')
    
    def validate_text(self, value):
        if len(value) > 500:
            raise serializers.ValidationError("Message text must be 500 characters or less")
        return value


class ChatSerializer(serializers.ModelSerializer):
    participants = UserSerializer(many=True, read_only=True)
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()
    other_participant = serializers.SerializerMethodField()
    
    class Meta:
        model = Chat
        fields = (
            'id', 'participants', 'last_message', 'unread_count',
            'other_participant', 'created_at', 'updated_at', 'is_active'
        )
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    def get_last_message(self, obj):
        last_msg = obj.get_last_message()
        if last_msg:
            return MessageSerializer(last_msg).data
        return None
    
    def get_unread_count(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.get_unread_count(request.user)
        return 0
    
    def get_other_participant(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            other = obj.get_other_participant(request.user)
            if other:
                return UserSerializer(other).data
        return None


class MessageCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ('text',)
    
    def validate_text(self, value):
        if len(value) > 500:
            raise serializers.ValidationError("Message text must be 500 characters or less")
        return value


class TypingIndicatorSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = TypingIndicator
        fields = ('user', 'is_typing', 'last_activity')
        read_only_fields = ('last_activity',)