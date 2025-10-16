from django.utils import timezone
from .models import XPLog, Analytics
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync


XP_REWARDS = {
    'post': {'amount': 15, 'daily_limit': 2},
    'like': {'amount': 2, 'daily_limit': 20},
    'receive_like': {'amount': 3, 'daily_limit': None},
    'message': {'amount': 1, 'daily_limit': 50},
    'profile_update': {'amount': 5, 'daily_limit': 1},
    'daily_login': {'amount': 10, 'daily_limit': 1},
    'comment': {'amount': 3, 'daily_limit': 15},
    'gain_follower': {'amount': 5, 'daily_limit': None},
}

MAX_XP_PER_DAY = 500


def award_xp(user, action, force=False):
    """Award XP to user for an action"""
    if action not in XP_REWARDS:
        return False
    
    # Get or create analytics
    analytics, created = Analytics.objects.get_or_create(user=user)
    analytics.reset_daily_counters()
    
    # Check daily XP limit
    if analytics.total_xp_today >= MAX_XP_PER_DAY and not force:
        return False
    
    reward = XP_REWARDS[action]
    xp_amount = reward['amount']
    daily_limit = reward['daily_limit']
    
    # Check action-specific daily limit
    if daily_limit is not None:
        action_count_today = XPLog.objects.filter(
            user=user,
            action=action,
            created_at__date=timezone.now().date()
        ).count()
        
        if action_count_today >= daily_limit and not force:
            return False
    
    # Calculate remaining XP for the day
    remaining_xp = MAX_XP_PER_DAY - analytics.total_xp_today
    if xp_amount > remaining_xp:
        xp_amount = remaining_xp
    
    if xp_amount <= 0:
        return False
    
    # Award XP
    old_level = user.level
    user.xp += xp_amount
    user.save()  # This will recalculate level
    
    # Log XP gain
    XPLog.objects.create(
        user=user,
        action=action,
        xp_gained=xp_amount
    )
    
    # Update analytics
    analytics.total_xp_today += xp_amount
    analytics.save()
    
    # Check for level up
    level_up = user.level > old_level
    
    # Send real-time update
    send_xp_update(user, xp_amount, level_up)
    
    return {
        'xp_gained': xp_amount,
        'total_xp': user.xp,
        'level': user.level,
        'level_up': level_up
    }


def send_xp_update(user, xp_gained, level_up=False):
    """Send real-time XP update via WebSocket"""
    channel_layer = get_channel_layer()
    
    message = {
        'type': 'xp_update',
        'xp_gained': xp_gained,
        'total_xp': user.xp,
        'level': user.level,
        'level_up': level_up,
        'user_id': user.id
    }
    
    # Send to user's XP channel
    async_to_sync(channel_layer.group_send)(
        f'xp_{user.id}',
        message
    )
    
    # Send to leaderboard channel
    async_to_sync(channel_layer.group_send)(
        'leaderboard',
        {
            'type': 'leaderboard_update',
            'user_id': user.id,
            'username': user.username,
            'xp': user.xp,
            'level': user.level
        }
    )


def get_leaderboard(limit=50):
    """Get XP leaderboard"""
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    users = User.objects.select_related('profile').order_by('-xp')[:limit]
    
    leaderboard = []
    for i, user in enumerate(users, 1):
        leaderboard.append({
            'rank': i,
            'user_id': user.id,
            'username': user.username,
            'xp': user.xp,
            'level': user.level,
            'avatar': user.profile.avatar.url if user.profile.avatar else None
        })
    
    return leaderboard


def get_weekly_xp_data(user):
    """Get weekly XP data for charts"""
    from datetime import datetime, timedelta
    
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=6)  # Last 7 days
    
    daily_xp = {}
    for i in range(7):
        date = start_date + timedelta(days=i)
        daily_xp[date.strftime('%Y-%m-%d')] = 0
    
    # Get XP logs for the week
    logs = XPLog.objects.filter(
        user=user,
        created_at__date__gte=start_date,
        created_at__date__lte=end_date
    ).values('created_at__date', 'xp_gained')
    
    for log in logs:
        date_str = log['created_at__date'].strftime('%Y-%m-%d')
        if date_str in daily_xp:
            daily_xp[date_str] += log['xp_gained']
    
    return daily_xp