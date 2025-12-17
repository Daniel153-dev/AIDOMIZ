from django.db import models
from django.utils.translation import gettext_lazy as _
from comptes.models import User, PrestataireProfile
from reservations.models import Booking


class PaymentMethod(models.Model):
    PAYMENT_TYPE_CHOICES = [
        ('card', _('Carte bancaire')),
        ('apple_pay', _('Apple Pay')),
        ('google_pay', _('Google Pay')),
        ('paypal', _('PayPal')),
        ('bank_transfer', _('Virement bancaire')),
        ('wallet', _('Portefeuille interne')),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='payment_methods',
        verbose_name=_('User')
    )
    payment_type = models.CharField(
        max_length=20,
        choices=PAYMENT_TYPE_CHOICES,
        verbose_name=_('Type de paiement')
    )
    is_default = models.BooleanField(
        default=False,
        verbose_name=_('Méthode par défaut')
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('Active')
    )
    
    # Pour les cartes
    card_last_four = models.CharField(
        max_length=4,
        blank=True,
        verbose_name=_('4 derniers chiffres')
    )
    card_brand = models.CharField(
        max_length=20,
        blank=True,
        verbose_name=_('Marque de carte')
    )
    card_exp_month = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name=_('Mois d\'expiration')
    )
    card_exp_year = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name=_('Année d\'expiration')
    )
    
    # Identifiants externes (Stripe, PayPal, etc.)
    external_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_('ID externe')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Créée le')
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Modifiée le')
    )

    class Meta:
        db_table = 'methodes_paiement'
        verbose_name = _('Méthode de paiement')
        verbose_name_plural = _('Méthodes de paiement')

    def __str__(self):
        if self.payment_type == 'card' and self.card_last_four:
            return f"{self.get_payment_type_display()} ****{self.card_last_four}"
        return self.get_payment_type_display()

    def save(self, *args, **kwargs):
        # Si cette méthode est définie comme par défaut, retirer le statut par défaut des autres
        if self.is_default:
            PaymentMethod.objects.filter(
                user=self.user,
                is_default=True
            ).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)


class PaymentTransaction(models.Model):
    TRANSACTION_TYPE_CHOICES = [
        ('payment', _('Paiement')),
        ('refund', _('Remboursement')),
        ('payout', _('Versement prestataire')),
        ('fee', _('Commission')),
    ]
    
    STATUS_CHOICES = [
        ('pending', _('En attente')),
        ('processing', _('En cours de traitement')),
        ('succeeded', _('Réussie')),
        ('failed', _('Échouée')),
        ('cancelled', _('Annulée')),
        ('refunded', _('Remboursée')),
    ]
    
    transaction_id = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_('ID de transaction')
    )
    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name='transactions',
        verbose_name=_('Réservation')
    )
    transaction_type = models.CharField(
        max_length=15,
        choices=TRANSACTION_TYPE_CHOICES,
        verbose_name=_('Type de transaction')
    )
    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name=_('Statut')
    )
    
    # Montants
    amount = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        verbose_name=_('Montant')
    )
    currency = models.CharField(
        max_length=3,
        default='EUR',
        verbose_name=_('Devise')
    )
    platform_fee = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=0.00,
        verbose_name=_('Commission plateforme')
    )
    
    # Méthode de paiement utilisée
    payment_method = models.ForeignKey(
        PaymentMethod,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('Méthode de paiement')
    )
    
    # Identifiants externes (Stripe, PayPal, etc.)
    external_transaction_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_('ID transaction externe')
    )
    external_fee = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=0.00,
        verbose_name=_('Frais externe')
    )
    
    # Métadonnées
    metadata = models.JSONField(
        default=dict,
        blank=True,
        verbose_name=_('Métadonnées')
    )
    
    # Notes et raisons
    notes = models.TextField(
        blank=True,
        verbose_name=_('Notes')
    )
    failure_reason = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('Raison de l\'échec')
    )
    
    # Horodatage
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Créée le')
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Modifiée le')
    )
    processed_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Traitée le')
    )

    class Meta:
        db_table = 'transactions_paiement'
        verbose_name = _('Transaction de paiement')
        verbose_name_plural = _('Transactions de paiement')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.transaction_id} - {self.get_transaction_type_display()} - {self.amount}€"

    def save(self, *args, **kwargs):
        if not self.transaction_id:
            from datetime import datetime
            import uuid
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            short_uuid = str(uuid.uuid4())[:8]
            self.transaction_id = f"TXN{timestamp}{short_uuid}"
        super().save(*args, **kwargs)


