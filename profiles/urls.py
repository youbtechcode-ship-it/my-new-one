"""
URL configuration for profiles app
"""

from django.urls import path
from .views import (
    ProfileView, UserProfileView, FollowView, UnfollowView,
    FollowersView, FollowingView, search_users, search_suggestions,
    is_following
)

urlpatterns = [
    # Profile management
    path('me/', ProfileView.as_view(), name='profile-me'),
    path('user/<int:user_id>/', UserProfileView.as_view(), name='user-profile'),
    
    # Follow/Unfollow
    path('follow/', FollowView.as_view(), name='follow-user'),
    path('unfollow/<int:user_id>/', UnfollowView.as_view(), name='unfollow-user'),
    path('followers/<int:user_id>/', FollowersView.as_view(), name='user-followers'),
    path('following/<int:user_id>/', FollowingView.as_view(), name='user-following'),
    
    # Search
    path('search/', search_users, name='search-users'),
    path('suggestions/', search_suggestions, name='search-suggestions'),
    path('is-following/<int:user_id>/', is_following, name='is-following'),
]