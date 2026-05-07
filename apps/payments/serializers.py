from rest_framework import serializers
from apps.payments.models import Payment, PaymentStatus, PaymentProvider
from apps.osago.models import Policy


class PaymentSerializer(serializers.ModelSerializer):
    """Payment serializer"""
    
    policy_number = serializers.CharField(source='policy.policy_number', read_only=True)
    provider_display = serializers.CharField(source='get_provider_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Payment
        fields = [
            'id', 'policy', 'policy_number', 'provider', 'provider_display',
            'transaction_id', 'amount', 'status', 'status_display',
            'paid_at', 'created_at'
        ]
        read_only_fields = ['id', 'paid_at', 'created_at']


class PaymentClickCallbackSerializer(serializers.Serializer):
    """Click payment callback serializer"""
    
    click_trans_id = serializers.CharField()
    service_id = serializers.IntegerField()
    click_paydoc_id = serializers.CharField()
    merchant_trans_id = serializers.CharField()
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    action = serializers.IntegerField()
    error = serializers.CharField(required=False, allow_blank=True)
    error_note = serializers.CharField(required=False, allow_blank=True)
    sign_time = serializers.CharField()
    sign_string = serializers.CharField()


class PaymentPaymeCallbackSerializer(serializers.Serializer):
    """Payme payment callback serializer"""
    
    jsonrpc = serializers.CharField()
    method = serializers.CharField()
    params = serializers.JSONField()
    id = serializers.CharField()


class PaymentUzumCallbackSerializer(serializers.Serializer):
    """Uzum payment callback serializer"""
    
    transaction_id = serializers.CharField()
    merchant_id = serializers.CharField()
    order_id = serializers.CharField()
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    status = serializers.CharField()
    signature = serializers.CharField()


class PaymentStatusSerializer(serializers.Serializer):
    """Payment status check serializer"""
    
    transaction_id = serializers.CharField()
    status = serializers.ChoiceField(choices=PaymentStatus.choices)
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    paid_at = serializers.DateTimeField(required=False)
