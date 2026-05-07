from django.db import models
from django.conf import settings
from apps.common.models import BaseModel

class PolicyStatus(models.TextChoices):
    PENDING = "PENDING", "Kutilmoqda"
    CALCULATED = "CALCULATED", "Hisoblangan"
    PAYMENT_PENDING = "PAYMENT_PENDING", "To'lov kutilmoqda"
    PAID = "PAID", "To'langan"
    ACTIVE = "ACTIVE", "Faol"
    FAILED = "FAILED", "Muvaffaqiyatsiz"
    CANCELLED = "CANCELLED", "Bekor qilingan"

class Policy(BaseModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="policies")
    order_id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    policy_number = models.CharField(max_length=100, unique=True, null=True, blank=True)
    
    gov_number = models.CharField(max_length=20)
    tech_passport = models.CharField(max_length=20)
    
    premium = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    
    status = models.CharField(
        max_length=20, 
        choices=PolicyStatus.choices, 
        default=PolicyStatus.PENDING
    )
    
    pdf_file = models.FileField(upload_to="policies/pdfs/", null=True, blank=True)
    raw_response = models.JSONField(null=True, blank=True)

    class Meta:
        verbose_name = "Policy"
        verbose_name_plural = "Policies"
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['policy_number']),
        ]

    def __str__(self):
        return f"{self.policy_number or 'New Policy'} - {self.gov_number}"