class Refund(models.Model):
    REFUND_REASON_CHOICES = [
        ('client_request', _('Demande du client')),
        ('provider_cancellation', _('Annulation du prestataire')),
        ('service_not_delivered', _('Service non rendu')),
        ('quality_issue', _('Problème de qualité')),
        ('dispute', _('Litige')),
        ('system_error', _('Erreur système')),
        ('other', _('Autre')),
    ]
    
    STATUS_CHOICES = [
        ('requested', _('Demandée')),
        ('approved', _('Approuvée')),
        ('rejected', _('Rejetée')),
        ('processing', _('En cours de traitement')),
        ('completed', _('Terminée')),
        ('failed', _('Échouée')),
    ]
    
    refund_id = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_('ID de remboursement')
    )
    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name='refunds',
        verbose_name=_('Réservation')
    )
    original_transaction = models.ForeignKey(
        PaymentTransaction,
        on_delete=models.CASCADE,
        related_name='refunds',
        verbose_name=_('Transaction originale')
    )
    
    # Montant du remboursement
    refund_amount = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        verbose_name=_('Montant du remboursement')
    )
    refund_fee = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=0.00,
        verbose_name=_('Frais de remboursement')
    )
    
    # Raison et statut
    reason = models.CharField(
        max_length=30,
        choices=REFUND_REASON_CHOICES,
        verbose_name=_('Raison')
    )
    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='requested',
        verbose_name=_('Statut')
    )
    
    # Demandeur
    requested_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='requested_refunds',
        verbose_name=_('Demandé par')
    )
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_refunds',
        verbose_name=_('Approuvé par')
    )
    
    # Notes
    description = models.TextField(
        blank=True,
        verbose_name=_('Description')
    )
    admin_notes = models.TextField(
        blank=True,
        verbose_name=_('Notes administrateur')
    )
    
    # Identifiant externe
    external_refund_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_('ID remboursement externe')
    )
    
    # Horodatage
    requested_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Demandé le')
    )
    approved_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Approuvé le')
    )
    completed_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Terminé le')
    )

    class Meta:
        db_table = 'remboursements'
        verbose_name = _('Remboursement')
        verbose_name_plural = _('Remboursements')
        ordering = ['-requested_at']

    def __str__(self):
        return f"{self.refund_id} - {self.refund_amount}€"

    def save(self, *args, **kwargs):
        if not self.refund_id:
            from datetime import datetime
            import uuid
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            short_uuid = str(uuid.uuid4())[:8]
            self.refund_id = f"REF{timestamp}{short_uuid}"
        super().save(*args, **kwargs)


class Wallet(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='wallet',
        verbose_name=_('User')
    )
    balance = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        verbose_name=_('Solde')
    )
    currency = models.CharField(
        max_length=3,
        default='EUR',
        verbose_name=_('Devise')
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('Actif')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Créé le')
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Modifié le')
    )

    class Meta:
        db_table = 'portefeuilles'
        verbose_name = _('Portefeuille')
        verbose_name_plural = _('Portefeuilles')

    def __str__(self):
        return f"{self.user.username} - {self.balance}€"


class WalletTransaction(models.Model):
    TRANSACTION_TYPE_CHOICES = [
        ('credit', _('Crédit')),
        ('debit', _('Débit')),
    ]
    
    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.CASCADE,
        related_name='transactions',
        verbose_name=_('Portefeuille')
    )
    transaction_type = models.CharField(
        max_length=10,
        choices=TRANSACTION_TYPE_CHOICES,
        verbose_name=_('Type de transaction')
    )
    amount = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        verbose_name=_('Montant')
    )
    balance_before = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_('Solde avant')
    )
    balance_after = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_('Solde après')
    )
    description = models.CharField(
        max_length=200,
        verbose_name=_('Description')
    )
    reference_transaction = models.ForeignKey(
        PaymentTransaction,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('Transaction de référence')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Créée le')
    )

    class Meta:
        db_table = 'transactions_portefeuilles'
        verbose_name = _('Transaction de portefeuille')
        verbose_name_plural = _('Transactions de portefeuilles')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.wallet.user.username} - {self.get_transaction_type_display()} {self.amount}€"