import logging
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.referrals.models import Referral
from apps.referrals.serializers import (
    ReferralSerializer, ReferralListSerializer,
    ReferralStatsSerializer
)
from apps.osago.services.business import ReferralService

logger = logging.getLogger(__name__)


class ReferralViewSet(viewsets.ReadOnlyModelViewSet):
    """Referral endpoints"""
    
    permission_classes = [IsAuthenticated]
    filterset_fields = ['status']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Return referrals for current user"""
        return Referral.objects.filter(referrer=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ReferralListSerializer
        return ReferralSerializer
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get referral statistics"""
        stats = ReferralService.get_referral_stats(request.user)
        serializer = ReferralStatsSerializer(stats)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def link(self, request):
        """Get referral link"""
        referral_code = request.user.referral_code
        referral_link = f"{request.build_absolute_uri('/')}osago?ref={referral_code}"
        
        return Response({
            'referral_code': referral_code,
            'referral_link': referral_link
        })
