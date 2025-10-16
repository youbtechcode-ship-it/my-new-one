"""
URL configuration for posts app
"""

from django.urls import path
from .views import (
    PostListView, PostDetailView, CommentListView, LikeView, UnlikeView,
    ShareView, search_posts, trending_posts, user_posts, feed_with_ads
)

urlpatterns = [
    # Posts
    path('', PostListView.as_view(), name='post-list'),
    path('<int:pk>/', PostDetailView.as_view(), name='post-detail'),
    path('user/<int:user_id>/', user_posts, name='user-posts'),
    path('trending/', trending_posts, name='trending-posts'),
    path('feed-with-ads/', feed_with_ads, name='feed-with-ads'),
    
    # Comments
    path('<int:post_id>/comments/', CommentListView.as_view(), name='comment-list'),
    
    # Interactions
    path('<int:post_id>/like/', LikeView.as_view(), name='like-post'),
    path('<int:post_id>/unlike/', UnlikeView.as_view(), name='unlike-post'),
    path('<int:post_id>/share/', ShareView.as_view(), name='share-post'),
    
    # Search
    path('search/', search_posts, name='search-posts'),
]