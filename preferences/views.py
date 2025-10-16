from rest_framework import generics, permissions
from .models import Preference
from .serializers import PreferenceSerializer


class PreferenceView(generics.RetrieveUpdateAPIView):
    serializer_class = PreferenceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        pref, _ = Preference.objects.get_or_create(user=self.request.user)
        return pref
