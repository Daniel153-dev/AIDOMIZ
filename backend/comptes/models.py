from django.contrib.auth.models import AbstractUser
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField
from django.utils.translation import gettext_lazy as _
from django.utils import timezone


class User(AbstractUser):
    USER_TYPE_CHOICES = [
        ('client', _('Client')),
        ('provider', _('Prestataire')),
        ('admin', _('Administrateur')),
    ]
    
    user_type = models.CharField(
        max_length=10,
        choices=USER_TYPE_CHOICES,
        default='client',
        verbose_name=_('Type d\'utilisateur')
    )
    phone_number = PhoneNumberField(
        blank=True,
        null=True,
        verbose_name=_('Numéro de téléphone')
    )
    is_phone_verified = models.BooleanField(
        default=False,
        verbose_name=_('Téléphone vérifié')
    )
    is_email_verified = models.BooleanField(
        default=False,
        verbose_name=_('Email vérifié')
    )
    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        blank=True,
        null=True,
        verbose_name=_('Photo de profil')
    )
    date_of_birth = models.DateField(
        blank=True,
        null=True,
        verbose_name=_('Date de naissance')
    )
    address_line1 = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_('Adresse ligne 1')
    )
    address_line2 = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_('Adresse ligne 2')
    )
    city = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_('Ville')
    )
    postal_code = models.CharField(
        max_length=10,
        blank=True,
        verbose_name=_('Code postal')
    )
    country = models.CharField(
        max_length=2,
        default='FR',
        verbose_name=_('Pays')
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
    preferred_language = models.CharField(
        max_length=5,
        default='fr',
        choices=[('fr', 'Français'), ('en', 'English')],
        verbose_name=_('Langue préférée')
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
    
    # Champs pour l'abonnement boutique
    boutique_trial_start = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Début essai boutique'),
        help_text=_('Date de début de la période d\'essai gratuit de 3 jours')
    )
    boutique_subscription_end = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Fin abonnement boutique'),
        help_text=_('Date de fin de l\'abonnement mensuel (30 jours après paiement)')
    )
    boutique_paid = models.BooleanField(
        default=False,
        verbose_name=_('Boutique payée'),
        help_text=_('Indique si l\'utilisateur a déjà payé au moins une fois')
    )

    # Champs pour le statut en ligne
    last_seen = models.DateTimeField(
        default=timezone.now,
        verbose_name=_('Dernière activité'),
        help_text=_('Dernière fois que l\'utilisateur a été actif')
    )
    is_online = models.BooleanField(
        default=False,
        verbose_name=_('En ligne'),
        help_text=_('Indique si l\'utilisateur est actuellement en ligne')
    )

    class Meta:
        db_table = 'utilisateurs'
        verbose_name = _('Utilisateur')
        verbose_name_plural = _('Utilisateurs')

    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"

    @property
    def full_address(self):
        parts = [self.address_line1, self.address_line2, self.city, self.postal_code]
        return ', '.join(filter(None, parts))


