"""
Serializers for authentication app
"""

from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import User, UserSession


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ('email', 'username', 'first_name', 'last_name', 'password', 'password_confirm')
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        
        # Create user profile
        from profiles.models import Profile
        Profile.objects.create(user=user)
        
        # Create user settings
        from frontend.models import UserSettings
        UserSettings.objects.create(user=user)
        
        return user


class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()
    
    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')
        
        if email and password:
            user = authenticate(email=email, password=password)
            if not user:
                raise serializers.ValidationError('Invalid credentials')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled')
            if user.is_locked():
                raise serializers.ValidationError('Account is temporarily locked due to too many failed login attempts')
            
            # Reset failed login attempts on successful login
            user.failed_login_attempts = 0
            user.save()
            
            attrs['user'] = user
            return attrs
        else:
            raise serializers.ValidationError('Must include email and password')


class UserSerializer(serializers.ModelSerializer):
    profile = serializers.SerializerMethodField()
    frontend_settings = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = (
            'id', 'email', 'username', 'first_name', 'last_name',
            'xp', 'level', 'is_private', 'theme', 'accent_color',
            'created_at', 'last_activity', 'profile', 'frontend_settings'
        )
        read_only_fields = ('id', 'xp', 'level', 'created_at', 'last_activity')
    
    def get_profile(self, obj):
        from profiles.serializers import ProfileSerializer
        return ProfileSerializer(obj.profile).data
    
    def get_frontend_settings(self, obj):
        from frontend.serializers import UserSettingsSerializer
        return UserSettingsSerializer(obj.frontend_settings).data


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField()
    new_password = serializers.CharField(validators=[validate_password])
    new_password_confirm = serializers.CharField()
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("New passwords don't match")
        return attrs
    
    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError('Old password is incorrect')
        return value


class UserSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSession
        fields = ('id', 'device_info', 'ip_address', 'created_at', 'last_activity', 'is_active')
        read_only_fields = ('id', 'created_at', 'last_activity')