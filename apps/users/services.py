import logging
import random
import string
from django.utils import timezone
from datetime import timedelta
from django.core.cache import cache
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken
from apps.users.models import OTP, User

logger = logging.getLogger(__name__)


class OTPService:
    """OTP management service with spam protection"""
    
    OTP_CODE_LENGTH = 6
    OTP_EXPIRY_MINUTES = 5
    MAX_OTP_ATTEMPTS = 5
    SPAM_LIMIT_SECONDS = 60
    
    @staticmethod
    def generate_otp(phone: str):
        """Generate and send OTP to phone number"""
        # Redis spam protection
        cache_key = f"otp_spam_{phone}"
        if cache.get(cache_key):
            return None, "Please wait 1 minute before requesting another SMS."

        code = "".join(random.choices(string.digits, k=OTPService.OTP_CODE_LENGTH))
        expires_at = timezone.now() + timedelta(minutes=OTPService.OTP_EXPIRY_MINUTES)
        
        # Delete expired OTPs
        OTP.objects.filter(phone=phone, is_verified=False, expires_at__lt=timezone.now()).delete()
        
        otp = OTP.objects.create(
            phone=phone,
            code=code,
            expires_at=expires_at
        )
        
        # Set spam limit in Redis
        cache.set(cache_key, True, OTPService.SPAM_LIMIT_SECONDS)
        
        logger.info(f"OTP generated for {phone}")
        # TODO: Integrate with SMS service (Twilio, AWS SNS, etc)
        # send_sms_task.delay(phone, code)
        print(f"DEBUG: SMS Code for {phone} is {code}")
        
        return otp, None

    @staticmethod
    def verify_otp(phone: str, code: str):
        """Verify OTP code and return user"""
        otp = OTP.objects.filter(
            phone=phone, 
            code=code, 
            is_verified=False,
            expires_at__gt=timezone.now()
        ).last()

        if not otp:
            return False, "Invalid or expired code."

        otp.attempts += 1
        otp.save()
        
        if otp.attempts >= OTPService.MAX_OTP_ATTEMPTS:
            return False, "Too many attempts. Please request a new code."

        otp.is_verified = True
        otp.save()

        # Mark user as verified
        user, created = User.objects.get_or_create(phone=phone)
        user.is_phone_verified = True
        user.save()

        return user, None


class AuthService:
    """Authentication service with JWT tokens"""
    
    @staticmethod
    def get_tokens_for_user(user: User) -> dict:
        """Get JWT tokens for user"""
        refresh = RefreshToken.for_user(user)
        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
    
    @staticmethod
    def get_user_from_phone(phone: str) -> User:
        """Get user by phone number"""
        try:
            return User.objects.get(phone=phone)
        except User.DoesNotExist:
            return None
