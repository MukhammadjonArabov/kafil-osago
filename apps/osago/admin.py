from django.contrib import admin
from apps.osago.models import Policy, PolicyStatus


@admin.register(Policy)
class PolicyAdmin(admin.ModelAdmin):
    """Policy admin"""
    
    list_display = ['policy_number', 'user', 'gov_number', 'premium', 'status', 'created_at']
    list_filter = ['status', 'created_at', 'start_date', 'end_date']
    search_fields = ['policy_number', 'gov_number', 'tech_passport', 'user__phone']
    readonly_fields = ['id', 'order_id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Policy Information', {
            'fields': ('id', 'user', 'policy_number', 'order_id', 'status')
        }),
        ('Vehicle Information', {
            'fields': ('gov_number', 'tech_passport')
        }),
        ('Insurance Details', {
            'fields': ('premium', 'start_date', 'end_date')
        }),
        ('Files & Data', {
            'fields': ('pdf_file', 'raw_response'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['export_as_csv', 'regenerate_pdf', 'retry_api_request']
    
    def export_as_csv(self, request, queryset):
        """Export selected policies as CSV"""
        import csv
        from django.http import HttpResponse
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="policies.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Policy Number', 'Phone', 'Gov Number', 'Premium', 'Status', 'Created'])
        
        for policy in queryset:
            writer.writerow([
                policy.policy_number,
                policy.user.phone,
                policy.gov_number,
                policy.premium,
                policy.get_status_display(),
                policy.created_at
            ])
        
        return response
    export_as_csv.short_description = 'Export selected policies to CSV'
    
    def regenerate_pdf(self, request, queryset):
        """Regenerate PDF for selected policies"""
        from apps.osago.tasks import generate_policy_pdf_task
        
        count = 0
        for policy in queryset:
            if policy.policy_number:
                generate_policy_pdf_task.delay(str(policy.id))
                count += 1
        
        self.message_user(request, f'{count} PDF generation tasks queued')
    regenerate_pdf.short_description = 'Regenerate PDF'
    
    def retry_api_request(self, request, queryset):
        """Retry API request for failed policies"""
        from apps.osago.tasks import retry_failed_policy_creation_task
        
        failed_policies = queryset.filter(status=PolicyStatus.FAILED)
        count = 0
        for policy in failed_policies:
            retry_failed_policy_creation_task.delay(str(policy.id))
            count += 1
        
        self.message_user(request, f'{count} retry tasks queued')
    retry_api_request.short_description = 'Retry API request'
