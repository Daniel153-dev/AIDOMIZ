from rest_framework import serializers
from .models import ProviderGallery
from django.conf import settings


class ProviderGallerySerializer(serializers.ModelSerializer):
    """
    Serializer pour les photos de galerie des prestataires
    """
    image_url = serializers.SerializerMethodField()
    provider_id = serializers.IntegerField(source='provider.id', read_only=True)
    provider_name = serializers.CharField(source='provider.get_full_name', read_only=True)
    provider_email = serializers.EmailField(source='provider.email', read_only=True)
    validee_par_nom = serializers.CharField(source='validee_par.get_full_name', read_only=True, allow_null=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    
    class Meta:
        model = ProviderGallery
        fields = [
            'id',
            'provider_id',
            'provider_name',
            'provider_email',
            'image',
            'image_url',
            'order',
            'statut',
            'statut_display',
            'motif_refus',
            'validee_par',
            'validee_par_nom',
            'date_validation',
            'uploaded_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'uploaded_at', 'updated_at', 'validee_par', 'date_validation']

    def get_image_url(self, obj):
        """
        Retourne l'URL complète de l'image
        """
        if obj.image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None

    def validate(self, attrs):
        """
        Validation personnalisée
        """
        # Vérifier que le provider peut ajouter une photo (max 9)
        provider = attrs.get('provider') or self.instance.provider if self.instance else None
        
        if provider and not self.instance:  # Nouvelle photo
            if not ProviderGallery.can_add_photo(provider.id):
                raise serializers.ValidationError(
                    "Vous avez atteint la limite de 9 photos maximum."
                )
        
        # Vérifier que l'ordre est valide (0-8)
        order = attrs.get('order', 0)
        if order < 0 or order > 8:
            raise serializers.ValidationError(
                "L'ordre doit être entre 0 et 8."
            )
        
        return attrs


class ProviderGalleryUploadSerializer(serializers.Serializer):
    """
    Serializer spécifique pour l'upload de photos
    """
    image = serializers.ImageField(required=True)
    order = serializers.IntegerField(required=False, default=0, min_value=0, max_value=8)
    
    def validate_image(self, value):
        """
        Valide la taille et le format de l'image
        """
        # Limiter la taille à 10MB
        max_size = 10 * 1024 * 1024  # 10MB
        if value.size > max_size:
            raise serializers.ValidationError(
                f"L'image ne doit pas dépasser {max_size // (1024 * 1024)}MB."
            )
        
        # Vérifier le format
        allowed_formats = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp']
        if value.content_type not in allowed_formats:
            raise serializers.ValidationError(
                "Format d'image non supporté. Utilisez JPEG, PNG ou WebP."
            )
        
        return value

    def create(self, validated_data):
        """
        Crée une nouvelle photo de galerie
        """
        provider = self.context['request'].user

        # Vérifier la limite
        if not ProviderGallery.can_add_photo(provider.id):
            raise serializers.ValidationError(
                "Vous avez atteint la limite de 9 photos maximum."
            )

        # Calculer automatiquement l'ordre en fonction du nombre de photos existantes
        # pour éviter les doublons d'ordre
        order = validated_data.get('order')
        if order is None:
            # Si aucun ordre n'est fourni, utiliser le nombre de photos existantes
            order = ProviderGallery.objects.filter(provider=provider).count()
        else:
            # Si l'ordre fourni existe déjà, utiliser le nombre de photos existantes
            if ProviderGallery.objects.filter(provider=provider, order=order).exists():
                order = ProviderGallery.objects.filter(provider=provider).count()

        # Créer la photo
        photo = ProviderGallery.objects.create(
            provider=provider,
            image=validated_data['image'],
            order=order
        )

        return photo
