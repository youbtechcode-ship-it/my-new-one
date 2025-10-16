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
from django.urls import path

# Placeholder websocket routers; modules may be defined later
async def empty_app(scope, receive, send):
    if scope.get('type') == 'websocket':
        await send({'type': 'websocket.close'})
    else:
        raise RuntimeError('Unsupported scope type')

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

django_asgi_app = get_asgi_application()

# Simple router to reserve websocket endpoints; real consumers wired later
websocket_urlpatterns = [
    path('ws/feed/', empty_app),
    path('ws/notify/', empty_app),
    path('ws/xp/', empty_app),
    path('ws/ads/', empty_app),
    path('ws/leaderboard/', empty_app),
    path('ws/chat/<int:id>/', empty_app),
]

application = ProtocolTypeRouter({
    'http': django_asgi_app,
    'websocket': AuthMiddlewareStack(
        URLRouter(websocket_urlpatterns)
    ),
})
