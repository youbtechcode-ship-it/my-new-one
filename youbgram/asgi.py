"""
ASGI config for youbgram project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from django.urls import path

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'youbgram.settings')

django_asgi_app = get_asgi_application()

# Import WebSocket consumers
from messaging.consumers import ChatConsumer
from notifications.consumers import NotificationConsumer
from posts.consumers import FeedConsumer, XPConsumer
from ads.consumers import AdConsumer

websocket_urlpatterns = [
    path('ws/chat/<int:user_id>/', ChatConsumer.as_asgi()),
    path('ws/notify/', NotificationConsumer.as_asgi()),
    path('ws/feed/', FeedConsumer.as_asgi()),
    path('ws/xp/', XPConsumer.as_asgi()),
    path('ws/ads/', AdConsumer.as_asgi()),
    path('ws/leaderboard/', XPConsumer.as_asgi()),
]

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": AuthMiddlewareStack(
        URLRouter(
            websocket_urlpatterns
        )
    ),
})
