"""
URL configuration for frontend app
"""

from django.urls import path
from .views import (
    serve_react_app, UserSettingsView, SearchHistoryView, clear_search_history,
    save_feed_cache, get_feed_cache, clear_feed_cache,
    app_stats, cleanup_old_data
)

urlpatterns = [
    # React App
    path('', serve_react_app, name='react-app'),
    
    # Settings
    path('settings/', UserSettingsView.as_view(), name='user-settings'),
    
    # Search history
    path('search-history/', SearchHistoryView.as_view(), name='search-history'),
    path('search-history/clear/', clear_search_history, name='clear-search-history'),
    
    # Feed cache
    path('cache/save/', save_feed_cache, name='save-feed-cache'),
    path('cache/<str:cache_key>/', get_feed_cache, name='get-feed-cache'),
    path('cache/clear/', clear_feed_cache, name='clear-feed-cache'),
    
    # App management
    path('stats/', app_stats, name='app-stats'),
    path('cleanup/', cleanup_old_data, name='cleanup-old-data'),
]