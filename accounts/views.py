from datetime import timedelta
from django.contrib.auth import get_user_model, login, logout
from django.utils import timezone
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.conf import settings

from .serializers import SignupSerializer, LoginSerializer, ChangePasswordSerializer
from xp.utils import award_xp

User = get_user_model()


def set_auth_cookies(response: Response, refresh: RefreshToken) -> None:
    access = str(refresh.access_token)
    refresh_str = str(refresh)
    cfg = settings.JWT_COOKIES
    response.set_cookie(
        cfg['ACCESS_COOKIE_NAME'], access, httponly=cfg['COOKIE_HTTPONLY'], samesite=cfg['COOKIE_SAMESITE'], secure=cfg['COOKIE_SECURE'], max_age=15*60
    )
    response.set_cookie(
        cfg['REFRESH_COOKIE_NAME'], refresh_str, httponly=cfg['COOKIE_HTTPONLY'], samesite=cfg['COOKIE_SAMESITE'], secure=cfg['COOKIE_SECURE'], max_age=10*24*3600
    )


def clear_auth_cookies(response: Response) -> None:
    cfg = settings.JWT_COOKIES
    response.delete_cookie(cfg['ACCESS_COOKIE_NAME'])
    response.delete_cookie(cfg['REFRESH_COOKIE_NAME'])


class SignupView(generics.CreateAPIView):
    serializer_class = SignupSerializer
    permission_classes = [permissions.AllowAny]


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]

        # device/session limits (max 2)
        if user.device_count >= 2:
            return Response({"detail": "Device limit reached"}, status=status.HTTP_403_FORBIDDEN)
        user.device_count += 1
        user.last_activity = timezone.now()
        user.save(update_fields=["device_count", "last_activity"]) 

        refresh = RefreshToken.for_user(user)
        response = Response({"ok": True})
        set_auth_cookies(response, refresh)
        login(request, user)
        # daily login XP
        award_xp(user, 'daily_login')
        return response


class RefreshView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        cfg = settings.JWT_COOKIES
        refresh_cookie = request.COOKIES.get(cfg['REFRESH_COOKIE_NAME'])
        if not refresh_cookie:
            return Response({"detail": "No refresh"}, status=status.HTTP_401_UNAUTHORIZED)
        try:
            refresh = RefreshToken(refresh_cookie)
            new_refresh = refresh.rotate()
        except Exception:
            return Response({"detail": "Invalid refresh"}, status=status.HTTP_401_UNAUTHORIZED)
        response = Response({"ok": True})
        set_auth_cookies(response, new_refresh)
        return response


class LogoutView(APIView):
    def post(self, request):
        user = request.user if request.user.is_authenticated else None
        if user and user.device_count > 0:
            user.device_count -= 1
            user.save(update_fields=["device_count"]) 
        response = Response({"ok": True})
        clear_auth_cookies(response)
        logout(request)
        return response


class ChangePasswordView(APIView):
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = request.user
        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password"]) 
        return Response({"ok": True})


class MeView(APIView):
    def get(self, request):
        if not request.user.is_authenticated:
            return Response({"authenticated": False})
        u = request.user
        return Response({
            "authenticated": True,
            "username": u.username,
            "email": u.email,
            "xp": u.xp,
            "level": u.level,
        })
