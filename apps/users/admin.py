from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from apps.users.models import User, OTP


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom User admin"""
    
    list_display = ['phone', 'full_name', 'is_phone_verified', 'referral_code', 'created_at']
    list_filter = ['is_phone_verified', 'is_active', 'created_at']
    search_fields = ['phone', 'full_name', 'referral_code']
    readonly_fields = ['id', 'referral_code', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Authentication', {
            'fields': ('phone', 'password')
        }),
        ('Personal Info', {
            'fields': ('full_name', 'referred_by', 'referral_code')
        }),
        ('Verification', {
            'fields': ('is_phone_verified',)
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('phone', 'password1', 'password2')
        }),
    )
    
    ordering = ('-created_at',)


@admin.register(OTP)
class OTPAdmin(admin.ModelAdmin):
    """OTP admin"""
    
    list_display = ['phone', 'code', 'is_verified', 'is_expired', 'attempts', 'created_at']
    list_filter = ['is_verified', 'created_at']
    search_fields = ['phone', 'code']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('OTP Information', {
            'fields': ('id', 'phone', 'code', 'expires_at')
        }),
        ('Status', {
            'fields': ('is_verified', 'attempts')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def is_expired(self, obj):
        return obj.is_expired()
    is_expired.boolean = True
    is_expired.short_description = 'Expired'
