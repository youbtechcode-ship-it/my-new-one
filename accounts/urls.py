from django.urls import path
from .views import SignupView, LoginView, RefreshView, LogoutView, ChangePasswordView, MeView

urlpatterns = [
    path('signup/', SignupView.as_view()),
    path('login/', LoginView.as_view()),
    path('refresh/', RefreshView.as_view()),
    path('logout/', LogoutView.as_view()),
    path('password/', ChangePasswordView.as_view()),
    path('me/', MeView.as_view()),
]
