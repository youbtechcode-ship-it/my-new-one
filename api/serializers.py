from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    Profile, Post, Like, Comment, Message, Notification, 
    Ad, XPLog, Analytics, Settings
)

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """User serializer"""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'xp', 'level', 'last_activity']
        read_only_fields = ['id', 'xp', 'level', 'last_activity']


class RegisterSerializer(serializers.ModelSerializer):
    """User registration serializer"""
    password = serializers.CharField(write_only=True, min_length=8)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password']
    
    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        # Create profile and settings
        Profile.objects.create(user=user)
        Settings.objects.create(user=user)
        return user


class ProfileSerializer(serializers.ModelSerializer):
    """Profile serializer"""
    user = UserSerializer(read_only=True)
    followers_count = serializers.SerializerMethodField()
    following_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Profile
        fields = [
            'id', 'user', 'bio', 'avatar', 'is_public', 
            'followers_count', 'following_count', 'created_at'
        ]
    
    def get_followers_count(self, obj):
        return obj.followers.count()
    
    def get_following_count(self, obj):
        return obj.following.count()


class PostSerializer(serializers.ModelSerializer):
    """Post serializer"""
    user = UserSerializer(read_only=True)
    is_liked = serializers.SerializerMethodField()
    
    class Meta:
        model = Post
        fields = [
            'id', 'user', 'text', 'image', 'likes_count', 
            'comments_count', 'shares_count', 'is_liked',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'likes_count', 'comments_count', 'shares_count', 'created_at', 'updated_at']
    
    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Like.objects.filter(user=request.user, post=obj).exists()
        return False


class LikeSerializer(serializers.ModelSerializer):
    """Like serializer"""
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Like
        fields = ['id', 'user', 'post', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']


class CommentSerializer(serializers.ModelSerializer):
    """Comment serializer"""
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Comment
        fields = ['id', 'user', 'post', 'text', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']


class MessageSerializer(serializers.ModelSerializer):
    """Message serializer"""
    sender = UserSerializer(read_only=True)
    receiver_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Message
        fields = [
            'id', 'sender', 'receiver', 'receiver_id', 'text', 
            'is_seen', 'is_delivered', 'created_at'
        ]
        read_only_fields = ['id', 'sender', 'receiver', 'is_seen', 'is_delivered', 'created_at']


class NotificationSerializer(serializers.ModelSerializer):
    """Notification serializer"""
    from_user = UserSerializer(read_only=True)
    
    class Meta:
        model = Notification
        fields = [
            'id', 'notification_type', 'from_user', 'post', 
            'message', 'is_read', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class AdSerializer(serializers.ModelSerializer):
    """Ad serializer"""
    class Meta:
        model = Ad
        fields = ['id', 'title', 'caption', 'image', 'link', 'created_at']
        read_only_fields = ['id', 'created_at']


class XPLogSerializer(serializers.ModelSerializer):
    """XP Log serializer"""
    class Meta:
        model = XPLog
        fields = ['id', 'action', 'xp_amount', 'created_at']
        read_only_fields = ['id', 'created_at']


class AnalyticsSerializer(serializers.ModelSerializer):
    """Analytics serializer"""
    class Meta:
        model = Analytics
        fields = ['id', 'week_start', 'weekly_xp', 'total_weekly_xp']


class SettingsSerializer(serializers.ModelSerializer):
    """Settings serializer"""
    class Meta:
        model = Settings
        fields = ['id', 'theme', 'accent_color']
