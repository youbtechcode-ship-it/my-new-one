from django.urls import path
from . import views

app_name = 'ads'

urlpatterns = [
    path('', views.AdListView.as_view(), name='ad_list'),
    path('<int:ad_id>/impression/', views.RecordAdImpressionView.as_view(), name='record_impression'),
    path('<int:ad_id>/click/', views.RecordAdClickView.as_view(), name='record_click'),
    path('analytics/', views.AdAnalyticsView.as_view(), name='ad_analytics'),
]