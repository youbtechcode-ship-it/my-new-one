from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    path('', views.NotificationListView.as_view(), name='notification_list'),
    path('<int:pk>/', views.NotificationDetailView.as_view(), name='notification_detail'),
    path('<int:notification_id>/read/', views.MarkNotificationAsReadView.as_view(), name='mark_notification_read'),
    path('mark-all-read/', views.MarkAllNotificationsAsReadView.as_view(), name='mark_all_read'),
    path('unread-count/', views.UnreadNotificationCountView.as_view(), name='unread_count'),
    path('clear-all/', views.ClearAllNotificationsView.as_view(), name='clear_all'),
]