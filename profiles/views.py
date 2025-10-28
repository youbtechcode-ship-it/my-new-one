from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .models import Profile
from .serializers import ProfileSerializer
from xp.utils import award_xp


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.profile

    def update(self, request, *args, **kwargs):
        profile = self.get_object()
        today = timezone.now().date()
        if profile.last_edit_date != today:
            profile.edits_today = 0
            profile.last_edit_date = today
        if profile.edits_today >= 2:
            return Response({"detail": "Profile edit daily limit"}, status=status.HTTP_429_TOO_MANY_REQUESTS)
        resp = super().update(request, *args, **kwargs)
        profile.edits_today += 1
        profile.save(update_fields=["edits_today", "last_edit_date"]) 
        award_xp(request.user, 'profile_update')
        return resp
