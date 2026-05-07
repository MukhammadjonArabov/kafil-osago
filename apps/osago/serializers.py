from rest_framework import serializers
from django.conf import settings
from apps.osago.models import Policy, PolicyStatus
from apps.osago.services.kafil import KafilService


class PolicyListSerializer(serializers.ModelSerializer):
    """Policy list serializer"""
    
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Policy
        fields = [
            'id', 'policy_number', 'gov_number', 'premium',
            'status', 'status_display', 'start_date', 'end_date',
            'created_at'
        ]
        read_only_fields = fields


class PolicyDetailSerializer(serializers.ModelSerializer):
    """Policy detail serializer"""
    
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    owner = serializers.StringRelatedField(source='user', read_only=True)
    
    class Meta:
        model = Policy
        fields = [
            'id', 'owner', 'order_id', 'policy_number',
            'gov_number', 'tech_passport', 'premium',
            'start_date', 'end_date', 'status', 'status_display',
            'pdf_file', 'raw_response', 'created_at', 'updated_at'
        ]
        read_only_fields = fields


class PolicyCreateSerializer(serializers.Serializer):
    """Create policy serializer"""
    
    gov_number = serializers.CharField(
        max_length=20,
        help_text="Government vehicle registration number"
    )
    tech_passport = serializers.CharField(
        max_length=20,
        help_text="Technical passport number"
    )
    owner_name = serializers.CharField(
        max_length=255,
        required=False
    )
    owner_phone = serializers.CharField(
        max_length=20,
        required=False
    )
    start_date = serializers.DateField(
        help_text="Policy start date (YYYY-MM-DD)"
    )
    end_date = serializers.DateField(
        help_text="Policy end date (YYYY-MM-DD)"
    )
    
    def validate(self, data):
        if data['end_date'] <= data['start_date']:
            raise serializers.ValidationError("End date must be after start date")
        return data
    
    def create(self, validated_data):
        """Create policy instance"""
        user = self.context['request'].user
        
        # Create policy
        policy = Policy.objects.create(
            user=user,
            gov_number=validated_data['gov_number'],
            tech_passport=validated_data['tech_passport'],
            start_date=validated_data['start_date'],
            end_date=validated_data['end_date'],
            status=PolicyStatus.PENDING
        )
        
        return policy


class PolicyCalculateSerializer(serializers.Serializer):
    """Calculate policy premium serializer"""
    
    gov_number = serializers.CharField(max_length=20)
    tech_passport = serializers.CharField(max_length=20)
    start_date = serializers.DateField()
    end_date = serializers.DateField()
    
    def validate(self, data):
        if data['end_date'] <= data['start_date']:
            raise serializers.ValidationError("End date must be after start date")
        return data


class PolicyCalculateResponseSerializer(serializers.Serializer):
    """Premium calculation response"""
    
    premium = serializers.DecimalField(max_digits=12, decimal_places=2)
    currency = serializers.CharField()
    start_date = serializers.DateField()
    end_date = serializers.DateField()
    details = serializers.JSONField(required=False)
