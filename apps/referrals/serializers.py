from rest_framework import serializers
from apps.referrals.models import Referral, ReferralStatus


class ReferralSerializer(serializers.ModelSerializer):
    """Referral serializer"""
    
    referrer_phone = serializers.CharField(source='referrer.phone', read_only=True)
    referred_user_phone = serializers.CharField(source='referred_user.phone', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Referral
        fields = [
            'id', 'referrer', 'referrer_phone', 'referred_user',
            'referred_user_phone', 'bonus_amount', 'status',
            'status_display', 'completed_at', 'created_at'
        ]
        read_only_fields = ['id', 'completed_at', 'created_at']


class ReferralListSerializer(serializers.ModelSerializer):
    """Referral list serializer"""
    
    referred_user_name = serializers.CharField(
        source='referred_user.full_name',
        read_only=True
    )
    referred_user_phone = serializers.CharField(
        source='referred_user.phone',
        read_only=True
    )
    
    class Meta:
        model = Referral
        fields = [
            'id', 'referred_user_phone', 'referred_user_name',
            'bonus_amount', 'status', 'created_at'
        ]


class ReferralStatsSerializer(serializers.Serializer):
    """Referral statistics serializer"""
    
    total_referrals = serializers.IntegerField()
    completed_referrals = serializers.IntegerField()
    total_bonus = serializers.DecimalField(max_digits=12, decimal_places=2)
