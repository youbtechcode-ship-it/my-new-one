from django.db import models
from django.conf import settings
from django.utils import timezone
import json


class XPLog(models.Model):
    """Log of XP transactions for users"""
    XP_ACTIONS = [
        ('new_post', 'New Post'),
        ('like', 'Like'),
        ('receive_like', 'Receive Like'),
        ('comment', 'Comment'),
        ('receive_comment', 'Receive Comment'),
        ('message_sent', 'Message Sent'),
        ('profile_update', 'Profile Update'),
        ('daily_login', 'Daily Login'),
        ('gain_follower', 'Gain Follower'),
        ('share', 'Share'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='xp_logs')
    action = models.CharField(max_length=20, choices=XP_ACTIONS)
    xp_amount = models.IntegerField()
    description = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Optional references
    related_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True, 
        related_name='related_xp_logs'
    )
    post = models.ForeignKey('posts.Post', on_delete=models.CASCADE, null=True, blank=True)
    comment = models.ForeignKey('posts.Comment', on_delete=models.CASCADE, null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['action']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username}: +{self.xp_amount} XP for {self.action}"
    
    @classmethod
    def add_xp(cls, user, action, xp_amount, description, **kwargs):
        """Add XP to user and log the transaction"""
        # Check daily XP limit
        if not cls.can_earn_xp_today(user, action, xp_amount):
            return False
        
        # Create XP log
        xp_log = cls.objects.create(
            user=user,
            action=action,
            xp_amount=xp_amount,
            description=description,
            **kwargs
        )
        
        # Add XP to user
        old_level = user.level
        user.xp += xp_amount
        user.calculate_level()
        user.save()
        
        # Check for level up
        if user.level > old_level:
            from notifications.models import Notification
            Notification.create_level_up_notification(user, user.level)
        
        # Create XP notification
        from notifications.models import Notification
        Notification.create_xp_notification(user, xp_amount, action)
        
        return xp_log
    
    @classmethod
    def can_earn_xp_today(cls, user, action, xp_amount):
        """Check if user can earn XP today based on daily limits"""
        today = timezone.now().date()
        today_xp = cls.objects.filter(
            user=user,
            created_at__date=today
        ).aggregate(total=models.Sum('xp_amount'))['total'] or 0
        
        # Check daily XP limit
        if today_xp + xp_amount > 500:  # Max 500 XP per day
            return False
        
        # Check action-specific limits
        action_limits = {
            'new_post': 2,  # Max 2 posts per day
            'like': 20,     # Max 20 likes per day
            'comment': 15,  # Max 15 comments per day
            'message_sent': 50,  # Max 50 messages per day
            'profile_update': 1,  # Max 1 profile update per day
            'daily_login': 1,     # Max 1 daily login per day
        }
        
        if action in action_limits:
            today_action_count = cls.objects.filter(
                user=user,
                action=action,
                created_at__date=today
            ).count()
            
            if today_action_count >= action_limits[action]:
                return False
        
        return True
    
    @classmethod
    def get_daily_xp_summary(cls, user, date=None):
        """Get XP summary for a specific day"""
        if date is None:
            date = timezone.now().date()
        
        logs = cls.objects.filter(user=user, created_at__date=date)
        total_xp = logs.aggregate(total=models.Sum('xp_amount'))['total'] or 0
        
        action_breakdown = {}
        for log in logs:
            action = log.action
            if action not in action_breakdown:
                action_breakdown[action] = {'count': 0, 'xp': 0}
            action_breakdown[action]['count'] += 1
            action_breakdown[action]['xp'] += log.xp_amount
        
        return {
            'date': date,
            'total_xp': total_xp,
            'action_breakdown': action_breakdown,
            'logs': logs
        }


class XPLeaderboard(models.Model):
    """Weekly XP leaderboard cache"""
    week_start = models.DateField()
    week_end = models.DateField()
    leaderboard_data = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['week_start', 'week_end']
        indexes = [
            models.Index(fields=['week_start']),
            models.Index(fields=['week_end']),
        ]
    
    def __str__(self):
        return f"Leaderboard {self.week_start} - {self.week_end}"
    
    @classmethod
    def get_current_leaderboard(cls):
        """Get or create current week's leaderboard"""
        from datetime import datetime, timedelta
        
        today = timezone.now().date()
        week_start = today - timedelta(days=today.weekday())
        week_end = week_start + timedelta(days=6)
        
        leaderboard, created = cls.objects.get_or_create(
            week_start=week_start,
            week_end=week_end,
            defaults={'leaderboard_data': []}
        )
        
        if created or not leaderboard.leaderboard_data:
            leaderboard.update_leaderboard()
        
        return leaderboard
    
    def update_leaderboard(self):
        """Update leaderboard with current week's data"""
        from django.db.models import Sum
        
        # Get users with XP gained this week
        users_xp = XPLog.objects.filter(
            created_at__date__gte=self.week_start,
            created_at__date__lte=self.week_end
        ).values('user__id', 'user__username', 'user__level').annotate(
            total_xp=Sum('xp_amount')
        ).order_by('-total_xp')[:50]
        
        self.leaderboard_data = list(users_xp)
        self.save()
        
        return self.leaderboard_data
