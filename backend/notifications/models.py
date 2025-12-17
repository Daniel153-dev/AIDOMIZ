from django.db import models
from django.utils.translation import gettext_lazy as _
from comptes.models import User


class NotificationTemplate(models.Model):
    NOTIFICATION_TYPE_CHOICES = [
        ('booking_created', _('Réservation créée')),
        ('booking_accepted', _('Réservation acceptée')),
        ('booking_rejected', _('Réservation refusée')),
        ('booking_cancelled', _('Réservation annulée')),
        ('booking_completed', _('Réservation terminée')),
        ('payment_succeeded', _('Paiement réussi')),
        ('payment_failed', _('Paiement échoué')),
        ('refund_processed', _('Remboursement traité')),
        ('review_received', _('Avis reçu')),
        ('message_received', _('Message reçu')),
        ('profile_verified', _('Profil vérifié')),
        ('profile_rejected', _('Profil rejeté')),
        ('reminder_booking', _('Rappel de réservation')),
        ('promotional', _('Promotionnel')),
    ]
    
    notification_type = models.CharField(
        max_length=30,
        choices=NOTIFICATION_TYPE_CHOICES,
        unique=True,
        verbose_name=_('Type de notification')
    )
    title_template = models.CharField(
        max_length=200,
        verbose_name=_('Modèle de titre')
    )
    message_template = models.TextField(
        verbose_name=_('Modèle de message')
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('Actif')
    )
    send_push = models.BooleanField(
        default=True,
        verbose_name=_('Envoyer push')
    )
    send_email = models.BooleanField(
        default=False,
        verbose_name=_('Envoyer email')
    )
    send_sms = models.BooleanField(
        default=False,
        verbose_name=_('Envoyer SMS')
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
        db_table = 'modeles_notifications'
        verbose_name = _('Modèle de notification')
        verbose_name_plural = _('Modèles de notifications')

    def __str__(self):
        return f"{self.get_notification_type_display()}"


class Notification(models.Model):
    PRIORITY_CHOICES = [
        ('low', _('Faible')),
        ('normal', _('Normal')),
        ('high', _('Élevée')),
        ('urgent', _('Urgent')),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name=_('User')
    )
    notification_type = models.CharField(
        max_length=30,
        choices=NotificationTemplate.NOTIFICATION_TYPE_CHOICES,
        verbose_name=_('Type de notification')
    )
    title = models.CharField(
        max_length=200,
        verbose_name=_('Titre')
    )
    message = models.TextField(
        verbose_name=_('Message')
    )
    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default='normal',
        verbose_name=_('Priorité')
    )
    
    # Liens et données
    action_url = models.URLField(
        blank=True,
        verbose_name=_('URL d\'action')
    )
    metadata = models.JSONField(
        default=dict,
        blank=True,
        verbose_name=_('Métadonnées')
    )
    
    # Statut de lecture
    is_read = models.BooleanField(
        default=False,
        verbose_name=_('Lu')
    )
    read_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Lu le')
    )
    
    # Statut d'envoi
    is_sent_push = models.BooleanField(
        default=False,
        verbose_name=_('Push envoyé')
    )
    is_sent_email = models.BooleanField(
        default=False,
        verbose_name=_('Email envoyé')
    )
    is_sent_sms = models.BooleanField(
        default=False,
        verbose_name=_('SMS envoyé')
    )
    
    # Horodatage
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Créée le')
    )
    sent_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Envoyée le')
    )
    expires_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Expire le')
    )

    class Meta:
        db_table = 'notifications'
        verbose_name = _('Notification')
        verbose_name_plural = _('Notifications')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.title}"


class NotificationPreference(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='notification_preferences',
        verbose_name=_('User')
    )
    
    # Préférences générales
    enable_push_notifications = models.BooleanField(
        default=True,
        verbose_name=_('Notifications push')
    )
    enable_email_notifications = models.BooleanField(
        default=True,
        verbose_name=_('Notifications email')
    )
    enable_sms_notifications = models.BooleanField(
        default=False,
        verbose_name=_('Notifications SMS')
    )
    
    # Préférences par type
    booking_notifications = models.BooleanField(
        default=True,
        verbose_name=_('Notifications de réservation')
    )
    payment_notifications = models.BooleanField(
        default=True,
        verbose_name=_('Notifications de paiement')
    )
    review_notifications = models.BooleanField(
        default=True,
        verbose_name=_('Notifications d\'avis')
    )
    message_notifications = models.BooleanField(
        default=True,
        verbose_name=_('Notifications de messages')
    )
    promotional_notifications = models.BooleanField(
        default=False,
        verbose_name=_('Notifications promotionnelles')
    )
    
    # Heures de silence
    quiet_hours_start = models.TimeField(
        blank=True,
        null=True,
        verbose_name=_('Début heures de silence')
    )
    quiet_hours_end = models.TimeField(
        blank=True,
        null=True,
        verbose_name=_('Fin heures de silence')
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Créées le')
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Modifiées le')
    )

    class Meta:
        db_table = 'preferences_notifications'
        verbose_name = _('Préférences de notification')
        verbose_name_plural = _('Préférences de notifications')

    def __str__(self):
        return f"Préférences de {self.user.username}"


class DeviceToken(models.Model):
    PLATFORM_CHOICES = [
        ('ios', _('iOS')),
        ('android', _('Android')),
        ('web', _('Web')),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='device_tokens',
        verbose_name=_('User')
    )
    token = models.CharField(
        max_length=255,
        unique=True,
        verbose_name=_('Token')
    )
    platform = models.CharField(
        max_length=10,
        choices=PLATFORM_CHOICES,
        verbose_name=_('Plateforme')
    )
    device_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_('ID de l\'appareil')
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('Actif')
    )
    last_used = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Dernière utilisation')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Créé le')
    )

    class Meta:
        db_table = 'tokens_appareils'
        verbose_name = _('Token d\'appareil')
        verbose_name_plural = _('Tokens d\'appareils')
        unique_together = ['user', 'token']

    def __str__(self):
        return f"{self.user.username} - {self.get_platform_display()}"


class NotificationLog(models.Model):
    notification = models.ForeignKey(
        Notification,
        on_delete=models.CASCADE,
        related_name='logs',
        verbose_name=_('Notification')
    )
    channel = models.CharField(
        max_length=10,
        choices=[
            ('push', _('Push')),
            ('email', _('Email')),
            ('sms', _('SMS')),
        ],
        verbose_name=_('Canal')
    )
    status = models.CharField(
        max_length=10,
        choices=[
            ('sent', _('Envoyé')),
            ('delivered', _('Livré')),
            ('failed', _('Échoué')),
            ('bounced', _('Rejeté')),
        ],
        verbose_name=_('Statut')
    )
    external_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_('ID externe')
    )
    error_message = models.TextField(
        blank=True,
        verbose_name=_('Message d\'erreur')
    )
    sent_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Envoyé le')
    )

    class Meta:
        db_table = 'logs_notifications'
        verbose_name = _('Log de notification')
        verbose_name_plural = _('Logs de notifications')
        ordering = ['-sent_at']

    def __str__(self):
        return f"{self.notification.user.username} - {self.get_channel_display()} - {self.get_status_display()}"