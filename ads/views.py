"""
Views for ads app
"""

from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .models import Ad, AdClick
from .serializers import AdSerializer, AdClickSerializer

User = get_user_model()


class AdListView(generics.ListAPIView):
    """List active ads"""
    serializer_class = AdSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Ad.get_active_ads()


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def random_ad(request):
    """Get a random active ad"""
    ad = Ad.get_random_ad()
    if ad:
        serializer = AdSerializer(ad, context={'request': request})
        return Response(serializer.data)
    return Response({'error': 'No active ads available'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def record_impression(request, ad_id):
    """Record an ad impression"""
    try:
        ad = Ad.objects.get(id=ad_id)
        ad.record_impression()
        return Response({'message': 'Impression recorded'})
    except Ad.DoesNotExist:
        return Response(
            {'error': 'Ad not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def record_click(request, ad_id):
    """Record an ad click"""
    try:
        ad = Ad.objects.get(id=ad_id)
        
        # Get client IP
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip_address = x_forwarded_for.split(',')[0]
        else:
            ip_address = request.META.get('REMOTE_ADDR')
        
        # Record click
        click = AdClick.record_click(request.user, ad, ip_address)
        
        if click:
            return Response({
                'message': 'Click recorded',
                'ad_id': ad.id,
                'link': ad.link
            })
        else:
            return Response(
                {'error': 'Click cooldown active'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    except Ad.DoesNotExist:
        return Response(
            {'error': 'Ad not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def ad_stats(request):
    """Get ad statistics for user"""
    user = request.user
    
    # Get user's ad clicks
    user_clicks = AdClick.objects.filter(user=user)
    
    # Get total impressions and clicks
    total_impressions = 0
    total_clicks = 0
    
    for click in user_clicks:
        ad = click.ad
        total_impressions += ad.impressions
        total_clicks += ad.clicks
    
    # Get click rate
    click_rate = (total_clicks / total_impressions * 100) if total_impressions > 0 else 0
    
    return Response({
        'total_impressions': total_impressions,
        'total_clicks': total_clicks,
        'click_rate': round(click_rate, 2),
        'ads_clicked': user_clicks.count()
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_ad_clicks(request):
    """Get user's ad click history"""
    clicks = AdClick.objects.filter(
        user=request.user
    ).select_related('ad').order_by('-clicked_at')
    
    serializer = AdClickSerializer(clicks, many=True)
    return Response({'clicks': serializer.data})