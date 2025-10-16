"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include, re_path
from django.views.generic import TemplateView
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter

from posts.views import PostViewSet
from ads.views import AdViewSet
from explore.views import search, trending

router = DefaultRouter()
router.register(r'posts', PostViewSet, basename='post')
router.register(r'ads', AdViewSet, basename='ad')

urlpatterns = [
    path('admin/', admin.site.urls),

    # API namespaces
    path('api/accounts/', include('accounts.urls')),
    path('api/profiles/', include('profiles.urls')),
    path('api/', include(router.urls)),
    path('api/search/', search),
    path('api/trending/', trending),
    # ad clicks handled via viewset action
    path('api/chat/', include('chat.urls')),
    path('api/notifications/', include('notifications.urls')),
    path('api/xp/', include('xp.urls')),
    path('api/preferences/', include('preferences.urls')),
]

# Static/Media in dev
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# SPA fallback to index.html served by Django templates
urlpatterns += [
    re_path(r'^.*$', TemplateView.as_view(template_name='index.html')),
]
