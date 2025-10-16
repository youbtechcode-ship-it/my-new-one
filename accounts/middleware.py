from django.utils import timezone


class UpdateLastSeenMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        try:
            user = getattr(request, "user", None)
            if user and user.is_authenticated:
                from accounts.models import DeviceSession

                ip = request.META.get("REMOTE_ADDR")
                user_agent = request.META.get("HTTP_USER_AGENT", "")[:255]
                session = (
                    DeviceSession.objects.filter(user=user, ip_address=ip, user_agent=user_agent)
                    .order_by("-last_seen_at")
                    .first()
                )
                if session:
                    session.last_seen_at = timezone.now()
                    session.save(update_fields=["last_seen_at"])
        except Exception:
            # Best-effort: never block request flow
            pass
        return response
