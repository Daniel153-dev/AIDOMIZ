from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import User, PrestataireProfile, DocumentVerification, Conversation, Message, Produit, Booking


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    selected_categories = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        help_text="Liste des IDs de catégories sélectionnées (pour les prestataires)"
    )

    class Meta:
        model = User
        fields = (
            'username', 'email', 'first_name', 'last_name', 'phone_number',
            'user_type', 'password', 'password_confirm', 'preferred_language',
            'country', 'selected_categories'
        )

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Les mots de passe ne correspondent pas.")

        # Valider que les prestataires ont sélectionné au moins une catégorie
        user_type = attrs.get('user_type')
        selected_categories = attrs.get('selected_categories', [])

        if user_type == 'provider' and not selected_categories:
            raise serializers.ValidationError({
                'selected_categories': "Les prestataires doivent sélectionner au moins une catégorie de service."
            })

        return attrs

    def create(self, validated_data):
        from prestations.models import ServiceCategory

        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        selected_categories = validated_data.pop('selected_categories', [])

        # Créer l'utilisateur
        user = User(**validated_data)
        user.set_password(password)
        user.save()

        # Si c'est un prestataire, créer le profil et ajouter les catégories
        if user.user_type == 'provider' and selected_categories:
            # Créer le profil prestataire
            prestataire_profile = PrestataireProfile.objects.create(
                user=user,
                is_available=True
            )

            # Ajouter les catégories de services au profil prestataire
            for category_id in selected_categories:
                try:
                    category = ServiceCategory.objects.get(id=category_id, is_active=True)
                    prestataire_profile.service_categories.add(category)
                except ServiceCategory.DoesNotExist:
                    # Ignorer les catégories invalides
                    continue

        return user


class UserSerializer(serializers.ModelSerializer):
    categories = serializers.SerializerMethodField()
    profile_picture = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'first_name', 'last_name', 'phone_number',
            'user_type', 'profile_picture', 'date_of_birth', 'address_line1',
            'address_line2', 'city', 'postal_code', 'country', 'latitude', 'longitude',
            'preferred_language', 'is_phone_verified', 'is_email_verified', 'created_at',
            'categories', 'is_staff', 'is_online', 'last_seen'
        )
        read_only_fields = ('id', 'is_phone_verified', 'is_email_verified', 'created_at', 'categories', 'profile_picture', 'is_staff', 'is_online', 'last_seen')

    def get_profile_picture(self, obj):
        """Retourne l'URL complète de la photo de profil"""
        if obj.profile_picture:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.profile_picture.url)
            return obj.profile_picture.url
        return None

    def get_categories(self, obj):
        """Retourne la liste des catégories pour les prestataires avec id et nom"""
        if obj.user_type == 'provider':
            try:
                # Récupérer les catégories directement depuis le profil prestataire
                prestataire_profile = obj.prestataire_profile
                categories = prestataire_profile.service_categories.all()

                # Formater pour retourner une liste d'objets {id, nom}
                return [
                    {
                        'id': cat.id,
                        'nom': cat.name
                    }
                    for cat in categories
                ]
            except Exception as e:
                return []
        return []


class PrestataireProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = PrestataireProfile
        fields = '__all__'
        read_only_fields = (
            'rating', 'total_reviews', 'total_bookings', 'acceptance_rate',
            'verification_status', 'created_at', 'updated_at'
        )


class DocumentVerificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentVerification
        fields = '__all__'
        read_only_fields = ('is_verified', 'verification_notes', 'verified_at')


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')

        if username and password:
            # Essayer d'abord avec le username
            user = authenticate(username=username, password=password)

            # Si échec, essayer avec l'email
            if not user:
                try:
                    user_obj = User.objects.get(email=username)
                    user = authenticate(username=user_obj.username, password=password)
                except User.DoesNotExist:
                    pass

            if not user:
                raise serializers.ValidationError('Identifiants invalides.')
            if not user.is_active:
                raise serializers.ValidationError('Compte désactivé.')
            attrs['user'] = user
            return attrs
        else:
            raise serializers.ValidationError('Nom d\'utilisateur et mot de passe requis.')


class MessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.SerializerMethodField()
    product_info = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = ['id', 'conversation', 'sender', 'sender_name', 'content', 'image_url', 'product_info', 'is_read', 'created_at']
        read_only_fields = ['id', 'sender_name', 'product_info', 'created_at']

    def get_sender_name(self, obj):
        return f"{obj.sender.first_name} {obj.sender.last_name}".strip() or obj.sender.username
    
    def get_product_info(self, obj):
        """Retourner les informations du produit si présentes"""
        if obj.product:
            return {
                'id': obj.product.id,
                'nom': obj.product.nom,
                'prix': str(obj.product.prix),
                'pays': obj.product.pays,
                'stock': obj.product.stock,
                'categorie': obj.product.categorie,
                'user_id': obj.product.user_id,
            }
        return None


class ConversationSerializer(serializers.ModelSerializer):
    other_user = serializers.SerializerMethodField()
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = ['id', 'participant1', 'participant2', 'other_user', 'last_message', 'unread_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'other_user', 'last_message', 'unread_count', 'created_at', 'updated_at']

    def get_other_user(self, obj):
        request_user = self.context.get('request').user
        other = obj.participant2 if obj.participant1 == request_user else obj.participant1

        # Construire l'URL complète de la photo de profil
        profile_picture_url = None
        if other.profile_picture:
            request = self.context.get('request')
            if request:
                profile_picture_url = request.build_absolute_uri(other.profile_picture.url)
            else:
                profile_picture_url = other.profile_picture.url

        return {
            'id': other.id,
            'username': other.username,
            'first_name': other.first_name,
            'last_name': other.last_name,
            'profile_picture': profile_picture_url,
        }

    def get_last_message(self, obj):
        last_msg = obj.messages.last()
        if last_msg:
            return {
                'content': last_msg.content,
                'created_at': last_msg.created_at,
                'sender_id': last_msg.sender.id,
            }
        return None

    def get_unread_count(self, obj):
        request_user = self.context.get('request').user
        return obj.messages.filter(is_read=False).exclude(sender=request_user).count()


class ProduitSerializer(serializers.ModelSerializer):
    photo = serializers.SerializerMethodField()
    user_info = serializers.SerializerMethodField()

    class Meta:
        model = Produit
        fields = ['id', 'user', 'user_info', 'nom', 'prix', 'pays', 'photo', 'stock', 'categorie', 'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'user_info', 'created_at', 'updated_at']

    def get_photo(self, obj):
        """Retourne l'URL complète de la photo du produit"""
        if obj.photo:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.photo.url)
            return obj.photo.url
        return None

    def get_user_info(self, obj):
        """Retourne les informations du vendeur"""
        user = obj.user
        profile_picture_url = None
        if user.profile_picture:
            request = self.context.get('request')
            if request:
                profile_picture_url = request.build_absolute_uri(user.profile_picture.url)
            else:
                profile_picture_url = user.profile_picture.url

        return {
            'id': user.id,
            'username': user.username,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'profile_picture': profile_picture_url,
        }


class BookingSerializer(serializers.ModelSerializer):
    """Serializer pour les réservations"""
    client_name = serializers.SerializerMethodField()
    provider_name = serializers.SerializerMethodField()
    provider_photo = serializers.SerializerMethodField()
    client_photo = serializers.SerializerMethodField()
    
    class Meta:
        model = Booking
        fields = (
            "id", "client", "provider", "client_name", "provider_name",
            "provider_photo", "client_photo", "service_name", "service_category",
            "booking_date", "booking_time", "price", "status", "notes",
            "address", "created_at", "updated_at"
        )
        read_only_fields = ("id", "created_at", "updated_at", "client_name", "provider_name", "provider_photo", "client_photo")
    
    def get_client_name(self, obj):
        return f"{obj.client.first_name} {obj.client.last_name}".strip() or obj.client.username
    
    def get_provider_name(self, obj):
        return f"{obj.provider.first_name} {obj.provider.last_name}".strip() or obj.provider.username
    
    def get_provider_photo(self, obj):
        if obj.provider.profile_picture:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.provider.profile_picture.url)
            return obj.provider.profile_picture.url
        return None
    
    def get_client_photo(self, obj):
        if obj.client.profile_picture:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.client.profile_picture.url)
            return obj.client.profile_picture.url
        return None

