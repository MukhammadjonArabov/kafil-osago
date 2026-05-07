import logging
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.core.files.base import ContentFile
from django.db import transaction
from apps.osago.models import Policy, PolicyStatus
from apps.osago.serializers import (
    PolicyListSerializer, PolicyDetailSerializer,
    PolicyCreateSerializer, PolicyCalculateSerializer,
    PolicyCalculateResponseSerializer
)
from apps.osago.services.kafil import KafilService, KafilAPIException
from apps.osago.services.policy import PolicyService
from apps.osago.services.business import PaymentService, ReferralService

logger = logging.getLogger(__name__)


class PolicyViewSet(viewsets.ModelViewSet):
    """Policy management endpoints"""
    
    permission_classes = [IsAuthenticated]
    filterset_fields = ['status']
    search_fields = ['policy_number', 'gov_number']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Return policies for current user"""
        return Policy.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'list':
            return PolicyListSerializer
        elif self.action == 'retrieve':
            return PolicyDetailSerializer
        elif self.action == 'create':
            return PolicyCreateSerializer
        elif self.action == 'calculate_premium':
            return PolicyCalculateSerializer
        return PolicyListSerializer
    
    def create(self, request, *args, **kwargs):
        """Create new policy"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            policy = serializer.save()
            
            # Validate vehicle with KAFIL
            kafil_service = KafilService()
            validate_result, error = kafil_service.validate_vehicle(
                gov_number=policy.gov_number,
                tech_passport=policy.tech_passport
            )
            
            if error:
                policy.status = PolicyStatus.FAILED
                policy.raw_response = {'error': error}
                policy.save()
                return Response(
                    {'detail': error},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Calculate premium
            calc_result, error = kafil_service.calculate_policy({
                'gov_number': policy.gov_number,
                'tech_passport': policy.tech_passport,
                'start_date': str(policy.start_date),
                'end_date': str(policy.end_date),
            })
            
            if error:
                policy.status = PolicyStatus.FAILED
                policy.raw_response = {'error': error}
                policy.save()
                return Response(
                    {'detail': error},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            policy.premium = calc_result.get('premium', 0)
            policy.status = PolicyStatus.CALCULATED
            policy.raw_response = calc_result
            policy.save()
            
            return Response(
                PolicyDetailSerializer(policy).data,
                status=status.HTTP_201_CREATED
            )
            
        except Exception as e:
            logger.error(f"Failed to create policy: {e}")
            return Response(
                {'detail': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['post'])
    def calculate_premium(self, request):
        """Calculate insurance premium"""
        serializer = PolicyCalculateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            kafil_service = KafilService()
            result, error = kafil_service.calculate_policy({
                'gov_number': serializer.validated_data['gov_number'],
                'tech_passport': serializer.validated_data['tech_passport'],
                'start_date': str(serializer.validated_data['start_date']),
                'end_date': str(serializer.validated_data['end_date']),
            })
            
            if error:
                return Response(
                    {'detail': error},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            response_serializer = PolicyCalculateResponseSerializer({
                'premium': result.get('premium', 0),
                'currency': result.get('currency', 'UZS'),
                'start_date': serializer.validated_data['start_date'],
                'end_date': serializer.validated_data['end_date'],
                'details': result.get('details', {})
            })
            
            return Response(response_serializer.data)
            
        except Exception as e:
            logger.error(f"Premium calculation failed: {e}")
            return Response(
                {'detail': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail='pk', methods=['post'])
    def download_pdf(self, request, pk=None):
        """Download policy PDF"""
        policy = self.get_object()
        
        try:
            kafil_service = KafilService()
            pdf_bytes, error = kafil_service.download_policy_pdf(policy.policy_number)
            
            if error:
                return Response(
                    {'detail': error},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Save PDF to policy
            policy.pdf_file.save(
                f"{policy.policy_number}.pdf",
                ContentFile(pdf_bytes),
                save=True
            )
            
            return Response({
                'detail': 'PDF downloaded successfully',
                'pdf_url': policy.pdf_file.url
            })
            
        except Exception as e:
            logger.error(f"PDF download failed: {e}")
            return Response(
                {'detail': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail='pk', methods=['post'])
    def confirm_payment(self, request, pk=None):
        """Confirm policy payment and issue policy"""
        policy = self.get_object()
        
        if policy.status != PolicyStatus.CALCULATED:
            return Response(
                {'detail': 'Policy must be in CALCULATED status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            with transaction.atomic():
                # Create payment record
                payment = PaymentService.create_payment(
                    policy=policy,
                    provider=request.data.get('provider', 'CLICK'),
                    transaction_id=request.data.get('transaction_id'),
                    amount=policy.premium
                )
                
                # Mark payment as successful
                PaymentService.mark_payment_success(payment)
                
                # Apply referral bonus if applicable
                ReferralService.apply_referral_bonus(policy.user)
                
                # Issue policy with KAFIL
                kafil_service = KafilService()
                policy_result, error = kafil_service.create_policy({
                    'gov_number': policy.gov_number,
                    'tech_passport': policy.tech_passport,
                    'start_date': str(policy.start_date),
                    'end_date': str(policy.end_date),
                    'premium': float(policy.premium),
                })
                
                if error:
                    policy.status = PolicyStatus.FAILED
                    policy.save()
                    return Response(
                        {'detail': error},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                policy.policy_number = policy_result.get('policy_number')
                policy.order_id = policy_result.get('order_id')
                policy.status = PolicyStatus.ACTIVE
                policy.raw_response = policy_result
                policy.save()
                
                return Response(
                    PolicyDetailSerializer(policy).data,
                    status=status.HTTP_200_OK
                )
                
        except Exception as e:
            logger.error(f"Payment confirmation failed: {e}")
            return Response(
                {'detail': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
