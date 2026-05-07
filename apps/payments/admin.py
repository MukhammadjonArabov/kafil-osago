from django.contrib import admin
from apps.payments.models import Payment, PaymentStatus


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """Payment admin"""
    
    list_display = ['transaction_id', 'policy', 'provider', 'amount', 'status', 'paid_at']
    list_filter = ['status', 'provider', 'created_at', 'paid_at']
    search_fields = ['transaction_id', 'policy__policy_number', 'policy__user__phone']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Payment Information', {
            'fields': ('id', 'policy', 'provider', 'transaction_id')
        }),
        ('Amount & Status', {
            'fields': ('amount', 'status', 'paid_at')
        }),
        ('Response', {
            'fields': ('response',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['export_as_csv', 'mark_as_success', 'mark_as_failed']
    
    def export_as_csv(self, request, queryset):
        """Export payments as CSV"""
        import csv
        from django.http import HttpResponse
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="payments.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Transaction ID', 'Policy', 'Provider', 'Amount', 'Status', 'Paid At'])
        
        for payment in queryset:
            writer.writerow([
                payment.transaction_id,
                payment.policy.policy_number,
                payment.get_provider_display(),
                payment.amount,
                payment.get_status_display(),
                payment.paid_at
            ])
        
        return response
    export_as_csv.short_description = 'Export to CSV'
    
    def mark_as_success(self, request, queryset):
        """Mark selected payments as success"""
        from apps.osago.services.business import PaymentService
        from apps.osago.models import PolicyStatus
        
        count = 0
        for payment in queryset:
            if payment.status != PaymentStatus.SUCCESS:
                PaymentService.mark_payment_success(payment)
                count += 1
        
        self.message_user(request, f'{count} payments marked as success')
    mark_as_success.short_description = 'Mark as Success'
    
    def mark_as_failed(self, request, queryset):
        """Mark selected payments as failed"""
        from apps.osago.services.business import PaymentService
        
        count = 0
        for payment in queryset:
            if payment.status != PaymentStatus.FAILED:
                PaymentService.mark_payment_failed(payment)
                count += 1
        
        self.message_user(request, f'{count} payments marked as failed')
    mark_as_failed.short_description = 'Mark as Failed'
