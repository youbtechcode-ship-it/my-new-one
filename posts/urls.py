from django.urls import path
from . import views

app_name = 'posts'

urlpatterns = [
    # Posts
    path('', views.PostListCreateView.as_view(), name='post_list_create'),
    path('<int:pk>/', views.PostDetailView.as_view(), name='post_detail'),
    path('user/<str:username>/', views.UserPostsView.as_view(), name='user_posts'),
    path('trending/', views.TrendingPostsView.as_view(), name='trending_posts'),
    path('search/', views.SearchPostsView.as_view(), name='search_posts'),
    
    # Likes
    path('<int:post_id>/like/', views.LikePostView.as_view(), name='like_post'),
    path('<int:post_id>/unlike/', views.UnlikePostView.as_view(), name='unlike_post'),
    
    # Comments
    path('<int:post_id>/comments/', views.PostCommentsView.as_view(), name='post_comments'),
    path('comments/<int:pk>/', views.CommentDetailView.as_view(), name='comment_detail'),
    
    # Shares
    path('<int:post_id>/share/', views.SharePostView.as_view(), name='share_post'),
    path('<int:post_id>/unshare/', views.UnsharePostView.as_view(), name='unshare_post'),
    
    # Hashtags
    path('hashtags/', views.HashtagListView.as_view(), name='hashtag_list'),
    path('hashtags/<str:hashtag_name>/', views.HashtagPostsView.as_view(), name='hashtag_posts'),
]