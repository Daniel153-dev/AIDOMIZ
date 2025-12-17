from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
import os


def gallery_image_path(instance, filename):
    """
    Génère le chemin de stockage pour les images de galerie
    Format: gallery/user_{user_id}/{filename}
    """
    import uuid
    ext = filename.split('.')[-1]
    # Utiliser un UUID au lieu de l'ID qui n'existe pas encore
    unique_filename = f'{instance.order}_{uuid.uuid4().hex[:8]}.{ext}'
    return os.path.join('gallery', f'user_{instance.provider.id}', unique_filename)


class ProviderGallery(models.Model):
    """
    Modèle pour stocker les photos de galerie des prestataires.
    Chaque prestataire peut avoir jusqu'à 9 photos.
    """
    provider = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='gallery_photos',
        verbose_name="Prestataire"
    )
    
    image = models.ImageField(
        upload_to=gallery_image_path,
        verbose_name="Image",
        help_text="Image de la galerie du prestataire"
    )
    
    order = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(8)],
        verbose_name="Ordre d'affichage",
        help_text="Position de la photo dans la galerie (0-8)"
    )
    
    STATUS_CHOICES = [
        ('en_attente', 'En attente de validation'),
        ('validee', 'Validée'),
        ('refusee', 'Refusée'),
    ]
    
    statut = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='en_attente',
        verbose_name="Statut",
        help_text="Statut de validation de la photo"
    )
    
    motif_refus = models.TextField(
        blank=True,
        null=True,
        verbose_name="Motif du refus",
        help_text="Raison pour laquelle la photo a été refusée"
    )
    
    validee_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='photos_validees',
        verbose_name="Validée par",
        help_text="Admin qui a validé/refusé la photo"
    )
    
    date_validation = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Date de validation"
    )
    
    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date d'upload"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Date de modification"
    )

    class Meta:
        db_table = 'provider_gallery'
        verbose_name = "Photo de galerie"
        verbose_name_plural = "Photos de galerie"
        ordering = ['provider', 'order', 'uploaded_at']
        indexes = [
            models.Index(fields=['provider', 'order']),
            models.Index(fields=['uploaded_at']),
        ]

    def __str__(self):
        return f"Photo {self.order + 1} de {self.provider.get_full_name() or self.provider.email}"

    def delete(self, *args, **kwargs):
        """
        Supprime le fichier image lors de la suppression de l'objet
        """
        if self.image:
            if os.path.isfile(self.image.path):
                os.remove(self.image.path)
        super().delete(*args, **kwargs)

    @classmethod
    def get_provider_photo_count(cls, provider_id):
        """
        Retourne le nombre de photos d'un prestataire
        """
        return cls.objects.filter(provider_id=provider_id).count()

    @classmethod
    def can_add_photo(cls, provider_id):
        """
        Vérifie si un prestataire peut ajouter une photo (max 9)
        """
        return cls.get_provider_photo_count(provider_id) < 9