class PrestataireProfile(models.Model):
    VERIFICATION_STATUS_CHOICES = [
        ('pending', _('En attente')),
        ('verified', _('Vérifié')),
        ('rejected', _('Rejeté')),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='prestataire_profile',
        verbose_name=_('Utilisateur')
    )
    service_categories = models.ManyToManyField(
        'prestations.ServiceCategory',
        related_name='prestataires',
        blank=True,
        verbose_name=_('Catégories de services')
    )
    business_name = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('Nom de l\'entreprise')
    )
    siret = models.CharField(
        max_length=14,
        blank=True,
        verbose_name=_('SIRET')
    )
    description = models.TextField(
        blank=True,
        verbose_name=_('Description')
    )
    experience_years = models.PositiveIntegerField(
        default=0,
        verbose_name=_('Années d\'expérience')
    )
    hourly_rate = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name=_('Tarif horaire')
    )
    travel_distance_km = models.PositiveIntegerField(
        default=20,
        verbose_name=_('Distance de déplacement (km)')
    )
    travel_fee_per_km = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=0.50,
        verbose_name=_('Frais de déplacement par km')
    )
    verification_status = models.CharField(
        max_length=10,
        choices=VERIFICATION_STATUS_CHOICES,
        default='pending',
        verbose_name=_('Statut de vérification')
    )
    is_available = models.BooleanField(
        default=True,
        verbose_name=_('Disponible')
    )
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.00,
        verbose_name=_('Note moyenne')
    )
    total_reviews = models.PositiveIntegerField(
        default=0,
        verbose_name=_('Nombre total d\'avis')
    )
    total_bookings = models.PositiveIntegerField(
        default=0,
        verbose_name=_('Nombre total de réservations')
    )
    acceptance_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=100.00,
        verbose_name=_('Taux d\'acceptation (%)')
    )
    auto_accept_bookings = models.BooleanField(
        default=False,
        verbose_name=_('Acceptation automatique')
    )
    portfolio_images = models.JSONField(
        default=list,
        blank=True,
        verbose_name=_('Images du portfolio')
    )
    languages_spoken = models.JSONField(
        default=list,
        blank=True,
        verbose_name=_('Langues parlées')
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
        db_table = 'profils_prestataires'
        verbose_name = _('Profil Prestataire')
        verbose_name_plural = _('Profils Prestataires')

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - {self.business_name or 'Prestataire'}"


class DocumentVerification(models.Model):
    DOCUMENT_TYPE_CHOICES = [
        ('identity', _('Pièce d\'identité')),
        ('kbis', _('Extrait KBIS')),
        ('insurance', _('Assurance professionnelle')),
        ('certification', _('Certification')),
        ('diploma', _('Diplôme')),
    ]
    
    prestataire = models.ForeignKey(
        PrestataireProfile,
        on_delete=models.CASCADE,
        related_name='documents',
        verbose_name=_('Prestataire')
    )
    document_type = models.CharField(
        max_length=20,
        choices=DOCUMENT_TYPE_CHOICES,
        verbose_name=_('Type de document')
    )
    document_file = models.FileField(
        upload_to='verification_documents/',
        verbose_name=_('Fichier du document')
    )
    is_verified = models.BooleanField(
        default=False,
        verbose_name=_('Vérifié')
    )
    verification_notes = models.TextField(
        blank=True,
        verbose_name=_('Notes de vérification')
    )
    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Téléchargé le')
    )
    verified_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Vérifié le')
    )

    class Meta:
        db_table = 'documents_verification'
        verbose_name = _('Document de vérification')
        verbose_name_plural = _('Documents de vérification')
        unique_together = ['prestataire', 'document_type']

    def __str__(self):
        return f"{self.prestataire} - {self.get_document_type_display()}"


class Availability(models.Model):
    DAYS_OF_WEEK = [
        (0, _('Lundi')),
        (1, _('Mardi')),
        (2, _('Mercredi')),
        (3, _('Jeudi')),
        (4, _('Vendredi')),
        (5, _('Samedi')),
        (6, _('Dimanche')),
    ]
    
    prestataire = models.ForeignKey(
        PrestataireProfile,
        on_delete=models.CASCADE,
        related_name='availabilities',
        verbose_name=_('Prestataire')
    )
    day_of_week = models.IntegerField(
        choices=DAYS_OF_WEEK,
        verbose_name=_('Jour de la semaine')
    )
    start_time = models.TimeField(
        verbose_name=_('Heure de début')
    )
    end_time = models.TimeField(
        verbose_name=_('Heure de fin')
    )
    is_available = models.BooleanField(
        default=True,
        verbose_name=_('Disponible')
    )

    class Meta:
        db_table = 'disponibilites'
        verbose_name = _('Disponibilité')
        verbose_name_plural = _('Disponibilités')
        unique_together = ['prestataire', 'day_of_week', 'start_time']

    def __str__(self):
        return f"{self.prestataire} - {self.get_day_of_week_display()} {self.start_time}-{self.end_time}"


class SpecialAvailability(models.Model):
    prestataire = models.ForeignKey(
        PrestataireProfile,
        on_delete=models.CASCADE,
        related_name='special_availabilities',
        verbose_name=_('Prestataire')
    )
    date = models.DateField(
        verbose_name=_('Date')
    )
    start_time = models.TimeField(
        blank=True,
        null=True,
        verbose_name=_('Heure de début')
    )
    end_time = models.TimeField(
        blank=True,
        null=True,
        verbose_name=_('Heure de fin')
    )
    is_available = models.BooleanField(
        default=True,
        verbose_name=_('Disponible')
    )
    reason = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_('Raison')
    )

    class Meta:
        db_table = 'disponibilites_speciales'
        verbose_name = _('Disponibilité spéciale')
        verbose_name_plural = _('Disponibilités spéciales')
        unique_together = ['prestataire', 'date']

    def __str__(self):
        status = "Disponible" if self.is_available else "Indisponible"
        return f"{self.prestataire} - {self.date} ({status})"


