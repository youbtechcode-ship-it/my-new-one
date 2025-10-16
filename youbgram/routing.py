"""
WebSocket URL routing for YouBGram
"""

from django.urls import path
from messaging.consumers import ChatConsumer
from notifications.consumers import NotificationConsumer
from posts.consumers import FeedConsumer
from xp_system.consumers import XPConsumer
from ads.consumers import AdConsumer

websocket_urlpatterns = [
    path('ws/feed/', FeedConsumer.as_asgi()),
    path('ws/chat/<int:user_id>/', ChatConsumer.as_asgi()),
    path('ws/notify/', NotificationConsumer.as_asgi()),
    path('ws/xp/', XPConsumer.as_asgi()),
    path('ws/ads/', AdConsumer.as_asgi()),
    path('ws/leaderboard/', XPConsumer.as_asgi()),  # Reuse XPConsumer for leaderboard
]