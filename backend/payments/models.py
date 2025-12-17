from django.db import models
from django.conf import settings
from decimal import Decimal

class StripeAccount(models.Model):
    """
    Compte Stripe Connect pour les prestataires
    Permet aux prestataires de recevoir des paiements et de faire des retraits
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='stripe_account'
    )
    stripe_account_id = models.CharField(max_length=255, unique=True, null=True, blank=True)
    is_onboarded = models.BooleanField(default=False)  # True si onboarding Stripe Connect complété
    onboarding_completed_at = models.DateTimeField(null=True, blank=True)
    
    # Informations sur le compte
    charges_enabled = models.BooleanField(default=False)  # Peut recevoir des paiements
    payouts_enabled = models.BooleanField(default=False)  # Peut faire des retraits
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'payments_stripe_accounts'
        verbose_name = 'Compte Stripe'
        verbose_name_plural = 'Comptes Stripe'
    
    def __str__(self):
        return f"Stripe Account - {self.user.username}"


class Payment(models.Model):
    """
    Paiement effectué par un client à un prestataire
    """
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('processing', 'En traitement'),
        ('succeeded', 'Réussi'),
        ('failed', 'Échoué'),
        ('refunded', 'Remboursé'),
    ]
    
    # Utilisateurs impliqués
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='payments_sent'
    )
    provider = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='payments_received'
    )
    
    # Montants
    amount = models.DecimalField(max_digits=10, decimal_places=2)  # Montant total payé par le client
    platform_fee = models.DecimalField(max_digits=10, decimal_places=2)  # Commission de 15%
    provider_amount = models.DecimalField(max_digits=10, decimal_places=2)  # Montant reçu par le prestataire
    
    # Stripe
    payment_intent_id = models.CharField(max_length=255, unique=True)
    transfer_id = models.CharField(max_length=255, null=True, blank=True)  # Transfer vers le prestataire
    
    # Statut
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    description = models.TextField(blank=True)
    
    # Métadonnées
    conversation_id = models.IntegerField(null=True, blank=True)  # Lié à une conversation
    
    # Statut de retrait
    withdrawn = models.BooleanField(default=False)  # True si ce paiement a été retiré
    withdrawn_at = models.DateTimeField(null=True, blank=True)  # Date du retrait
    payout = models.ForeignKey('Payout', on_delete=models.SET_NULL, null=True, blank=True, related_name='included_payments')  # Retrait associé
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'payments_payments'
        verbose_name = 'Paiement'
        verbose_name_plural = 'Paiements'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Paiement {self.id} - {self.amount}€ ({self.status})"
    
    def save(self, *args, **kwargs):
        # Calculer automatiquement la commission et le montant du prestataire
        if not self.platform_fee:
            self.platform_fee = (self.amount * Decimal('0.15')).quantize(Decimal('0.01'))
        if not self.provider_amount:
            self.provider_amount = self.amount - self.platform_fee
        super().save(*args, **kwargs)


class Payout(models.Model):
    """
    Demande de retrait d'argent par un prestataire
    """
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('approved', 'Approuvé'),
        ('paid', 'Payé'),
        ('refused', 'Refusé'),
        ('cancelled', 'Annulé'),
    ]
    
    provider = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='payouts'
    )
    
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    stripe_payout_id = models.CharField(max_length=255, null=True, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Informations de carte bancaire (pour le retrait)
    card_holder_name = models.CharField(max_length=255, blank=True)  # Nom sur la carte
    card_last4 = models.CharField(max_length=4, blank=True)  # 4 derniers chiffres
    card_expiry = models.CharField(max_length=7, blank=True)  # Format: MM/YYYY
    
    # Raison du refus (si refusé)
    refusal_reason = models.TextField(blank=True)
    
    # Informations bancaires legacy (masquées pour sécurité)
    bank_account_last4 = models.CharField(max_length=4, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    refused_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'payments_payouts'
        verbose_name = 'Retrait'
        verbose_name_plural = 'Retraits'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Retrait {self.id} - {self.amount}€ ({self.status})"


class Balance(models.Model):
    """
    Solde disponible d'un prestataire
    """
    provider = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='balance'
    )
    
    available = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # Solde disponible pour retrait
    pending = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # Solde en attente (paiements récents)
    
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'payments_balances'
        verbose_name = 'Solde'
        verbose_name_plural = 'Soldes'
    
    def __str__(self):
        return f"Solde {self.provider.username} - {self.available}€"
