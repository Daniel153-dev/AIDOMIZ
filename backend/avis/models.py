from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from comptes.models import User, PrestataireProfile
from reservations.models import Booking


class Review(models.Model):
    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE,
        related_name='review',
        verbose_name=_('Réservation')
    )
    reviewer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reviews_given',
        verbose_name=_('Évaluateur')
    )
    prestataire = models.ForeignKey(
        PrestataireProfile,
        on_delete=models.CASCADE,
        related_name='reviews_received',
        verbose_name=_('Prestataire')
    )
    
    # Évaluations (1-5 étoiles)
    overall_rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name=_('Note globale')
    )
    quality_rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name=_('Qualité du service')
    )
    punctuality_rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name=_('Ponctualité')
    )
    communication_rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name=_('Communication')
    )
    value_rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name=_('Rapport qualité/prix')
    )
    
    # Commentaires
    title = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('Titre')
    )
    comment = models.TextField(
        blank=True,
        verbose_name=_('Commentaire')
    )
    
    # Recommandation
    would_recommend = models.BooleanField(
        default=True,
        verbose_name=_('Recommanderait')
    )
    
    # Photos optionnelles
    photos = models.JSONField(
        default=list,
        blank=True,
        verbose_name=_('Photos')
    )
    
    # Réponse du prestataire
    prestataire_response = models.TextField(
        blank=True,
        verbose_name=_('Réponse du prestataire')
    )
    prestataire_response_date = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Date de réponse du prestataire')
    )
    
    # Statut de modération
    is_approved = models.BooleanField(
        default=True,
        verbose_name=_('Approuvé')
    )
    is_featured = models.BooleanField(
        default=False,
        verbose_name=_('Mis en avant')
    )
    moderation_notes = models.TextField(
        blank=True,
        verbose_name=_('Notes de modération')
    )
    
    # Horodatage
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Créé le')
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Modifié le')
    )

    class Meta:
        db_table = 'avis'
        verbose_name = _('Avis')
        verbose_name_plural = _('Avis')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.reviewer.username} → {self.prestataire} ({self.overall_rating}/5)"

    @property
    def average_rating(self):
        ratings = [
            self.overall_rating,
            self.quality_rating,
            self.punctuality_rating,
            self.communication_rating,
            self.value_rating
        ]
        return sum(ratings) / len(ratings)


class ReviewHelpful(models.Model):
    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name='helpful_votes',
        verbose_name=_('Avis')
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name=_('User')
    )
    is_helpful = models.BooleanField(
        verbose_name=_('Utile')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Créé le')
    )

    class Meta:
        db_table = 'votes_utilite_avis'
        verbose_name = _('Vote d\'utilité')
        verbose_name_plural = _('Votes d\'utilité')
        unique_together = ['review', 'user']

    def __str__(self):
        helpful_text = "Utile" if self.is_helpful else "Pas utile"
        return f"{self.user.username} - {helpful_text}"


class ReviewReport(models.Model):
    REPORT_REASON_CHOICES = [
        ('inappropriate', _('Contenu inapproprié')),
        ('fake', _('Faux avis')),
        ('spam', _('Spam')),
        ('offensive', _('Offensant')),
        ('personal_info', _('Informations personnelles')),
        ('other', _('Autre')),
    ]
    
    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name='reports',
        verbose_name=_('Avis')
    )
    reporter = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name=_('Rapporteur')
    )
    reason = models.CharField(
        max_length=20,
        choices=REPORT_REASON_CHOICES,
        verbose_name=_('Raison')
    )
    description = models.TextField(
        blank=True,
        verbose_name=_('Description')
    )
    is_resolved = models.BooleanField(
        default=False,
        verbose_name=_('Résolu')
    )
    resolved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='resolved_reports',
        verbose_name=_('Résolu par')
    )
    resolution_notes = models.TextField(
        blank=True,
        verbose_name=_('Notes de résolution')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Créé le')
    )
    resolved_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Résolu le')
    )

    class Meta:
        db_table = 'signalements_avis'
        verbose_name = _('Signalement d\'avis')
        verbose_name_plural = _('Signalements d\'avis')
        unique_together = ['review', 'reporter']

    def __str__(self):
        return f"Signalement #{self.pk} - {self.get_reason_display()}"