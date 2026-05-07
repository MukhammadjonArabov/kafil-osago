import logging
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.payments.models import Payment
from apps.payments.serializers import (
    PaymentSerializer, PaymentStatusSerializer,
    PaymentClickCallbackSerializer
)

logger = logging.getLogger(__name__)


class PaymentViewSet(viewsets.ReadOnlyModelViewSet):
    """Payment endpoints"""
    
    permission_classes = [IsAuthenticated]
    serializer_class = PaymentSerializer
    filterset_fields = ['status', 'provider']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Return payments for current user's policies"""
        return Payment.objects.filter(policy__user=self.request.user)
    
    @action(detail=False, methods=['post'])
    def check_status(self, request):
        """Check payment status"""
        serializer = PaymentStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            payment = Payment.objects.get(
                transaction_id=serializer.validated_data['transaction_id'],
                policy__user=request.user
            )
            
            return Response(
                PaymentSerializer(payment).data,
                status=status.HTTP_200_OK
            )
        except Payment.DoesNotExist:
            return Response(
                {'detail': 'Payment not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['post'])
    def click_callback(self, request):
        """Handle Click payment callback"""
        serializer = PaymentClickCallbackSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            transaction_id = serializer.validated_data['click_trans_id']
            error = serializer.validated_data.get('error')
            
            payment = Payment.objects.get(transaction_id=transaction_id)
            
            if error:
                from apps.osago.services.business import PaymentService
                PaymentService.mark_payment_failed(payment, error)
                return Response({'error': 'Payment failed'}, status=status.HTTP_400_BAD_REQUEST)
            
            # Mark as success
            from apps.osago.services.business import PaymentService
            PaymentService.mark_payment_success(payment, serializer.validated_data)
            
            return Response({'success': True})
            
        except Payment.DoesNotExist:
            return Response(
                {'detail': 'Payment not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            logger.error(f"Click callback error: {e}")
            return Response(
                {'detail': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
