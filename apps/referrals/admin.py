from django.contrib import admin
from apps.referrals.models import Referral, ReferralStatus


@admin.register(Referral)
class ReferralAdmin(admin.ModelAdmin):
    """Referral admin"""
    
    list_display = ['referrer', 'referred_user', 'bonus_amount', 'status', 'created_at']
    list_filter = ['status', 'created_at', 'completed_at']
    search_fields = ['referrer__phone', 'referred_user__phone']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Referral Information', {
            'fields': ('id', 'referrer', 'referred_user')
        }),
        ('Bonus', {
            'fields': ('bonus_amount', 'status', 'completed_at')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['export_as_csv', 'mark_as_completed']
    
    def export_as_csv(self, request, queryset):
        """Export referrals as CSV"""
        import csv
        from django.http import HttpResponse
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="referrals.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Referrer', 'Referred User', 'Bonus Amount', 'Status', 'Completed At'])
        
        for referral in queryset:
            writer.writerow([
                referral.referrer.phone,
                referral.referred_user.phone,
                referral.bonus_amount,
                referral.get_status_display(),
                referral.completed_at
            ])
        
        return response
    export_as_csv.short_description = 'Export to CSV'
    
    def mark_as_completed(self, request, queryset):
        """Mark referrals as completed"""
        from django.utils import timezone
        
        count = queryset.filter(status=ReferralStatus.PENDING).update(
            status=ReferralStatus.COMPLETED,
            completed_at=timezone.now()
        )
        
        self.message_user(request, f'{count} referrals marked as completed')
    mark_as_completed.short_description = 'Mark as Completed'
