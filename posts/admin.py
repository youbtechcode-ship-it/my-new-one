from django.contrib import admin
from .models import Post, Like, Comment, Share, Hashtag, PostHashtag


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('user', 'text_preview', 'likes_count', 'comments_count', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'text')
    readonly_fields = ('likes_count', 'comments_count', 'shares_count', 'created_at', 'updated_at')
    
    def text_preview(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    text_preview.short_description = 'Text Preview'


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ('user', 'post_preview', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'post__text')
    
    def post_preview(self, obj):
        return obj.post.text[:30] + '...' if len(obj.post.text) > 30 else obj.post.text
    post_preview.short_description = 'Post'


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'post_preview', 'text_preview', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'text', 'post__text')
    
    def post_preview(self, obj):
        return obj.post.text[:20] + '...' if len(obj.post.text) > 20 else obj.post.text
    post_preview.short_description = 'Post'
    
    def text_preview(self, obj):
        return obj.text[:30] + '...' if len(obj.text) > 30 else obj.text
    text_preview.short_description = 'Comment'


@admin.register(Share)
class ShareAdmin(admin.ModelAdmin):
    list_display = ('user', 'post_preview', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'post__text')
    
    def post_preview(self, obj):
        return obj.post.text[:30] + '...' if len(obj.post.text) > 30 else obj.post.text
    post_preview.short_description = 'Post'


@admin.register(Hashtag)
class HashtagAdmin(admin.ModelAdmin):
    list_display = ('name', 'posts_count', 'created_at')
    search_fields = ('name',)
    readonly_fields = ('posts_count', 'created_at')


@admin.register(PostHashtag)
class PostHashtagAdmin(admin.ModelAdmin):
    list_display = ('post', 'hashtag')
    list_filter = ('hashtag',)
    search_fields = ('post__text', 'hashtag__name')