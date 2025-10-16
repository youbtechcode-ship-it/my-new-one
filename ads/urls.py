"""
URL configuration for ads app
"""

from django.urls import path
from .views import (
    AdListView, random_ad, record_impression, record_click,
    ad_stats, user_ad_clicks
)

urlpatterns = [
    # Ads
    path('', AdListView.as_view(), name='ad-list'),
    path('random/', random_ad, name='random-ad'),
    path('<int:ad_id>/impression/', record_impression, name='record-impression'),
    path('<int:ad_id>/click/', record_click, name='record-click'),
    
    # Stats
    path('stats/', ad_stats, name='ad-stats'),
    path('clicks/', user_ad_clicks, name='user-ad-clicks'),
]