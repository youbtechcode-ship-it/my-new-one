from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import User, Profile, UserSettings, Follow, XPLog, Analytics
from .authentication import generate_tokens


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'password_confirm')
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        
        # Create profile and settings
        Profile.objects.create(user=user)
        UserSettings.objects.create(user=user)
        Analytics.objects.create(user=user)
        
        return user


class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()
    device_id = serializers.CharField(required=False)
    device_name = serializers.CharField(required=False)
    
    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')
        
        if email and password:
            user = authenticate(username=email, password=password)
            
            if not user:
                # Check if user exists to increment failed attempts
                try:
                    user_obj = User.objects.get(email=email)
                    user_obj.failed_login_attempts += 1
                    if user_obj.failed_login_attempts >= 5:
                        user_obj.lock_account()
                    else:
                        user_obj.save()
                except User.DoesNotExist:
                    pass
                
                raise serializers.ValidationError('Invalid credentials')
            
            if user.is_locked():
                raise serializers.ValidationError('Account is locked. Try again later.')
            
            # Reset failed attempts on successful login
            user.unlock_account()
            
            attrs['user'] = user
        
        return attrs


class ProfileSerializer(serializers.ModelSerializer):
    avatar = serializers.ImageField(required=False)
    
    class Meta:
        model = Profile
        fields = ('bio', 'avatar', 'is_private', 'followers_count', 'following_count', 'posts_count')
        read_only_fields = ('followers_count', 'following_count', 'posts_count')
    
    def validate_bio(self, value):
        if len(value) > 120:
            raise serializers.ValidationError("Bio must be 120 characters or less")
        return value
    
    def update(self, instance, validated_data):
        # Check update limit
        if not instance.can_update_profile():
            raise serializers.ValidationError("Profile update limit reached (2 per day)")
        
        # Update profile
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.profile_updates_today += 1
        instance.save()
        
        # Award XP for profile update
        from .xp_system import award_xp
        award_xp(instance.user, 'profile_update')
        
        return instance


class UserSerializer(serializers.ModelSerializer):
    profile = ProfileSerializer(read_only=True)
    
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'xp', 'level', 'profile', 'date_joined')
        read_only_fields = ('id', 'xp', 'level', 'date_joined')


class UserSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSettings
        fields = ('theme', 'accent_color', 'notifications_enabled')


class FollowSerializer(serializers.ModelSerializer):
    follower = UserSerializer(read_only=True)
    followed = UserSerializer(read_only=True)
    
    class Meta:
        model = Follow
        fields = ('id', 'follower', 'followed', 'created_at')


class XPLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = XPLog
        fields = ('action', 'xp_gained', 'created_at')


class AnalyticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Analytics
        fields = ('posts_today', 'likes_today', 'messages_today', 'comments_today', 
                 'searches_today', 'total_xp_today', 'weekly_xp')


class PasswordChangeSerializer(serializers.Serializer):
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
            raise serializers.ValidationError("Old password is incorrect")
        return value