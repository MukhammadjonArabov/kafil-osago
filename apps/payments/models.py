from django.db import models
from django.conf import settings
from apps.common.models import BaseModel


class PaymentProvider(models.TextChoices):
    CLICK = "CLICK", "Click"
    PAYME = "PAYME", "Payme"
    UZUM = "UZUM", "Uzum"


class PaymentStatus(models.TextChoices):
    PENDING = "PENDING", "Kutilmoqda"
    SUCCESS = "SUCCESS", "Muvaffaqiyatli"
    FAILED = "FAILED", "Muvaffaqiyatsiz"
    CANCELLED = "CANCELLED", "Bekor qilingan"


class Payment(BaseModel):
    policy = models.OneToOneField('osago.Policy', on_delete=models.CASCADE, related_name='payment')
    provider = models.CharField(max_length=20, choices=PaymentProvider.choices)
    transaction_id = models.CharField(max_length=255, unique=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)
    
    response = models.JSONField(null=True, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Payment"
        verbose_name_plural = "Payments"
        indexes = [
            models.Index(fields=['transaction_id']),
            models.Index(fields=['status']),
            models.Index(fields=['provider']),
        ]

    def __str__(self):
        return f"{self.transaction_id} - {self.status}"
