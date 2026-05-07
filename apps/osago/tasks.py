import logging
from celery import shared_task
from django.core.files.base import ContentFile
from apps.osago.models import Policy, PolicyStatus
from apps.osago.services.kafil import KafilService
from apps.osago.services.policy import PolicyService

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_sms_task(self, phone: str, code: str):
    """
    Send SMS with OTP code
    
    This task should be integrated with your SMS provider (Twilio, AWS SNS, etc)
    """
    try:
        # TODO: Integrate with SMS service
        logger.info(f"SMS sent to {phone}")
        return {'status': 'success', 'message': f'SMS sent to {phone}'}
    except Exception as e:
        logger.error(f"Failed to send SMS: {e}")
        # Retry with exponential backoff
        raise self.retry(exc=e)


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def generate_policy_pdf_task(self, policy_id: str):
    """Generate PDF for policy"""
    try:
        policy = Policy.objects.get(id=policy_id)
        
        policy_data = {
            'policy_number': policy.policy_number,
            'start_date': str(policy.start_date),
            'end_date': str(policy.end_date),
            'owner_name': policy.user.full_name,
            'owner_phone': policy.user.phone,
            'gov_number': policy.gov_number,
            'tech_passport': policy.tech_passport,
            'premium': str(policy.premium),
        }
        
        pdf_bytes = PolicyService.generate_pdf(policy_data)
        
        # Save PDF
        policy.pdf_file.save(
            f"{policy.policy_number}.pdf",
            ContentFile(pdf_bytes),
            save=True
        )
        
        logger.info(f"PDF generated for policy: {policy.policy_number}")
        return {'status': 'success', 'policy_id': str(policy_id)}
        
    except Policy.DoesNotExist:
        logger.error(f"Policy not found: {policy_id}")
        return {'status': 'failed', 'error': 'Policy not found'}
    except Exception as e:
        logger.error(f"Failed to generate PDF: {e}")
        raise self.retry(exc=e)


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def sync_policy_status_task(self, policy_id: str):
    """Sync policy status with KAFIL API"""
    try:
        policy = Policy.objects.get(id=policy_id)
        
        if not policy.policy_number:
            logger.warning(f"Policy has no policy_number: {policy_id}")
            return {'status': 'skipped', 'reason': 'No policy_number'}
        
        kafil_service = KafilService()
        result, error = kafil_service.get_policy_status(policy.policy_number)
        
        if error:
            logger.error(f"Failed to sync policy status: {error}")
            raise Exception(error)
        
        # Update policy status based on response
        status_mapping = {
            'active': PolicyStatus.ACTIVE,
            'pending': PolicyStatus.PAYMENT_PENDING,
            'issued': PolicyStatus.ACTIVE,
            'cancelled': PolicyStatus.CANCELLED,
        }
        
        new_status = status_mapping.get(result.get('status', 'pending').lower())
        if new_status and new_status != policy.status:
            policy.status = new_status
            policy.raw_response = result
            policy.save()
            logger.info(f"Policy status updated: {policy.policy_number} -> {new_status}")
        
        return {'status': 'success', 'policy_number': policy.policy_number}
        
    except Policy.DoesNotExist:
        logger.error(f"Policy not found: {policy_id}")
        return {'status': 'failed', 'error': 'Policy not found'}
    except Exception as e:
        logger.error(f"Failed to sync policy status: {e}")
        raise self.retry(exc=e)


@shared_task(bind=True, max_retries=3, default_retry_delay=600)
def retry_failed_policy_creation_task(self, policy_id: str):
    """Retry creating policy that failed"""
    try:
        policy = Policy.objects.get(id=policy_id)
        
        if policy.status != PolicyStatus.FAILED:
            logger.warning(f"Policy is not in FAILED status: {policy_id}")
            return {'status': 'skipped', 'reason': 'Policy not failed'}
        
        kafil_service = KafilService()
        policy_result, error = kafil_service.create_policy({
            'gov_number': policy.gov_number,
            'tech_passport': policy.tech_passport,
            'start_date': str(policy.start_date),
            'end_date': str(policy.end_date),
            'premium': float(policy.premium),
        })
        
        if error:
            logger.error(f"Retry failed: {error}")
            raise Exception(error)
        
        policy.policy_number = policy_result.get('policy_number')
        policy.order_id = policy_result.get('order_id')
        policy.status = PolicyStatus.ACTIVE
        policy.raw_response = policy_result
        policy.save()
        
        logger.info(f"Policy created successfully on retry: {policy.policy_number}")
        return {'status': 'success', 'policy_number': policy.policy_number}
        
    except Policy.DoesNotExist:
        logger.error(f"Policy not found: {policy_id}")
        return {'status': 'failed', 'error': 'Policy not found'}
    except Exception as e:
        logger.error(f"Retry failed: {e}")
        raise self.retry(exc=e)


@shared_task
def cleanup_expired_otps_task():
    """Cleanup expired OTP records"""
    from django.utils import timezone
    from apps.users.models import OTP
    
    deleted_count, _ = OTP.objects.filter(
        is_verified=False,
        expires_at__lt=timezone.now()
    ).delete()
    
    logger.info(f"Deleted {deleted_count} expired OTP records")
    return {'status': 'success', 'deleted_count': deleted_count}
