from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError
from comptes.models import User, PrestataireProfile
from prestations.models import Service, ServiceOption
from decimal import Decimal


class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', _('En attente')),
        ('accepted', _('Acceptée')),
        ('rejected', _('Refusée')),
        ('confirmed', _('Confirmée')),
        ('in_progress', _('En cours')),
        ('completed', _('Terminée')),
        ('cancelled', _('Annulée')),
        ('refunded', _('Remboursée')),
    ]
    
    CANCELLATION_REASON_CHOICES = [
        ('client', _('Annulé par le client')),
        ('provider', _('Annulé par le prestataire')),
        ('system', _('Annulé par le système')),
        ('no_show', _('Absence')),
        ('other', _('Autre')),
    ]
    
    client = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='bookings',
        verbose_name=_('Client')
    )
    prestataire = models.ForeignKey(
        PrestataireProfile,
        on_delete=models.CASCADE,
        related_name='bookings',
        verbose_name=_('Prestataire')
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name='bookings',
        verbose_name=_('Service')
    )
    booking_reference = models.CharField(
        max_length=20,
        unique=True,
        verbose_name=_('Référence de réservation')
    )
    
    # Date et heure
    scheduled_date = models.DateField(
        verbose_name=_('Date prévue')
    )
    scheduled_start_time = models.TimeField(
        verbose_name=_('Heure de début prévue')
    )
    scheduled_end_time = models.TimeField(
        verbose_name=_('Heure de fin prévue')
    )
    duration_hours = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        verbose_name=_('Durée (heures)')
    )
    
    # Adresse d'intervention
    address_line1 = models.CharField(
        max_length=255,
        verbose_name=_('Adresse ligne 1')
    )
    address_line2 = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_('Adresse ligne 2')
    )
    city = models.CharField(
        max_length=100,
        verbose_name=_('Ville')
    )
    postal_code = models.CharField(
        max_length=10,
        verbose_name=_('Code postal')
    )
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        blank=True,
        null=True,
        verbose_name=_('Latitude')
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        blank=True,
        null=True,
        verbose_name=_('Longitude')
    )
    
    # Instructions et notes
    special_instructions = models.TextField(
        blank=True,
        verbose_name=_('Instructions spéciales')
    )
    internal_notes = models.TextField(
        blank=True,
        verbose_name=_('Notes internes')
    )
    
    # Prix et paiement
    service_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        verbose_name=_('Prix du service')
    )
    options_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0.00,
        verbose_name=_('Prix des options')
    )
    travel_fee = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=0.00,
        verbose_name=_('Frais de déplacement')
    )
    total_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        verbose_name=_('Prix total')
    )
    
    # Statut et suivi
    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name=_('Statut')
    )
    is_recurring = models.BooleanField(
        default=False,
        verbose_name=_('Récurrent')
    )
    recurrence_pattern = models.CharField(
        max_length=20,
        blank=True,
        choices=[
            ('weekly', _('Hebdomadaire')),
            ('biweekly', _('Toutes les 2 semaines')),
            ('monthly', _('Mensuel')),
        ],
        verbose_name=_('Fréquence de récurrence')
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
    accepted_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Acceptée le')
    )
    started_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Commencée le')
    )
    completed_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Terminée le')
    )
    cancelled_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Annulée le')
    )
    
    # Annulation
    cancellation_reason = models.CharField(
        max_length=20,
        choices=CANCELLATION_REASON_CHOICES,
        blank=True,
        verbose_name=_('Raison d\'annulation')
    )
    cancellation_notes = models.TextField(
        blank=True,
        verbose_name=_('Notes d\'annulation')
    )

    class Meta:
        db_table = 'reservations'
        verbose_name = _('Réservation')
        verbose_name_plural = _('Réservations')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.booking_reference} - {self.client} - {self.service.name}"

    def clean(self):
        if self.scheduled_start_time >= self.scheduled_end_time:
            raise ValidationError(_('L\'heure de fin doit être après l\'heure de début'))

    def save(self, *args, **kwargs):
        if not self.booking_reference:
            from datetime import datetime
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            self.booking_reference = f"BK{timestamp}{self.pk or ''}"
        
        # Calculer le prix total
        self.total_price = self.service_price + self.options_price + self.travel_fee
        
        super().save(*args, **kwargs)

    @property
    def full_address(self):
        parts = [self.address_line1, self.address_line2, self.city, self.postal_code]
        return ', '.join(filter(None, parts))

    @property
    def duration_formatted(self):
        hours = int(self.duration_hours)
        minutes = int((self.duration_hours - hours) * 60)
        if minutes > 0:
            return f"{hours}h{minutes:02d}"
        return f"{hours}h"


class BookingOption(models.Model):
    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name='selected_options',
        verbose_name=_('Réservation')
    )
    service_option = models.ForeignKey(
        ServiceOption,
        on_delete=models.CASCADE,
        verbose_name=_('Option de service')
    )
    quantity = models.PositiveIntegerField(
        default=1,
        verbose_name=_('Quantité')
    )
    unit_price = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        verbose_name=_('Prix unitaire')
    )
    total_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        verbose_name=_('Prix total')
    )

    class Meta:
        db_table = 'options_reservations'
        verbose_name = _('Option de réservation')
        verbose_name_plural = _('Options de réservations')
        unique_together = ['booking', 'service_option']

    def __str__(self):
        return f"{self.booking.booking_reference} - {self.service_option.name}"

    def save(self, *args, **kwargs):
        self.total_price = self.unit_price * self.quantity
        super().save(*args, **kwargs)


class BookingStatusHistory(models.Model):
    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name='status_history',
        verbose_name=_('Réservation')
    )
    previous_status = models.CharField(
        max_length=15,
        choices=Booking.STATUS_CHOICES,
        verbose_name=_('Statut précédent')
    )
    new_status = models.CharField(
        max_length=15,
        choices=Booking.STATUS_CHOICES,
        verbose_name=_('Nouveau statut')
    )
    changed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name=_('Modifié par')
    )
    notes = models.TextField(
        blank=True,
        verbose_name=_('Notes')
    )
    changed_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Modifié le')
    )

    class Meta:
        db_table = 'historique_statuts_reservations'
        verbose_name = _('Historique de statut')
        verbose_name_plural = _('Historiques de statuts')
        ordering = ['-changed_at']

    def __str__(self):
        return f"{self.booking.booking_reference} - {self.previous_status} → {self.new_status}"


class BookingMessage(models.Model):
    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name=_('Réservation')
    )
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name=_('Expéditeur')
    )
    message = models.TextField(
        verbose_name=_('Message')
    )
    is_read = models.BooleanField(
        default=False,
        verbose_name=_('Lu')
    )
    sent_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Envoyé le')
    )
    read_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Lu le')
    )

    class Meta:
        db_table = 'messages_reservations'
        verbose_name = _('Message de réservation')
        verbose_name_plural = _('Messages de réservations')
        ordering = ['sent_at']

    def __str__(self):
        return f"{self.booking.booking_reference} - {self.sender.username}"