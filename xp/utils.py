from enum import Enum
from django.utils import timezone
from profiles.models import Profile


class XPAction(str, Enum):
    NEW_POST = "new_post"
    LIKE = "like"
    RECEIVE_LIKE = "receive_like"
    MESSAGE_SENT = "message_sent"
    PROFILE_UPDATE = "profile_update"
    DAILY_LOGIN = "daily_login"
    COMMENT = "comment"
    GAIN_FOLLOWER = "gain_follower"


XP_RULES = {
    XPAction.NEW_POST: (15, 2),  # 2/day
    XPAction.LIKE: (2, 20),
    XPAction.RECEIVE_LIKE: (3, None),
    XPAction.MESSAGE_SENT: (1, 50),
    XPAction.PROFILE_UPDATE: (5, 1),
    XPAction.DAILY_LOGIN: (10, 1),
    XPAction.COMMENT: (3, 15),
    XPAction.GAIN_FOLLOWER: (5, None),
}


def grant_xp(user, action: XPAction) -> int:
    amount, daily_limit = XP_RULES[action]
    profile = user.profile
    if daily_limit is not None:
        today = timezone.now().date()
        # Count in XP log table in future; for now best-effort via Profile placeholder
        # Assuming external XPLog usage later
    profile.xp += amount
    profile.level = int((profile.xp / 50) ** 0.5)
    profile.save(update_fields=["xp", "level"])
    return amount
