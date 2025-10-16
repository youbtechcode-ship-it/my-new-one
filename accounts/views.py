from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone
from rest_framework import status, permissions, viewsets, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import SignUpSerializer, LoginSerializer, UserSerializer, ChangePasswordSerializer
from .utils import mint_tokens_for_user, set_jwt_cookies, clear_jwt_cookies
from .models import DeviceSession, LoginAttempt


class AccountViewSet(viewsets.GenericViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    @action(detail=False, methods=["post"], url_path="signup")
    def signup(self, request):
        serializer = SignUpSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            user = serializer.save()
        refresh, access = mint_tokens_for_user(user)
        resp = Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)
        set_jwt_cookies(resp, access, refresh)
        return resp

    @action(detail=False, methods=["post"], url_path="login")
    def login(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].lower()
        password = serializer.validated_data["password"]

        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            return Response({"detail": "Invalid credentials"}, status=status.HTTP_400_BAD_REQUEST)

        # Lockout: 5 failed attempts in last 10 minutes
        cutoff = timezone.now() - timezone.timedelta(minutes=10)
        fails = LoginAttempt.objects.filter(user=user, success=False, created_at__gte=cutoff).count()
        if fails >= 5:
            return Response({"detail": "Account temporarily locked. Try again later."}, status=status.HTTP_429_TOO_MANY_REQUESTS)

        auth_user = authenticate(username=user.username, password=password)
        LoginAttempt.objects.create(user=user, success=bool(auth_user), ip_address=request.META.get("REMOTE_ADDR"))
        if not auth_user:
            return Response({"detail": "Invalid credentials"}, status=status.HTTP_400_BAD_REQUEST)

        # Device limit: max 2 active devices
        sessions = list(DeviceSession.objects.filter(user=user).order_by("-last_seen_at"))
        if len(sessions) >= 2:
            # drop oldest
            for s in sessions[1:]:
                s.delete()

        DeviceSession.objects.create(
            user=user,
            ip_address=request.META.get("REMOTE_ADDR"),
            user_agent=request.META.get("HTTP_USER_AGENT", "")[:255],
        )

        refresh, access = mint_tokens_for_user(user)
        resp = Response(UserSerializer(user).data)
        set_jwt_cookies(resp, access, refresh)
        return resp

    @action(detail=False, methods=["post"], permission_classes=[IsAuthenticated], url_path="logout")
    def logout(self, request):
        try:
            refresh_token = request.COOKIES.get("refresh")
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
        except TokenError:
            pass
        resp = Response({"detail": "Logged out"})
        clear_jwt_cookies(resp)
        return resp

    @action(detail=False, methods=["post"], permission_classes=[IsAuthenticated], url_path="change-password")
    def change_password(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        if not user.check_password(serializer.validated_data["old_password"]):
            return Response({"detail": "Old password incorrect"}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password"])
        resp = Response({"detail": "Password changed"})
        clear_jwt_cookies(resp)
        return resp


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)
