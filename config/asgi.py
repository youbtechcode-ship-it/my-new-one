"""
ASGI config for config project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/4.2/howto/deployment/asgi/
"""

import os
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from django.core.asgi import get_asgi_application
from django.urls import path, re_path
from core.consumers import FeedConsumer
from xp.consumers import XPConsumer, LeaderboardConsumer
from ads.consumers import AdsConsumer
from chat.consumers import ChatConsumer
from notifications.consumers import NotifyConsumer

# Placeholder websocket routers; modules may be defined later
async def empty_app(scope, receive, send):
    if scope.get('type') == 'websocket':
        await send({'type': 'websocket.close'})
    else:
        raise RuntimeError('Unsupported scope type')

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

django_asgi_app = get_asgi_application()

websocket_urlpatterns = [
    path('ws/feed/', FeedConsumer.as_asgi()),
    path('ws/notify/', NotifyConsumer.as_asgi()),
    path('ws/xp/', XPConsumer.as_asgi()),
    path('ws/ads/', AdsConsumer.as_asgi()),
    path('ws/leaderboard/', LeaderboardConsumer.as_asgi()),
    path('ws/chat/<int:id>/', ChatConsumer.as_asgi()),
]

application = ProtocolTypeRouter({
    'http': django_asgi_app,
    'websocket': AuthMiddlewareStack(
        URLRouter(websocket_urlpatterns)
    ),
})
