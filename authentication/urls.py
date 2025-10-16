"""
URL configuration for authentication app
"""

from django.urls import path
from .views import (
    UserRegistrationView, CustomTokenObtainPairView, UserProfileView,
    ChangePasswordView, UserSessionsView, logout_session, logout_all_sessions,
    user_stats
)

urlpatterns = [
    # Authentication
    path('register/', UserRegistrationView.as_view(), name='user-register'),
    path('login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('profile/', UserProfileView.as_view(), name='user-profile'),
    path('change-password/', ChangePasswordView.as_view(), name='change-password'),
    
    # Sessions
    path('sessions/', UserSessionsView.as_view(), name='user-sessions'),
    path('sessions/<int:session_id>/logout/', logout_session, name='logout-session'),
    path('logout-all/', logout_all_sessions, name='logout-all'),
    
    # Stats
    path('stats/', user_stats, name='user-stats'),
]