from django.contrib.auth import authenticate, get_user_model
from rest_framework import serializers
from django.utils import timezone

User = get_user_model()


class SignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["username", "email", "password"]

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
        )
        user.last_activity = timezone.now()
        user.save(update_fields=["last_activity"])
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs.get("email")
        password = attrs.get("password")
        user = User.objects.filter(email__iexact=email).first()
        if not user:
            raise serializers.ValidationError("Invalid credentials")
        # lockout check
        lock_until = getattr(user, "lock_until", None)
        if lock_until and lock_until > timezone.now():
            raise serializers.ValidationError("Account locked. Try later.")
        # Django authenticate expects username
        candidate = authenticate(username=user.username, password=password)
        if not candidate:
            # increment failed counter on user if present
            failed = getattr(user, "failed_logins", 0) + 1
            user.failed_logins = failed
            if failed >= 5:
                from datetime import timedelta
                user.lock_until = timezone.now() + timedelta(minutes=10)
                user.failed_logins = 0
            user.save(update_fields=["failed_logins", "lock_until"]) if hasattr(user, "lock_until") else user.save(update_fields=["failed_logins"]) 
            raise serializers.ValidationError("Invalid credentials")
        # reset failed counters
        if getattr(candidate, "failed_logins", 0):
            candidate.failed_logins = 0
            candidate.save(update_fields=["failed_logins"])
        attrs["user"] = candidate
        return attrs


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate(self, attrs):
        user = self.context["request"].user
        if not user.check_password(attrs["old_password"]):
            raise serializers.ValidationError("Old password incorrect")
        return attrs
