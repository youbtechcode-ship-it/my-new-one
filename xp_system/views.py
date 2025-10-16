"""
Views for XP system app
"""

from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db.models import Sum
from .models import XPLog, XPLeaderboard
from .serializers import XPLogSerializer, XPLeaderboardSerializer, XPStatsSerializer

User = get_user_model()


class XPLogListView(generics.ListAPIView):
    """List user's XP logs"""
    serializer_class = XPLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return XPLog.objects.filter(
            user=self.request.user
        ).select_related('related_user', 'post', 'comment').order_by('-created_at')


class XPLeaderboardView(generics.ListAPIView):
    """Get current week's leaderboard"""
    serializer_class = XPLeaderboardSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return [XPLeaderboard.get_current_leaderboard()]


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def xp_stats(request):
    """Get user's XP statistics"""
    user = request.user
    
    # Calculate XP to next level
    import math
    current_level = user.level
    next_level = current_level + 1
    xp_for_next_level = (next_level ** 2) * 50
    xp_to_next_level = xp_for_next_level - user.xp
    
    # Get today's XP
    today = timezone.now().date()
    today_xp = XPLog.objects.filter(
        user=user,
        created_at__date=today
    ).aggregate(total=Sum('xp_amount'))['total'] or 0
    
    # Get weekly XP
    weekly_xp = user.profile.weekly_xp if hasattr(user, 'profile') else []
    
    # Calculate remaining daily XP
    daily_limit = 500
    remaining_daily_xp = max(0, daily_limit - today_xp)
    
    stats = {
        'current_xp': user.xp,
        'current_level': user.level,
        'xp_to_next_level': xp_to_next_level,
        'weekly_xp': weekly_xp,
        'daily_xp': today_xp,
        'daily_limit': daily_limit,
        'remaining_daily_xp': remaining_daily_xp
    }
    
    serializer = XPStatsSerializer(stats)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def daily_xp_breakdown(request):
    """Get today's XP breakdown by action"""
    user = request.user
    today = timezone.now().date()
    
    # Get XP logs for today
    logs = XPLog.objects.filter(
        user=user,
        created_at__date=today
    )
    
    # Group by action
    breakdown = {}
    for log in logs:
        action = log.action
        if action not in breakdown:
            breakdown[action] = {'count': 0, 'xp': 0}
        breakdown[action]['count'] += 1
        breakdown[action]['xp'] += log.xp_amount
    
    return Response({'breakdown': breakdown})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def weekly_xp_chart(request):
    """Get weekly XP data for chart"""
    user = request.user
    
    # Get last 7 days of XP
    from datetime import timedelta
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=6)
    
    daily_xp = []
    for i in range(7):
        date = start_date + timedelta(days=i)
        xp = XPLog.objects.filter(
            user=user,
            created_at__date=date
        ).aggregate(total=Sum('xp_amount'))['total'] or 0
        
        daily_xp.append({
            'date': date.isoformat(),
            'xp': xp
        })
    
    return Response({'weekly_data': daily_xp})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def level_progress(request):
    """Get level progress information"""
    user = request.user
    
    # Calculate level progress
    import math
    current_level = user.level
    next_level = current_level + 1
    
    # XP required for current level
    xp_for_current_level = (current_level ** 2) * 50
    xp_for_next_level = (next_level ** 2) * 50
    
    # Progress within current level
    xp_in_current_level = user.xp - xp_for_current_level
    xp_needed_for_level = xp_for_next_level - xp_for_current_level
    progress_percentage = (xp_in_current_level / xp_needed_for_level) * 100 if xp_needed_for_level > 0 else 100
    
    return Response({
        'current_level': current_level,
        'next_level': next_level,
        'xp_in_current_level': xp_in_current_level,
        'xp_needed_for_level': xp_needed_for_level,
        'progress_percentage': round(progress_percentage, 2)
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def add_xp(request):
    """Manually add XP (for testing purposes)"""
    action = request.data.get('action')
    xp_amount = request.data.get('xp_amount', 0)
    description = request.data.get('description', '')
    
    if not action or xp_amount <= 0:
        return Response(
            {'error': 'Invalid action or XP amount'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Check if user can earn XP
    if not XPLog.can_earn_xp_today(request.user, action, xp_amount):
        return Response(
            {'error': 'Daily XP limit reached or action limit exceeded'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Add XP
    xp_log = XPLog.add_xp(
        user=request.user,
        action=action,
        xp_amount=xp_amount,
        description=description
    )
    
    if xp_log:
        return Response({
            'message': f'Added {xp_amount} XP',
            'new_total': request.user.xp,
            'new_level': request.user.level
        })
    else:
        return Response(
            {'error': 'Failed to add XP'},
            status=status.HTTP_400_BAD_REQUEST
        )