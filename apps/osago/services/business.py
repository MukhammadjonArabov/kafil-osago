import logging
from decimal import Decimal
from django.db import transaction
from django.utils import timezone
from datetime import timedelta
from apps.payments.models import Payment, PaymentStatus
from apps.osago.models import Policy, PolicyStatus
from apps.referrals.models import Referral, ReferralStatus

logger = logging.getLogger(__name__)


class PaymentService:
    """Payment processing service"""
    
    @staticmethod
    def create_payment(
        policy: Policy,
        provider: str,
        transaction_id: str,
        amount: Decimal
    ) -> Payment:
        """Create payment record"""
        payment, created = Payment.objects.get_or_create(
            transaction_id=transaction_id,
            defaults={
                'policy': policy,
                'provider': provider,
                'amount': amount,
                'status': PaymentStatus.PENDING
            }
        )
        
        if not created:
            logger.warning(f"Payment already exists: {transaction_id}")
        
        logger.info(f"Payment created: {transaction_id}")
        return payment
    
    @staticmethod
    @transaction.atomic
    def mark_payment_success(payment: Payment, response: dict = None) -> bool:
        """
        Mark payment as successful and update policy
        
        Args:
            payment: Payment instance
            response: Payment provider response
            
        Returns:
            bool: Success status
        """
        try:
            payment.status = PaymentStatus.SUCCESS
            payment.paid_at = timezone.now()
            if response:
                payment.response = response
            payment.save()
            
            # Update policy status
            payment.policy.status = PolicyStatus.PAID
            payment.policy.save()
            
            logger.info(f"Payment marked successful: {payment.transaction_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to mark payment successful: {e}")
            return False
    
    @staticmethod
    @transaction.atomic
    def mark_payment_failed(payment: Payment, error_msg: str = None) -> bool:
        """Mark payment as failed"""
        try:
            payment.status = PaymentStatus.FAILED
            if error_msg:
                payment.response = {'error': error_msg}
            payment.save()
            
            logger.info(f"Payment marked failed: {payment.transaction_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to mark payment as failed: {e}")
            return False
    
    @staticmethod
    def is_duplicate_payment(transaction_id: str) -> bool:
        """Check if payment already exists"""
        return Payment.objects.filter(
            transaction_id=transaction_id,
            status=PaymentStatus.SUCCESS
        ).exists()


class ReferralService:
    """Referral system service"""
    
    REFERRAL_BONUS_PERCENTAGE = 5  # 5% of policy premium
    
    @staticmethod
    def apply_referral_bonus(referred_user) -> bool:
        """
        Apply referral bonus when user's referred user buys a policy
        
        Args:
            referred_user: User that was referred
            
        Returns:
            bool: Success status
        """
        try:
            # Check if user was referred
            if not referred_user.referred_by:
                return False
            
            # Get referred user's latest paid policy
            policy = Policy.objects.filter(
                user=referred_user,
                status=PolicyStatus.PAID
            ).order_by('-created_at').first()
            
            if not policy:
                return False
            
            # Calculate bonus
            bonus_amount = policy.premium * Decimal(ReferralService.REFERRAL_BONUS_PERCENTAGE) / 100
            
            # Get or create referral record
            referral, created = Referral.objects.get_or_create(
                referrer=referred_user.referred_by,
                referred_user=referred_user,
                defaults={
                    'bonus_amount': bonus_amount,
                    'status': ReferralStatus.COMPLETED,
                    'completed_at': timezone.now()
                }
            )
            
            if created:
                logger.info(f"Referral bonus applied: {referred_user.referred_by.phone} -> {referred_user.phone}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to apply referral bonus: {e}")
            return False
    
    @staticmethod
    def get_referral_stats(user) -> dict:
        """Get referral statistics for user"""
        stats = {
            'total_referrals': user.referrals.count(),
            'completed_referrals': user.referrals_created.filter(status=ReferralStatus.COMPLETED).count(),
            'total_bonus': 0
        }
        
        total_bonus = user.referrals_created.aggregate(
            total=__import__('django.db.models', fromlist=['Sum']).Sum('bonus_amount')
        )['total']
        stats['total_bonus'] = total_bonus or 0
        
        return stats
