"""
URL configuration for XP system app
"""

from django.urls import path
from .views import (
    XPLogListView, XPLeaderboardView, xp_stats, daily_xp_breakdown,
    weekly_xp_chart, level_progress, add_xp
)

urlpatterns = [
    # XP logs and leaderboard
    path('logs/', XPLogListView.as_view(), name='xp-log-list'),
    path('leaderboard/', XPLeaderboardView.as_view(), name='xp-leaderboard'),
    
    # XP statistics
    path('stats/', xp_stats, name='xp-stats'),
    path('daily-breakdown/', daily_xp_breakdown, name='daily-xp-breakdown'),
    path('weekly-chart/', weekly_xp_chart, name='weekly-xp-chart'),
    path('level-progress/', level_progress, name='level-progress'),
    
    # Manual XP addition (for testing)
    path('add/', add_xp, name='add-xp'),
]