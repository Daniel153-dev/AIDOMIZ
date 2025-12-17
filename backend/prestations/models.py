from django.db import models
from django.utils.translation import gettext_lazy as _
from comptes.models import PrestataireProfile


class ServiceCategory(models.Model):
    name = models.CharField(
        max_length=100,
        verbose_name=_('Nom')
    )
    description = models.TextField(
        blank=True,
        verbose_name=_('Description')
    )
    icon = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_('Icône')
    )
    image = models.ImageField(
        upload_to='category_images/',
        blank=True,
        null=True,
        verbose_name=_('Image')
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('Active')
    )
    order = models.PositiveIntegerField(
        default=0,
        verbose_name=_('Ordre')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Créée le')
    )

    class Meta:
        db_table = 'categories_services'
        verbose_name = _('Catégorie de service')
        verbose_name_plural = _('Catégories de services')
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class Service(models.Model):
    PRICING_TYPE_CHOICES = [
        ('hourly', _('Tarif horaire')),
        ('fixed', _('Prix fixe')),
        ('custom', _('Prix personnalisé')),
    ]
    
    category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.CASCADE,
        related_name='services',
        verbose_name=_('Catégorie')
    )
    name = models.CharField(
        max_length=200,
        verbose_name=_('Nom')
    )
    description = models.TextField(
        verbose_name=_('Description')
    )
    pricing_type = models.CharField(
        max_length=10,
        choices=PRICING_TYPE_CHOICES,
        default='hourly',
        verbose_name=_('Type de tarification')
    )
    base_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name=_('Prix de base')
    )
    min_duration_hours = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=1.0,
        verbose_name=_('Durée minimale (heures)')
    )
    max_duration_hours = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name=_('Durée maximale (heures)')
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('Actif')
    )
    requires_materials = models.BooleanField(
        default=False,
        verbose_name=_('Nécessite du matériel')
    )
    image = models.ImageField(
        upload_to='service_images/',
        blank=True,
        null=True,
        verbose_name=_('Image')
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
        db_table = 'services'
        verbose_name = _('Service')
        verbose_name_plural = _('Services')

    def __str__(self):
        return f"{self.category.name} - {self.name}"


class PrestataireService(models.Model):
    prestataire = models.ForeignKey(
        PrestataireProfile,
        on_delete=models.CASCADE,
        related_name='services',
        verbose_name=_('Prestataire')
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name='prestataires',
        verbose_name=_('Service')
    )
    custom_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name=_('Prix personnalisé')
    )
    custom_description = models.TextField(
        blank=True,
        verbose_name=_('Description personnalisée')
    )
    is_available = models.BooleanField(
        default=True,
        verbose_name=_('Disponible')
    )
    experience_level = models.CharField(
        max_length=20,
        choices=[
            ('beginner', _('Débutant')),
            ('intermediate', _('Intermédiaire')),
            ('expert', _('Expert')),
        ],
        default='intermediate',
        verbose_name=_('Niveau d\'expérience')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Créé le')
    )

    class Meta:
        db_table = 'services_prestataires'
        verbose_name = _('Service de prestataire')
        verbose_name_plural = _('Services de prestataires')
        unique_together = ['prestataire', 'service']

    def __str__(self):
        return f"{self.prestataire} - {self.service.name}"

    @property
    def effective_price(self):
        return self.custom_price or self.service.base_price


class ServiceOption(models.Model):
    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name='options',
        verbose_name=_('Service')
    )
    name = models.CharField(
        max_length=100,
        verbose_name=_('Nom')
    )
    description = models.TextField(
        blank=True,
        verbose_name=_('Description')
    )
    additional_price = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=0.00,
        verbose_name=_('Prix supplémentaire')
    )
    is_required = models.BooleanField(
        default=False,
        verbose_name=_('Obligatoire')
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name=_('Actif')
    )
    order = models.PositiveIntegerField(
        default=0,
        verbose_name=_('Ordre')
    )

    class Meta:
        db_table = 'options_services'
        verbose_name = _('Option de service')
        verbose_name_plural = _('Options de services')
        ordering = ['order', 'name']

    def __str__(self):
        return f"{self.service.name} - {self.name}"