"""
Serializers for posts app
"""

from rest_framework import serializers
from .models import Post, Like, Comment, Share
from authentication.serializers import UserSerializer


class PostSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    image_url = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    is_shared = serializers.SerializerMethodField()
    comments = serializers.SerializerMethodField()
    
    class Meta:
        model = Post
        fields = (
            'id', 'user', 'text', 'image', 'image_url',
            'likes_count', 'comments_count', 'shares_count',
            'is_liked', 'is_shared', 'comments',
            'created_at', 'updated_at'
        )
        read_only_fields = (
            'id', 'likes_count', 'comments_count', 'shares_count',
            'created_at', 'updated_at'
        )
    
    def get_image_url(self, obj):
        if obj.image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None
    
    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()
        return False
    
    def get_is_shared(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.shares.filter(user=request.user).exists()
        return False
    
    def get_comments(self, obj):
        # Get latest 3 comments
        comments = obj.comments.order_by('-created_at')[:3]
        return CommentSerializer(comments, many=True, context=self.context).data
    
    def validate_text(self, value):
        if len(value) > 200:
            raise serializers.ValidationError("Post text must be 200 characters or less")
        return value
    
    def create(self, validated_data):
        user = self.context['request'].user
        
        # Check if user can create post
        if not user.can_create_post():
            raise serializers.ValidationError("You can only create 2 posts per day")
        
        # Check post limit
        if user.posts.count() >= 100:
            # Delete oldest post
            oldest_post = user.posts.order_by('created_at').first()
            if oldest_post:
                oldest_post.delete()
        
        post = Post.objects.create(user=user, **validated_data)
        
        # Add XP for creating post
        from xp_system.models import XPLog
        XPLog.add_xp(
            user=user,
            action='new_post',
            xp_amount=15,
            description='Created a new post'
        )
        
        return post


class CommentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Comment
        fields = ('id', 'user', 'text', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    def validate_text(self, value):
        if len(value) > 200:
            raise serializers.ValidationError("Comment text must be 200 characters or less")
        return value


class LikeSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Like
        fields = ('id', 'user', 'created_at')
        read_only_fields = ('id', 'created_at')


class ShareSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Share
        fields = ('id', 'user', 'created_at')
        read_only_fields = ('id', 'created_at')


class PostCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ('text', 'image')
    
    def validate_text(self, value):
        if len(value) > 200:
            raise serializers.ValidationError("Post text must be 200 characters or less")
        return value
    
    def create(self, validated_data):
        user = self.context['request'].user
        
        # Check if user can create post
        if not user.can_create_post():
            raise serializers.ValidationError("You can only create 2 posts per day")
        
        # Check post limit
        if user.posts.count() >= 100:
            # Delete oldest post
            oldest_post = user.posts.order_by('created_at').first()
            if oldest_post:
                oldest_post.delete()
        
        post = Post.objects.create(user=user, **validated_data)
        
        # Add XP for creating post
        from xp_system.models import XPLog
        XPLog.add_xp(
            user=user,
            action='new_post',
            xp_amount=15,
            description='Created a new post'
        )
        
        return post


class CommentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ('text',)
    
    def validate_text(self, value):
        if len(value) > 200:
            raise serializers.ValidationError("Comment text must be 200 characters or less")
        return value
    
    def create(self, validated_data):
        post = self.context['post']
        user = self.context['request'].user
        
        comment = Comment.objects.create(
            post=post,
            user=user,
            **validated_data
        )
        
        return comment