from datetime import timedelta
from math import sqrt, floor
from django.utils import timezone
from django.db.models import Sum
from django.contrib.auth import get_user_model
from .models import XPLog
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

User = get_user_model()

ACTION_LIMITS = {
    "post": (15, 2),
    "like": (2, 20),
    "like_received": (3, None),
    "message": (1, 50),
    "profile_update": (5, 1),
    "daily_login": (10, 1),
    "comment": (3, 15),
    "gain_follower": (5, None),
}

DAILY_XP_CAP = 500


def calculate_level(total_xp: int) -> int:
    return int(floor(sqrt(total_xp / 50)))


def _today_range():
    now = timezone.now()
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    return start, now


def award_xp(user: User, action: str) -> bool:
    amount, per_day_limit = ACTION_LIMITS[action]
    start, now = _today_range()

    # check per-action daily limit
    if per_day_limit is not None:
        count_today = XPLog.objects.filter(user=user, action=action, created_at__gte=start).count()
        if count_today >= per_day_limit:
            return False

    # check daily cap
    xp_today = XPLog.objects.filter(user=user, created_at__gte=start).aggregate(s=Sum("amount")).get("s") or 0
    if xp_today >= DAILY_XP_CAP:
        return False

    XPLog.objects.create(user=user, action=action, amount=amount)
    user.xp = (user.xp or 0) + amount
    user.level = calculate_level(user.xp)
    user.save(update_fields=["xp", "level"])

    # push live updates
    layer = get_channel_layer()
    async_to_sync(layer.group_send)(
        'xp',
        {'type': 'xp.update', 'user_id': user.id, 'xp': user.xp, 'level': user.level}
    )
    async_to_sync(layer.group_send)(
        'leaderboard',
        {'type': 'leaderboard.update'}
    )
    return True
