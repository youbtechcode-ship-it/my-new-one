"""
URL configuration for notifications app
"""

from django.urls import path
from .views import (
    NotificationListView, NotificationDetailView, mark_notification_read,
    mark_all_notifications_read, unread_count, notification_stats,
    clear_old_notifications, search_notifications
)

urlpatterns = [
    # Notifications
    path('', NotificationListView.as_view(), name='notification-list'),
    path('<int:pk>/', NotificationDetailView.as_view(), name='notification-detail'),
    path('<int:notification_id>/mark-read/', mark_notification_read, name='mark-notification-read'),
    path('mark-all-read/', mark_all_notifications_read, name='mark-all-read'),
    
    # Stats and management
    path('unread-count/', unread_count, name='unread-count'),
    path('stats/', notification_stats, name='notification-stats'),
    path('clear-old/', clear_old_notifications, name='clear-old-notifications'),
    path('search/', search_notifications, name='search-notifications'),
]