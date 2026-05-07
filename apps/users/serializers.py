from rest_framework import serializers
from django.contrib.auth import get_user_model
from apps.users.models import OTP
from apps.users.services import OTPService, AuthService

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """User serializer"""
    
    class Meta:
        model = User
        fields = [
            'id', 'phone', 'full_name', 'is_phone_verified',
            'referral_code', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'referral_code', 'created_at', 'updated_at']


class OTPRequestSerializer(serializers.Serializer):
    """Request OTP serializer"""
    
    phone = serializers.RegexField(
        regex=r'^\+?998[0-9]{9}$',
        error_messages={
            'invalid': 'Invalid phone number format. Use +998XXXXXXXXX'
        }
    )
    
    def validate_phone(self, value):
        # Normalize phone number
        if not value.startswith('+'):
            if value.startswith('998'):
                value = '+' + value
            elif value.startswith('8'):
                value = '+998' + value[1:]
        return value


class OTPVerifySerializer(serializers.Serializer):
    """Verify OTP serializer"""
    
    phone = serializers.RegexField(
        regex=r'^\+?998[0-9]{9}$',
        error_messages={
            'invalid': 'Invalid phone number format'
        }
    )
    code = serializers.RegexField(
        regex=r'^[0-9]{6}$',
        error_messages={
            'invalid': 'OTP code must be 6 digits'
        }
    )
    
    def validate(self, data):
        user, error = OTPService.verify_otp(data['phone'], data['code'])
        if error:
            raise serializers.ValidationError(error)
        data['user'] = user
        return data


class LoginResponseSerializer(serializers.Serializer):
    """Login response serializer"""
    
    access = serializers.CharField()
    refresh = serializers.CharField()
    user = UserSerializer()


class UserProfileSerializer(serializers.ModelSerializer):
    """User profile serializer with additional info"""
    
    policies_count = serializers.SerializerMethodField()
    referral_stats = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'phone', 'full_name', 'is_phone_verified',
            'referral_code', 'referred_by', 'policies_count',
            'referral_stats', 'created_at'
        ]
        read_only_fields = ['id', 'referral_code', 'referred_by', 'created_at']
    
    def get_policies_count(self, obj):
        return obj.policies.filter(status='ACTIVE').count()
    
    def get_referral_stats(self, obj):
        from apps.osago.services.business import ReferralService
        return ReferralService.get_referral_stats(obj)
