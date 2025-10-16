from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # Authentication
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('logout-all/', views.LogoutAllDevicesView.as_view(), name='logout_all'),
    
    # Profile
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('profile/<str:username>/', views.UserProfileView.as_view(), name='user_profile'),
    path('settings/', views.UserSettingsView.as_view(), name='settings'),
    path('change-password/', views.ChangePasswordView.as_view(), name='change_password'),
    path('delete-account/', views.DeleteAccountView.as_view(), name='delete_account'),
    
    # Follow system
    path('follow/<str:username>/', views.FollowUserView.as_view(), name='follow_user'),
    path('unfollow/<str:username>/', views.UnfollowUserView.as_view(), name='unfollow_user'),
    path('followers/<str:username>/', views.FollowersListView.as_view(), name='followers'),
    path('following/<str:username>/', views.FollowingListView.as_view(), name='following'),
    
    # XP and Analytics
    path('xp-log/', views.XPLogView.as_view(), name='xp_log'),
    path('leaderboard/', views.LeaderboardView.as_view(), name='leaderboard'),
    path('weekly-xp/', views.WeeklyXPView.as_view(), name='weekly_xp'),
    path('analytics/', views.AnalyticsView.as_view(), name='analytics'),
    
    # Search
    path('search/', views.SearchUsersView.as_view(), name='search_users'),
]