from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Ad, AdClick, AdImpression, AdCache
from .serializers import AdSerializer, AdClickSerializer, AdImpressionSerializer


class AdListView(generics.ListAPIView):
    serializer_class = AdSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # Get cached ads for user
        ad_cache, created = AdCache.objects.get_or_create(user=self.request.user)
        
        if created or ad_cache.is_expired():
            ad_cache.refresh_cache()
        
        cached_ads = ad_cache.get_ads()
        
        # Convert cached data to Ad objects for serialization
        ad_ids = [ad['id'] for ad in cached_ads]
        return Ad.objects.filter(id__in=ad_ids, is_active=True)


class RecordAdImpressionView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, ad_id):
        try:
            ad = Ad.objects.get(id=ad_id, is_active=True)
        except Ad.DoesNotExist:
            return Response({'error': 'Ad not found'}, status=status.HTTP_404_NOT_FOUND)
        
        # Create impression record
        AdImpression.objects.create(ad=ad, user=request.user)
        
        return Response({'message': 'Impression recorded'})


class RecordAdClickView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, ad_id):
        try:
            ad = Ad.objects.get(id=ad_id, is_active=True)
        except Ad.DoesNotExist:
            return Response({'error': 'Ad not found'}, status=status.HTTP_404_NOT_FOUND)
        
        # Get client IP
        ip_address = request.META.get('REMOTE_ADDR')
        if not ip_address:
            ip_address = request.META.get('HTTP_X_FORWARDED_FOR', '').split(',')[0].strip()
        if not ip_address:
            ip_address = '127.0.0.1'
        
        try:
            # Create click record (will check 12-hour limit)
            AdClick.objects.create(
                ad=ad,
                user=request.user,
                ip_address=ip_address
            )
            return Response({'message': 'Click recorded', 'redirect_url': ad.link})
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class AdAnalyticsView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        # Only allow staff users to view analytics
        if not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        ads = Ad.objects.filter(is_active=True)
        
        analytics_data = []
        for ad in ads:
            analytics_data.append({
                'id': ad.id,
                'title': ad.title,
                'impressions': ad.impressions,
                'clicks': ad.clicks,
                'ctr': ad.get_ctr()
            })
        
        return Response({'ads_analytics': analytics_data})