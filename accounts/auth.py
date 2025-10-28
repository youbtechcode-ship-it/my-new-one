from typing import Optional, Tuple
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.conf import settings
from rest_framework.request import Request
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken


class CookieJWTAuthentication(JWTAuthentication):
    def authenticate(self, request: Request) -> Optional[Tuple[object, str]]:
        cfg = getattr(settings, 'JWT_COOKIES', None)
        raw_token = None

        # Prefer Authorization header if present
        header = self.get_header(request)
        if header is not None:
            raw_token = self.get_raw_token(header)

        # Fallback to access token in HTTP-only cookie
        if raw_token is None and cfg:
            raw_token = request.COOKIES.get(cfg.get('ACCESS_COOKIE_NAME'))

        if raw_token is None:
            return None

        try:
            validated = self.get_validated_token(raw_token)
        except InvalidToken:
            return None

        user = self.get_user(validated)

        # Update last activity for inactivity tracking
        if user and getattr(user, 'last_activity', None) is not None:
            user.last_activity = timezone.now()
            user.save(update_fields=['last_activity'])

        return (user, str(validated))

User = get_user_model()
