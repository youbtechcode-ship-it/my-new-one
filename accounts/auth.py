from typing import Optional, Tuple

from rest_framework.request import Request
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.tokens import UntypedToken


class CookieJWTAuthentication(JWTAuthentication):
    """JWT auth that also checks HTTP-only cookies.

    Looks for Authorization header first; if missing, falls back to
    "access" cookie. This enables secure auth via HttpOnly cookies.
    """

    def authenticate(self, request: Request) -> Optional[Tuple[object, UntypedToken]]:
        header = self.get_header(request)
        if header is not None:
            return super().authenticate(request)

        raw_token = request.COOKIES.get('access')
        if raw_token is None:
            return None

        validated_token = self.get_validated_token(raw_token)
        return self.get_user(validated_token), validated_token
