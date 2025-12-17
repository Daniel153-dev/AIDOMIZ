from django.contrib import admin
from .models import StripeAccount, Payment, Payout, Balance

@admin.register(StripeAccount)
class StripeAccountAdmin(admin.ModelAdmin):
    list_display = ['user', 'stripe_account_id', 'is_onboarded', 'charges_enabled', 'payouts_enabled', 'created_at']
    list_filter = ['is_onboarded', 'charges_enabled', 'payouts_enabled']
    search_fields = ['user__username', 'user__email', 'stripe_account_id']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['id', 'client', 'provider', 'amount', 'platform_fee', 'provider_amount', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['client__username', 'provider__username', 'payment_intent_id']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Utilisateurs', {
            'fields': ('client', 'provider')
        }),
        ('Montants', {
            'fields': ('amount', 'platform_fee', 'provider_amount')
        }),
        ('Stripe', {
            'fields': ('payment_intent_id', 'transfer_id')
        }),
        ('Statut', {
            'fields': ('status', 'description')
        }),
        ('Métadonnées', {
            'fields': ('conversation_id', 'created_at', 'updated_at')
        }),
    )

@admin.register(Payout)
class PayoutAdmin(admin.ModelAdmin):
    list_display = ['id', 'provider', 'amount', 'status', 'created_at', 'paid_at']
    list_filter = ['status', 'created_at']
    search_fields = ['provider__username', 'stripe_payout_id']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Balance)
class BalanceAdmin(admin.ModelAdmin):
    list_display = ['provider', 'available', 'pending', 'updated_at']
    search_fields = ['provider__username']
    readonly_fields = ['updated_at']
