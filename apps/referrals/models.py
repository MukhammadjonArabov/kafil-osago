from django.db import models
from django.conf import settings
from apps.common.models import BaseModel


class ReferralStatus(models.TextChoices):
    PENDING = "PENDING", "Kutilmoqda"
    ACTIVATED = "ACTIVATED", "Faollashtirildi"
    COMPLETED = "COMPLETED", "Tugatildi"
    REJECTED = "REJECTED", "Rad etildi"


class Referral(BaseModel):
    referrer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='referrals_created'
    )
    referred_user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='referral_relation'
    )
    bonus_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    status = models.CharField(
        max_length=20,
        choices=ReferralStatus.choices,
        default=ReferralStatus.PENDING
    )
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Referral"
        verbose_name_plural = "Referrals"
        unique_together = ('referrer', 'referred_user')
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['referrer']),
        ]

    def __str__(self):
        return f"{self.referrer.phone} -> {self.referred_user.phone}"
