from datetime import timedelta
from django.utils import timezone
from django.http import HttpRequest
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken


ACCESS_MAX_AGE = 60 * 15  # 15 minutes
REFRESH_MAX_AGE = 60 * 60 * 24 * 10  # 10 days


def mint_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    access = str(refresh.access_token)
    return str(refresh), access


def set_jwt_cookies(response: Response, access_token: str, refresh_token: str) -> None:
    # HttpOnly cookies for security; SameSite=Lax ok for SPA on same domain
    response.set_cookie(
        key="access",
        value=access_token,
        max_age=ACCESS_MAX_AGE,
        httponly=True,
        samesite="Lax",
        secure=False,
        path="/",
    )
    response.set_cookie(
        key="refresh",
        value=refresh_token,
        max_age=REFRESH_MAX_AGE,
        httponly=True,
        samesite="Lax",
        secure=False,
        path="/",
    )


def clear_jwt_cookies(response: Response) -> None:
    response.delete_cookie("access", path="/")
    response.delete_cookie("refresh", path="/")
