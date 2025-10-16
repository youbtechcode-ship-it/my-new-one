from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import AccountViewSet, MeView

router = DefaultRouter()
router.register(r"account", AccountViewSet, basename="account")

urlpatterns = [
    path("me/", MeView.as_view(), name="me"),
]

urlpatterns += router.urls
