from rest_framework import serializers
from .models import Post, Like, Comment, Share, Hashtag
from accounts.serializers import UserSerializer


class PostSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    image = serializers.ImageField(required=False)
    is_liked = serializers.SerializerMethodField()
    is_shared = serializers.SerializerMethodField()
    recent_comments = serializers.SerializerMethodField()
    
    class Meta:
        model = Post
        fields = ('id', 'text', 'image', 'likes_count', 'comments_count', 'shares_count',
                 'created_at', 'updated_at', 'user', 'is_liked', 'is_shared', 'recent_comments')
        read_only_fields = ('id', 'likes_count', 'comments_count', 'shares_count', 
                           'created_at', 'updated_at', 'user')
    
    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Like.objects.filter(user=request.user, post=obj).exists()
        return False
    
    def get_is_shared(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Share.objects.filter(user=request.user, post=obj).exists()
        return False
    
    def get_recent_comments(self, obj):
        recent_comments = obj.comments.all()[:3]
        return CommentSerializer(recent_comments, many=True, context=self.context).data
    
    def validate_text(self, value):
        if len(value) > 200:
            raise serializers.ValidationError("Post text must be 200 characters or less")
        return value
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class CommentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Comment
        fields = ('id', 'text', 'created_at', 'user', 'post')
        read_only_fields = ('id', 'created_at', 'user')
    
    def validate_text(self, value):
        if len(value) > 200:
            raise serializers.ValidationError("Comment must be 200 characters or less")
        return value
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class LikeSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Like
        fields = ('id', 'user', 'post', 'created_at')
        read_only_fields = ('id', 'user', 'created_at')
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class ShareSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Share
        fields = ('id', 'user', 'post', 'created_at')
        read_only_fields = ('id', 'user', 'created_at')
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class HashtagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hashtag
        fields = ('id', 'name', 'posts_count', 'created_at')
        read_only_fields = ('id', 'posts_count', 'created_at')