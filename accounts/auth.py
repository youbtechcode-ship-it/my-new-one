from typing import Optional, Tuple
from django.contrib.auth import get_user_model
from rest_framework.authentication import BaseAuthentication
from rest_framework.request import Request


class CookieJWTAuthentication(BaseAuthentication):
    def authenticate(self, request: Request) -> Optional[Tuple[object, None]]:
        # Placeholder: will validate JWT from HTTP-only cookies later.
        # Returning None allows unauthenticated access for read-only endpoints.
        return None

User = get_user_model()
