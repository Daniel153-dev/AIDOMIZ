from rest_framework import serializers
from .models import StripeAccount, Payment, Payout, Balance

class StripeAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = StripeAccount
        fields = ['id', 'stripe_account_id', 'is_onboarded', 'charges_enabled', 'payouts_enabled', 'created_at']
        read_only_fields = ['id', 'created_at']

class PaymentSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source='client.get_full_name', read_only=True)
    provider_name = serializers.CharField(source='provider.get_full_name', read_only=True)
    
    class Meta:
        model = Payment
        fields = [
            'id', 'client', 'client_name', 'provider', 'provider_name',
            'amount', 'platform_fee', 'provider_amount',
            'payment_intent_id', 'status', 'description',
            'conversation_id', 'created_at'
        ]
        read_only_fields = ['id', 'platform_fee', 'provider_amount', 'created_at']

class PayoutSerializer(serializers.ModelSerializer):
    provider_name = serializers.CharField(source='provider.get_full_name', read_only=True)
    
    class Meta:
        model = Payout
        fields = [
            'id', 'provider', 'provider_name', 'amount',
            'status', 'bank_account_last4', 'created_at', 'paid_at'
        ]
        read_only_fields = ['id', 'status', 'created_at', 'paid_at']

class BalanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Balance
        fields = ['id', 'provider', 'available', 'pending', 'updated_at']
        read_only_fields = ['id', 'updated_at']