class Conversation(models.Model):
    """Conversation entre deux utilisateurs"""
    participant1 = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='conversations_as_participant1',
        verbose_name=_('Participant 1')
    )
    participant2 = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='conversations_as_participant2',
        verbose_name=_('Participant 2')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Créée le')
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Mise à jour le')
    )

    class Meta:
        db_table = 'conversations'
        verbose_name = _('Conversation')
        verbose_name_plural = _('Conversations')
        unique_together = ['participant1', 'participant2']
        ordering = ['-updated_at']

    def __str__(self):
        return f"Conversation entre {self.participant1.username} et {self.participant2.username}"


class Message(models.Model):
    """Message dans une conversation"""
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name=_('Conversation')
    )
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_messages',
        verbose_name=_('Expéditeur')
    )
    content = models.TextField(
        verbose_name=_('Contenu')
    )
    image_url = models.URLField(
        max_length=500,
        blank=True,
        null=True,
        verbose_name=_('URL de l\'image')
    )
    product = models.ForeignKey(
        'Produit',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='messages',
        verbose_name=_('Produit associé')
    )
    is_read = models.BooleanField(
        default=False,
        verbose_name=_('Lu')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Envoyé le')
    )

    class Meta:
        db_table = 'messages'
        verbose_name = _('Message')
        verbose_name_plural = _('Messages')
        ordering = ['created_at']

    def __str__(self):
        return f"Message de {self.sender.username} à {self.created_at}"


class Produit(models.Model):
    """Produit mis en vente par un utilisateur"""
    CATEGORIES = [
        ('Mode et accessoires', _('Mode et accessoires')),
        ('Électronique et tech', _('Électronique et tech')),
        ('Maison et déco', _('Maison et déco')),
        ('Beauté et soins', _('Beauté et soins')),
        ('Santé et bien-être', _('Santé et bien-être')),
        ('Enfant et bébé', _('Enfant et bébé')),
        ('Alimentation et boisson', _('Alimentation et boisson')),
        ('Livre et éducation', _('Livre et éducation')),
        ('Divertissement', _('Divertissement')),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='produits',
        verbose_name=_('Utilisateur')
    )
    nom = models.CharField(
        max_length=200,
        verbose_name=_('Nom du produit')
    )
    prix = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_('Prix')
    )
    pays = models.CharField(
        max_length=100,
        verbose_name=_('Pays')
    )
    photo = models.ImageField(
        upload_to='product_images/',
        verbose_name=_('Photo du produit')
    )
    stock = models.IntegerField(
        verbose_name=_('Stock')
    )
    categorie = models.CharField(
        max_length=50,
        choices=CATEGORIES,
        verbose_name=_('Catégorie')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Créé le')
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Modifié le')
    )
    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_('Expire le'),
        help_text=_('Date d\'expiration automatique (30 jours après la création)')
    )

    class Meta:
        db_table = 'produits'
        verbose_name = _('Produit')
        verbose_name_plural = _('Produits')
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        """Définir la date d'expiration à 30 jours lors de la création"""
        if not self.pk and not self.expires_at:
            from datetime import timedelta
            from django.utils import timezone
            self.expires_at = timezone.now() + timedelta(days=30)
        super().save(*args, **kwargs)

    def is_expired(self):
        """Vérifier si le produit a expiré"""
        if self.expires_at:
            from django.utils import timezone
            return timezone.now() > self.expires_at
        return False

    def __str__(self):
        return f"{self.nom} - {self.user.username}"


class Booking(models.Model):
    """Modèle pour les réservations de services"""
    
    STATUS_CHOICES = [
        ('pending', _('En attente')),
        ('confirmed', _('Confirmée')),
        ('in_progress', _('En cours')),
        ('completed', _('Terminée')),
        ('cancelled', _('Annulée')),
    ]
    
    client = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='client_bookings',
        verbose_name=_('Client')
    )
    provider = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='provider_bookings',
        verbose_name=_('Prestataire')
    )
    service_name = models.CharField(
        max_length=200,
        verbose_name=_('Nom du service')
    )
    service_category = models.CharField(
        max_length=100,
        verbose_name=_('Catégorie de service')
    )
    booking_date = models.DateField(
        verbose_name=_('Date de la réservation')
    )
    booking_time = models.TimeField(
        verbose_name=_('Heure de la réservation')
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_('Prix')
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name=_('Statut')
    )
    notes = models.TextField(
        blank=True,
        null=True,
        verbose_name=_('Notes')
    )
    address = models.CharField(
        max_length=500,
        blank=True,
        null=True,
        verbose_name=_('Adresse d\'intervention')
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
        db_table = 'bookings'
        verbose_name = _('Réservation')
        verbose_name_plural = _('Réservations')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.service_name} - {self.client.username} → {self.provider.username}"
