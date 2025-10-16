from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'profiles', views.ProfileViewSet, basename='profile')
router.register(r'posts', views.PostViewSet, basename='post')
router.register(r'messages', views.MessageViewSet, basename='message')
router.register(r'notifications', views.NotificationViewSet, basename='notification')
router.register(r'ads', views.AdViewSet, basename='ad')
router.register(r'settings', views.SettingsViewSet, basename='settings')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/register/', views.register, name='register'),
    path('auth/login/', views.login, name='login'),
    path('search/', views.search, name='search'),
    path('leaderboard/', views.leaderboard, name='leaderboard'),
    path('analytics/', views.analytics, name='analytics'),
]
