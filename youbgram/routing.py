from django.urls import re_path
from feed.consumers import FeedConsumer
from messaging.consumers import ChatConsumer
from notifications.consumers import NotifyConsumer
from xp.consumers import XPConsumer, LeaderboardConsumer
from ads.consumers import AdsConsumer

websocket_urlpatterns = [
    re_path(r"^ws/feed/$", FeedConsumer.as_asgi()),
    re_path(r"^ws/chat/(?P<user_id>\d+)/$", ChatConsumer.as_asgi()),
    re_path(r"^ws/notify/$", NotifyConsumer.as_asgi()),
    re_path(r"^ws/xp/$", XPConsumer.as_asgi()),
    re_path(r"^ws/ads/$", AdsConsumer.as_asgi()),
    re_path(r"^ws/leaderboard/$", LeaderboardConsumer.as_asgi()),
]
