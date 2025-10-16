"""
Serializers for profiles app
"""

from rest_framework import serializers
from .models import Profile, Follow
from authentication.serializers import UserSerializer


class ProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    avatar_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Profile
        fields = (
            'id', 'user', 'bio', 'avatar', 'avatar_url',
            'followers_count', 'following_count', 'posts_count',
            'total_likes_received', 'total_comments_received',
            'weekly_xp', 'created_at', 'updated_at'
        )
        read_only_fields = (
            'id', 'followers_count', 'following_count', 'posts_count',
            'total_likes_received', 'total_comments_received',
            'weekly_xp', 'created_at', 'updated_at'
        )
    
    def get_avatar_url(self, obj):
        if obj.avatar:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.avatar.url)
            return obj.avatar.url
        return None
    
    def validate_bio(self, value):
        if len(value) > 120:
            raise serializers.ValidationError("Bio must be 120 characters or less")
        return value
    
    def update(self, instance, validated_data):
        # Check if user can update profile (max 2 times per day)
        if not instance.can_update_profile():
            raise serializers.ValidationError("You can only update your profile 2 times per day")
        
        # Update last profile update time
        from django.utils import timezone
        instance.last_profile_update = timezone.now()
        
        return super().update(instance, validated_data)


class FollowSerializer(serializers.ModelSerializer):
    follower = UserSerializer(read_only=True)
    following = UserSerializer(read_only=True)
    
    class Meta:
        model = Follow
        fields = ('id', 'follower', 'following', 'created_at')
        read_only_fields = ('id', 'created_at')


class CreateFollowSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    
    def validate_user_id(self, value):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        try:
            user = User.objects.get(id=value)
            if user == self.context['request'].user:
                raise serializers.ValidationError("You cannot follow yourself")
            return value
        except User.DoesNotExist:
            raise serializers.ValidationError("User not found")
    
    def create(self, validated_data):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        follower = self.context['request'].user
        following = User.objects.get(id=validated_data['user_id'])
        
        # Check if already following
        if Follow.objects.filter(follower=follower, following=following).exists():
            raise serializers.ValidationError("You are already following this user")
        
        follow = Follow.objects.create(follower=follower, following=following)
        
        # Create notification
        from notifications.models import Notification
        Notification.create_follow_notification(follow)
        
        # Add XP for gaining follower
        from xp_system.models import XPLog
        XPLog.add_xp(
            user=following,
            action='gain_follower',
            xp_amount=5,
            description='Gained a new follower'
        )
        
        return follow


class UserSearchSerializer(serializers.Serializer):
    query = serializers.CharField(max_length=100)
    
    def validate_query(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("Search query must be at least 2 characters")
        return value.strip()