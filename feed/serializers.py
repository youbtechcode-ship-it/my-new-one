from django.contrib.auth.models import User
from rest_framework import serializers

from .models import Post, Comment, Like


class UserMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username"]


class PostSerializer(serializers.ModelSerializer):
    user = UserMiniSerializer(read_only=True)

    class Meta:
        model = Post
        fields = [
            "id",
            "user",
            "text",
            "image",
            "likes_count",
            "comments_count",
            "created_at",
        ]
        read_only_fields = ["likes_count", "comments_count", "created_at"]


class CommentSerializer(serializers.ModelSerializer):
    user = UserMiniSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "user", "post", "text", "created_at"]
        read_only_fields = ["created_at", "user"]
