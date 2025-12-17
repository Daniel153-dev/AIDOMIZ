from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.db import models as django_models
from django.core.cache import cache
from django.conf import settings
import uuid
import time
import random
from .models import User, PrestataireProfile, Produit, Conversation, Message, Booking
from .serializers import (
    UserRegistrationSerializer, UserSerializer, PrestataireProfileSerializer,
    LoginSerializer, DocumentVerificationSerializer, ProduitSerializer, BookingSerializer
)
from .sms_service import send_sms_code as send_sms_via_service


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        # Accepter phone_verified depuis le frontend (true/false string ou boolean)
        phone_verified_value = request.data.get('phone_verified', 'false')

        # Convertir en boolean si c'est une string
        if isinstance(phone_verified_value, str):
            phone_verified = phone_verified_value.lower() == 'true'
        else:
            phone_verified = bool(phone_verified_value)

        # Support de l'ancien système avec verification_token (optionnel)
        verification_token = request.data.get('verification_token')
        if verification_token:
            token_cache_key = f'phone_verified_{verification_token}'
            cached_data = cache.get(token_cache_key)

            if cached_data and cached_data.get('verified'):
                phone_verified = True
                # Nettoyer le cache
                cache.delete(token_cache_key)

        # Ajouter phone_verified aux données
        mutable_data = request.data.copy()
        mutable_data['phone_verified'] = phone_verified

        serializer = self.get_serializer(data=mutable_data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Générer les tokens JWT
        refresh = RefreshToken.for_user(user)

        # La notification de bienvenue sera envoyée après l'enregistrement du token
        # (voir notifications/views.py -> register_device_token)

        return Response({
            'user': UserSerializer(user, context={'request': request}).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    user = serializer.validated_data['user']
    refresh = RefreshToken.for_user(user)

    # La notification de bienvenue sera envoyée après l'enregistrement du token
    # (voir notifications/views.py -> register_device_token)

    return Response({
        'user': UserSerializer(user, context={'request': request}).data,
        'tokens': {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
    })


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        
        # Gérer l'upload de la photo de profil
        if 'profile_picture' in request.FILES:
            instance.profile_picture = request.FILES['profile_picture']
            instance.save()
        
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        return Response(serializer.data)


class PrestataireProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = PrestataireProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        profile, created = PrestataireProfile.objects.get_or_create(
            user=self.request.user
        )
        return profile


class PrestataireListView(generics.ListAPIView):
    queryset = PrestataireProfile.objects.filter(
        verification_status='verified',
        is_available=True
    )
    serializer_class = PrestataireProfileSerializer
    permission_classes = [permissions.AllowAny]


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def get_prestataires_by_category(request):
    """Récupérer les prestataires par catégorie avec leur localisation"""
    from prestations.models import ServiceCategory

    category_id = request.query_params.get('category_id')

    if not category_id:
        return Response({
            'error': 'category_id est requis'
        }, status=status.HTTP_400_BAD_REQUEST)

    try:
        category = ServiceCategory.objects.get(id=category_id, is_active=True)
    except ServiceCategory.DoesNotExist:
        return Response({
            'error': 'Catégorie non trouvée'
        }, status=status.HTTP_404_NOT_FOUND)

    # Récupérer tous les prestataires qui ont cette catégorie de service
    prestataires = PrestataireProfile.objects.filter(
        service_categories=category,
        is_available=True
    ).select_related('user')

    # Créer une liste des prestataires avec leurs informations
    prestataires_data = []

    for prestataire in prestataires:
        user = prestataire.user

        # Construire l'URL complète de la photo de profil
        profile_picture_url = None
        if user.profile_picture:
            profile_picture_url = request.build_absolute_uri(user.profile_picture.url)

        # Inclure uniquement les prestataires qui ont une localisation
        if user.latitude and user.longitude:
            prestataires_data.append({
                'id': user.id,
                'prestataire_profile_id': prestataire.id,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'profile_picture': profile_picture_url,
                'latitude': float(user.latitude),
                'longitude': float(user.longitude),
                'rating': float(prestataire.rating) if prestataire.rating else 0.0,
                'total_reviews': prestataire.total_reviews,
                'is_available': prestataire.is_available,
            })

    return Response({
        'category': {
            'id': category.id,
            'name': category.name,
        },
        'prestataires': prestataires_data,
        'count': len(prestataires_data)
    }, status=status.HTTP_200_OK)


@api_view(['PUT'])
@permission_classes([permissions.IsAuthenticated])
def update_location(request):
    """Mettre à jour la localisation de l'utilisateur (adresse + coordonnées GPS)"""
    user = request.user

    address = request.data.get('address')
    latitude = request.data.get('latitude')
    longitude = request.data.get('longitude')

    if address:
        user.address_line1 = address
    if latitude is not None:
        user.latitude = latitude
    if longitude is not None:
        user.longitude = longitude

    user.save()

    return Response({
        'message': 'Localisation mise à jour avec succès',
        'address': user.address_line1,
        'latitude': str(user.latitude) if user.latitude else None,
        'longitude': str(user.longitude) if user.longitude else None,
    }, status=status.HTTP_200_OK)


@api_view(['PUT'])
@permission_classes([permissions.IsAuthenticated])
def update_categories(request):
    """Mettre à jour les catégories d'un prestataire"""
    from prestations.models import ServiceCategory

    user = request.user

    if user.user_type != 'provider':
        return Response({
            'error': 'Seuls les prestataires peuvent mettre à jour leurs catégories'
        }, status=status.HTTP_400_BAD_REQUEST)

    # Récupérer ou créer le profil prestataire
    prestataire_profile, created = PrestataireProfile.objects.get_or_create(user=user)

    categories = request.data.get('categories', [])

    if not categories:
        return Response({
            'error': 'Veuillez sélectionner au moins une catégorie'
        }, status=status.HTTP_400_BAD_REQUEST)

    # Effacer toutes les catégories existantes
    prestataire_profile.service_categories.clear()

    # Ajouter les nouvelles catégories sélectionnées
    for category_id in categories:
        try:
            category = ServiceCategory.objects.get(id=category_id, is_active=True)
            prestataire_profile.service_categories.add(category)
        except ServiceCategory.DoesNotExist:
            continue

    return Response({
        'message': f'{len(categories)} catégorie(s) mise(s) à jour avec succès',
        'categories': categories
    }, status=status.HTTP_200_OK)


@api_view(['PUT'])
@permission_classes([permissions.IsAuthenticated])
def update_photo(request):
    """Mettre à jour la photo de profil"""
    user = request.user

    if 'profile_picture' not in request.FILES:
        return Response({
            'error': 'Aucune image fournie'
        }, status=status.HTTP_400_BAD_REQUEST)

    user.profile_picture = request.FILES['profile_picture']
    user.save()

    # Construire l'URL complète de la photo
    profile_picture_url = None
    if user.profile_picture:
        profile_picture_url = request.build_absolute_uri(user.profile_picture.url)

    return Response({
        'message': 'Photo de profil mise à jour avec succès',
        'profile_picture': profile_picture_url
    }, status=status.HTTP_200_OK)


# ==================== MESSAGING VIEWS ====================

@api_view(['GET', 'POST'])
@permission_classes([permissions.IsAuthenticated])
def conversations_list(request):
    """Liste des conversations de l'utilisateur ou créer une nouvelle conversation"""
    from .models import Conversation
    from .serializers import ConversationSerializer
    from django.db.models import Q

    if request.method == 'GET':
        # Récupérer toutes les conversations de l'utilisateur
        conversations = Conversation.objects.filter(
            Q(participant1=request.user) | Q(participant2=request.user)
        )
        serializer = ConversationSerializer(conversations, many=True, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        # Créer ou récupérer une conversation avec un utilisateur
        other_user_id = request.data.get('other_user_id')

        if not other_user_id:
            return Response({
                'error': 'other_user_id est requis'
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            from .models import User
            other_user = User.objects.get(id=other_user_id)
        except User.DoesNotExist:
            return Response({
                'error': 'Utilisateur non trouvé'
            }, status=status.HTTP_404_NOT_FOUND)

        # Vérifier si une conversation existe déjà
        conversation = Conversation.objects.filter(
            Q(participant1=request.user, participant2=other_user) |
            Q(participant1=other_user, participant2=request.user)
        ).first()

        if not conversation:
            # Créer une nouvelle conversation
            conversation = Conversation.objects.create(
                participant1=request.user,
                participant2=other_user
            )

        serializer = ConversationSerializer(conversation, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET', 'POST'])
@permission_classes([permissions.IsAuthenticated])
def conversation_messages(request, conversation_id):
    """Récupérer les messages d'une conversation ou envoyer un nouveau message"""
    from .models import Conversation, Message
    from .serializers import MessageSerializer
    from django.db.models import Q

    # Vérifier que l'utilisateur est participant de la conversation
    try:
        conversation = Conversation.objects.get(
            id=conversation_id,
            **{f'participant{1 if request.user.id else 2}': request.user}
        )
    except Conversation.DoesNotExist:
        try:
            conversation = Conversation.objects.get(
                Q(id=conversation_id) &
                (Q(participant1=request.user) | Q(participant2=request.user))
            )
        except Conversation.DoesNotExist:
            return Response({
                'error': 'Conversation non trouvée ou accès refusé'
            }, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        # Récupérer tous les messages de la conversation
        messages = conversation.messages.all()
        serializer = MessageSerializer(messages, many=True, context={'request': request})

        # Marquer les messages non lus comme lus
        conversation.messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)

        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        # Envoyer un nouveau message
        content = request.data.get('content')
        image_url = request.data.get('image_url')
        product_id = request.data.get('product_id')

        if not content or not content.strip():
            return Response({
                'error': 'Le contenu du message ne peut pas être vide'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Gérer la relation avec le produit
        product = None
        if product_id:
            try:
                from .models import Produit
                product = Produit.objects.get(id=product_id)
            except Produit.DoesNotExist:
                pass  # Ignore si le produit n'existe pas

        message = Message.objects.create(
            conversation=conversation,
            sender=request.user,
            content=content.strip(),
            image_url=image_url if image_url else None,
            product=product
        )

        serializer = MessageSerializer(message, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def conversation_with_user(request, user_id):
    """Récupérer les messages d'une conversation avec un utilisateur spécifique"""
    from .models import Conversation, Message, User
    from .serializers import MessageSerializer
    from django.db.models import Q

    # Vérifier que l'autre utilisateur existe
    try:
        other_user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({
            'error': 'Utilisateur non trouvé'
        }, status=status.HTTP_404_NOT_FOUND)

    # Trouver la conversation entre les deux utilisateurs
    conversation = Conversation.objects.filter(
        Q(participant1=request.user, participant2=other_user) |
        Q(participant1=other_user, participant2=request.user)
    ).first()

    if not conversation:
        # Pas encore de conversation, retourner une liste vide
        return Response({
            'messages': [],
            'current_user_id': request.user.id,
            'conversation_id': None
        }, status=status.HTTP_200_OK)

    # Récupérer tous les messages de la conversation
    messages = conversation.messages.all().order_by('created_at')
    serializer = MessageSerializer(messages, many=True, context={'request': request})

    # Marquer les messages non lus comme lus
    conversation.messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)

    return Response({
        'messages': serializer.data,
        'current_user_id': request.user.id,
        'conversation_id': conversation.id
    }, status=status.HTTP_200_OK)


# ==================== ADMIN VIEWS ====================

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def admin_users_with_conversations(request):
    """Récupérer la liste des utilisateurs qui ont des conversations (admin seulement)"""
    if not request.user.is_staff:
        return Response({
            'error': 'Accès refusé - Administrateur uniquement'
        }, status=status.HTTP_403_FORBIDDEN)

    from django.db.models import Count, Q

    # Récupérer les utilisateurs qui ont au moins une conversation
    users = User.objects.filter(
        Q(conversations_as_participant1__isnull=False) |
        Q(conversations_as_participant2__isnull=False)
    ).annotate(
        conversations_count=Count('conversations_as_participant1') + Count('conversations_as_participant2')
    ).distinct()

    users_data = []
    for user in users:
        profile_picture_url = None
        if user.profile_picture:
            profile_picture_url = request.build_absolute_uri(user.profile_picture.url)

        users_data.append({
            'id': user.id,
            'username': user.username,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'email': user.email,
            'user_type': user.user_type,
            'profile_picture': profile_picture_url,
            'conversations_count': user.conversations_count,
        })

    return Response(users_data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def admin_user_conversations(request, user_id):
    """Récupérer les conversations d'un utilisateur spécifique (admin seulement)"""
    if not request.user.is_staff:
        return Response({
            'error': 'Accès refusé - Administrateur uniquement'
        }, status=status.HTTP_403_FORBIDDEN)

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({
            'error': 'Utilisateur non trouvé'
        }, status=status.HTTP_404_NOT_FOUND)

    from django.db.models import Q

    # Récupérer toutes les conversations de cet utilisateur
    conversations = Conversation.objects.filter(
        Q(participant1=user) | Q(participant2=user)
    ).order_by('-updated_at')

    conversations_data = []
    for conv in conversations:
        # Déterminer l'autre participant
        other_user = conv.participant2 if conv.participant1 == user else conv.participant1

        other_profile_picture = None
        if other_user.profile_picture:
            other_profile_picture = request.build_absolute_uri(other_user.profile_picture.url)

        # Dernier message
        last_message = conv.messages.last()
        last_message_data = None
        if last_message:
            last_message_data = {
                'content': last_message.content,
                'created_at': last_message.created_at,
                'sender_id': last_message.sender.id,
            }

        # Messages non lus
        unread_count = conv.messages.filter(is_read=False).exclude(sender=user).count()

        conversations_data.append({
            'id': conv.id,
            'other_user': {
                'id': other_user.id,
                'username': other_user.username,
                'first_name': other_user.first_name,
                'last_name': other_user.last_name,
                'profile_picture': other_profile_picture,
            },
            'last_message': last_message_data,
            'unread_count': unread_count,
            'updated_at': conv.updated_at,
        })

    return Response(conversations_data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def admin_conversation_messages(request, conversation_id):
    """Récupérer les messages d'une conversation (admin seulement, lecture seule)"""
    if not request.user.is_staff:
        return Response({
            'error': 'Accès refusé - Administrateur uniquement'
        }, status=status.HTTP_403_FORBIDDEN)

    try:
        conversation = Conversation.objects.get(id=conversation_id)
    except Conversation.DoesNotExist:
        return Response({
            'error': 'Conversation non trouvée'
        }, status=status.HTTP_404_NOT_FOUND)

    # Récupérer tous les messages
    messages = conversation.messages.all()
    serializer = MessageSerializer(messages, many=True)

    # Informations sur les participants
    participant1_picture = None
    if conversation.participant1.profile_picture:
        participant1_picture = request.build_absolute_uri(conversation.participant1.profile_picture.url)

    participant2_picture = None
    if conversation.participant2.profile_picture:
        participant2_picture = request.build_absolute_uri(conversation.participant2.profile_picture.url)

    return Response({
        'messages': serializer.data,
        'participant1': {
            'id': conversation.participant1.id,
            'username': conversation.participant1.username,
            'first_name': conversation.participant1.first_name,
            'last_name': conversation.participant1.last_name,
            'profile_picture': participant1_picture,
        },
        'participant2': {
            'id': conversation.participant2.id,
            'username': conversation.participant2.username,
            'first_name': conversation.participant2.first_name,
            'last_name': conversation.participant2.last_name,
            'profile_picture': participant2_picture,
        },
    }, status=status.HTTP_200_OK)


# ==================== PRODUCT VIEWS ====================

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_product(request):
    """Créer un ou plusieurs produits"""
    # Si c'est une liste de produits
    if isinstance(request.data, list):
        created_products = []
        for product_data in request.data:
            # Créer le produit
            produit = Produit.objects.create(
                user=request.user,
                nom=product_data.get('nom'),
                prix=product_data.get('prix'),
                pays=product_data.get('pays'),
                photo=product_data.get('photo'),
                stock=product_data.get('stock'),
                categorie=product_data.get('categorie')
            )
            created_products.append(produit)

        serializer = ProduitSerializer(created_products, many=True, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    # Si c'est un seul produit
    else:
        if 'photo' not in request.FILES:
            return Response({
                'error': 'Aucune image fournie'
            }, status=status.HTTP_400_BAD_REQUEST)

        produit = Produit.objects.create(
            user=request.user,
            nom=request.data.get('nom'),
            prix=request.data.get('prix'),
            pays=request.data.get('pays'),
            photo=request.FILES['photo'],
            stock=request.data.get('stock'),
            categorie=request.data.get('categorie')
        )

        serializer = ProduitSerializer(produit, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def list_products(request):
    """Lister tous les produits non expirés"""
    from django.utils import timezone
    
    categorie = request.query_params.get('categorie')

    # Exclure les produits expirés
    produits = Produit.objects.filter(
        django_models.Q(expires_at__isnull=True) | django_models.Q(expires_at__gt=timezone.now())
    )

    if categorie:
        produits = produits.filter(categorie=categorie)

    serializer = ProduitSerializer(produits, many=True, context={'request': request})
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def my_products(request):
    """Lister les produits de l'utilisateur connecté"""
    produits = Produit.objects.filter(user=request.user)
    serializer = ProduitSerializer(produits, many=True, context={'request': request})
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def product_detail(request, product_id):
    """Obtenir les détails d'un produit"""
    try:
        produit = Produit.objects.get(id=product_id)
    except Produit.DoesNotExist:
        return Response({
            'error': 'Produit non trouvé'
        }, status=status.HTTP_404_NOT_FOUND)

    serializer = ProduitSerializer(produit, context={'request': request})
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def delete_product(request, product_id):
    """Supprimer un produit"""
    try:
        produit = Produit.objects.get(id=product_id, user=request.user)
    except Produit.DoesNotExist:
        return Response({
            'error': 'Produit non trouvé ou vous n\'êtes pas le propriétaire'
        }, status=status.HTTP_404_NOT_FOUND)

    produit.delete()
    return Response({
        'message': 'Produit supprimé avec succès'
    }, status=status.HTTP_200_OK)


# ================== Booking (Réservations) Views ==================

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_booking(request):
    """Créer une nouvelle réservation"""
    data = request.data.copy()
    data['client'] = request.user.id
    
    serializer = BookingSerializer(data=data, context={'request': request})
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def list_bookings(request):
    """Lister les réservations de l'utilisateur connecté"""
    user = request.user
    
    # Récupérer les réservations où l'utilisateur est client OU prestataire
    from django.db.models import Q
    bookings = Booking.objects.filter(
        Q(client=user) | Q(provider=user)
    ).order_by('-created_at')
    
    serializer = BookingSerializer(bookings, many=True, context={'request': request})
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def booking_detail(request, booking_id):
    """Détails d'une réservation spécifique"""
    try:
        booking = Booking.objects.get(id=booking_id)
        
        # Vérifier que l'utilisateur est soit le client soit le prestataire
        if booking.client != request.user and booking.provider != request.user:
            return Response({
                'error': 'Vous n\'avez pas accès à cette réservation'
            }, status=status.HTTP_403_FORBIDDEN)
        
        serializer = BookingSerializer(booking, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Booking.DoesNotExist:
        return Response({
            'error': 'Réservation non trouvée'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['PATCH'])
@permission_classes([permissions.IsAuthenticated])
def update_booking_status(request, booking_id):
    """Mettre à jour le statut d'une réservation"""
    try:
        booking = Booking.objects.get(id=booking_id)
        
        # Seul le prestataire peut modifier le statut
        if booking.provider != request.user:
            return Response({
                'error': 'Seul le prestataire peut modifier le statut'
            }, status=status.HTTP_403_FORBIDDEN)
        
        new_status = request.data.get('status')
        if new_status not in dict(Booking.STATUS_CHOICES).keys():
            return Response({
                'error': 'Statut invalide'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        booking.status = new_status
        booking.save()
        
        serializer = BookingSerializer(booking, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Booking.DoesNotExist:
        return Response({
            'error': 'Réservation non trouvée'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def cancel_booking(request, booking_id):
    """Annuler une réservation (client uniquement)"""
    try:
        booking = Booking.objects.get(id=booking_id, client=request.user)
        
        # On ne peut annuler que si le statut est pending ou confirmed
        if booking.status not in ['pending', 'confirmed']:
            return Response({
                'error': 'Cette réservation ne peut plus être annulée'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        booking.status = 'cancelled'
        booking.save()
        
        return Response({
            'message': 'Réservation annulée avec succès'
        }, status=status.HTTP_200_OK)
    except Booking.DoesNotExist:
        return Response({
            'error': 'Réservation non trouvée'
        }, status=status.HTTP_404_NOT_FOUND)


# ============================================================================
# PAIEMENT STRIPE - Accès à la publication de produits
# ============================================================================

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_payment_intent(request):
    """
    Créer un PaymentIntent Stripe pour payer l'accès à la publication de produits (1$)
    """
    import stripe
    from .stripe_config import STRIPE_SECRET_KEY, BOUTIQUE_ACCESS_PRICE
    
    stripe.api_key = STRIPE_SECRET_KEY
    
    try:
        # Créer un PaymentIntent pour 1.00 USD
        intent = stripe.PaymentIntent.create(
            amount=BOUTIQUE_ACCESS_PRICE,  # 100 centimes = 1.00 USD
            currency='usd',
            metadata={
                'user_id': request.user.id,
                'user_email': request.user.email,
                'service': 'boutique_access'
            }
        )
        
        return Response({
            'clientSecret': intent.client_secret,
            'publishableKey': 'pk_live_51SKu99RMWi9wvN5dbZAgUY1qtqLjdjUgzrmJBmjJuW6e8Nq6n0UgmkleUB6A1VSuSbnYmmeuxBIbbLa2fnRAoQ70002v1F8vqF'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def check_boutique_access(request):
    """
    Vérifier si l'utilisateur a accès à la boutique
    - Essai gratuit de 3 jours dès la première visite
    - Après paiement : accès de 30 jours
    - Renouvellement obligatoire après expiration
    """
    from django.utils import timezone
    from datetime import timedelta
    
    user = request.user
    now = timezone.now()
    
    # 1. Si l'utilisateur n'a jamais commencé l'essai, le démarrer
    if not user.boutique_trial_start:
        user.boutique_trial_start = now
        user.save()
        trial_end = now + timedelta(days=3)
        
        return Response({
            'has_access': True,
            'access_type': 'trial',
            'trial_end': trial_end,
            'days_remaining': 3,
            'message': 'Essai gratuit de 3 jours activé'
        }, status=status.HTTP_200_OK)
    
    # 2. Vérifier si l'essai gratuit est toujours valide (3 jours)
    trial_end = user.boutique_trial_start + timedelta(days=3)
    if now < trial_end and not user.boutique_paid:
        days_remaining = (trial_end - now).days
        return Response({
            'has_access': True,
            'access_type': 'trial',
            'trial_end': trial_end,
            'days_remaining': days_remaining,
            'message': f'Essai gratuit - {days_remaining} jour(s) restant(s)'
        }, status=status.HTTP_200_OK)
    
    # 3. Vérifier si l'abonnement payé est valide
    if user.boutique_subscription_end and now < user.boutique_subscription_end:
        days_remaining = (user.boutique_subscription_end - now).days
        return Response({
            'has_access': True,
            'access_type': 'subscription',
            'subscription_end': user.boutique_subscription_end,
            'days_remaining': days_remaining,
            'message': f'Abonnement actif - {days_remaining} jour(s) restant(s)'
        }, status=status.HTTP_200_OK)
    
    # 4. Accès expiré - paiement requis
    if user.boutique_paid:
        # Renouvellement requis
        return Response({
            'has_access': False,
            'access_type': 'expired',
            'requires_renewal': True,
            'message': 'Votre abonnement a expiré. Renouvelez pour continuer.'
        }, status=status.HTTP_200_OK)
    else:
        # Essai expiré - premier paiement
        return Response({
            'has_access': False,
            'access_type': 'trial_expired',
            'requires_payment': True,
            'message': 'Essai gratuit terminé. Payez 1$ pour 30 jours d\'accès.'
        }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def verify_payment(request):
    """
    Vérifier qu'un paiement a été effectué avec succès et activer l'abonnement de 30 jours
    """
    import stripe
    from django.utils import timezone
    from datetime import timedelta
    from .stripe_config import STRIPE_SECRET_KEY
    
    stripe.api_key = STRIPE_SECRET_KEY
    
    payment_intent_id = request.data.get('payment_intent_id')
    
    if not payment_intent_id:
        return Response({
            'error': 'payment_intent_id requis'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Récupérer le PaymentIntent depuis Stripe
        intent = stripe.PaymentIntent.retrieve(payment_intent_id)
        
        # Vérifier que le paiement a réussi
        if intent.status == 'succeeded':
            user = request.user
            now = timezone.now()
            
            # Activer l'abonnement de 30 jours
            user.boutique_paid = True
            user.boutique_subscription_end = now + timedelta(days=30)
            user.save()
            
            return Response({
                'success': True,
                'message': 'Paiement vérifié avec succès. Abonnement de 30 jours activé.',
                'subscription_end': user.boutique_subscription_end,
                'amount': intent.amount,
                'currency': intent.currency
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': False,
                'message': f'Paiement en statut: {intent.status}'
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except Exception as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_donation_intent(request):
    """Créer un Payment Intent pour un don"""
    try:
        import stripe
        from .stripe_config import STRIPE_SECRET_KEY
        
        stripe.api_key = STRIPE_SECRET_KEY
        
        amount = float(request.data.get('amount', 0))
        message = request.data.get('message', '')
        
        if amount < 1:
            return Response(
                {'error': 'Le montant minimum est de 1€'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Stripe limite: 999,999.99 € maximum par transaction
        if amount > 999999.99:
            return Response(
                {'error': 'Le montant maximum par transaction est de 999,999.99€. Pour des montants supérieurs, veuillez nous contacter.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Créer le Payment Intent
        intent = stripe.PaymentIntent.create(
            amount=int(amount * 100),  # Convertir en centimes
            currency='eur',
            metadata={
                'user_id': request.user.id,
                'user_email': request.user.email,
                'type': 'donation',
                'message': message[:500],  # Limiter à 500 caractères
            },
            description=f'Don de {amount}€ par {request.user.email}',
        )
        
        return Response({
            'clientSecret': intent.client_secret,
            'paymentIntentId': intent.id,
        })
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def verify_donation(request):
    """Vérifier un paiement de don"""
    try:
        import stripe
        from .stripe_config import STRIPE_SECRET_KEY
        
        stripe.api_key = STRIPE_SECRET_KEY
        
        payment_intent_id = request.data.get('payment_intent_id')
        
        if not payment_intent_id:
            return Response(
                {'error': 'payment_intent_id requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Récupérer le Payment Intent depuis Stripe
        intent = stripe.PaymentIntent.retrieve(payment_intent_id)
        
        if intent.status == 'succeeded':
            # Ici, vous pouvez enregistrer le don dans la base de données si nécessaire
            # Par exemple, créer un modèle Donation
            
            return Response({
                'success': True,
                'message': 'Don reçu avec succès',
                'amount': intent.amount / 100,
            })
        else:
            return Response(
                {'error': 'Le paiement n\'a pas été confirmé'},
                status=status.HTTP_400_BAD_REQUEST
            )
            
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# SMS Authentication Endpoints (simple comme Uber, Airbnb, etc.)

@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def send_sms_code(request):
    """
    Génère un code à 6 chiffres et l'envoie par SMS.
    Système simple comme Uber, Airbnb, etc.
    """
    try:
        phone_number = request.data.get('phone_number')

        if not phone_number:
            return Response(
                {'error': 'Numéro de téléphone requis'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Générer un code à 6 chiffres
        code = str(random.randint(100000, 999999))

        # Générer un ID de vérification unique
        verification_id = str(uuid.uuid4())

        # Stocker le code dans le cache (expire après 10 minutes)
        cache_key = f'sms_verification_{verification_id}'
        cache.set(cache_key, {
            'code': code,
            'phone_number': phone_number,
            'timestamp': time.time(),
            'verified': False
        }, timeout=600)  # 10 minutes

        # Envoyer le SMS via notre service
        send_sms_via_service(phone_number, code)

        return Response({
            'success': True,
            'verificationId': verification_id,
            'message': 'Code de vérification envoyé',
            # En développement uniquement, retourner le code
            'code': code if settings.DEBUG else None
        })

    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def verify_sms_code(request):
    """
    Vérifie le code SMS entré par l'utilisateur.
    """
    try:
        verification_id = request.data.get('verification_id')
        code = request.data.get('code')
        phone_number = request.data.get('phone_number')
        is_login = request.data.get('is_login', False)
        
        if not verification_id or not code or not phone_number:
            return Response(
                {'error': 'verification_id, code et phone_number requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Récupérer les données du cache
        cache_key = f'sms_verification_{verification_id}'
        cached_data = cache.get(cache_key)
        
        if not cached_data:
            return Response(
                {'error': 'Code expiré ou invalide'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Vérifier le code
        if cached_data['code'] != code:
            return Response(
                {'error': 'Code incorrect'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Vérifier le numéro de téléphone
        if cached_data['phone_number'] != phone_number:
            return Response(
                {'error': 'Numéro de téléphone incorrect'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Marquer comme vérifié
        cached_data['verified'] = True
        cache.set(cache_key, cached_data, timeout=600)
        
        # Générer un token de vérification
        verification_token = str(uuid.uuid4())
        token_cache_key = f'phone_verified_{verification_token}'
        cache.set(token_cache_key, {
            'phone_number': phone_number,
            'verified': True
        }, timeout=600)
        
        if is_login:
            # Pour la connexion 2FA
            try:
                user = User.objects.get(phone_number=phone_number)
                refresh = RefreshToken.for_user(user)
                
                return Response({
                    'success': True,
                    'token': str(refresh.access_token),
                    'userId': user.id,
                    'user': UserSerializer(user, context={'request': request}).data,
                    'tokens': {
                        'refresh': str(refresh),
                        'access': str(refresh.access_token),
                    }
                })
            except User.DoesNotExist:
                return Response(
                    {'error': 'Utilisateur non trouvé'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            # Pour l'inscription
            return Response({
                'success': True,
                'token': verification_token,
                'message': 'Numéro vérifié avec succès'
            })

    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# ==================== STATUT EN LIGNE ====================

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def update_online_status(request):
    """Mettre à jour le statut en ligne de l'utilisateur (heartbeat)"""
    from django.utils import timezone

    user = request.user
    user.is_online = True
    user.last_seen = timezone.now()
    user.save(update_fields=['is_online', 'last_seen'])

    return Response({'status': 'online', 'last_seen': user.last_seen})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_user_status(request, user_id):
    """Récupérer le statut en ligne d'un utilisateur"""
    from django.utils import timezone
    from datetime import timedelta

    try:
        user = User.objects.get(id=user_id)

        # Considérer l'utilisateur hors ligne si last_seen > 30 secondes
        is_currently_online = user.is_online
        if user.last_seen:
            time_diff = timezone.now() - user.last_seen
            if time_diff > timedelta(seconds=30):
                is_currently_online = False

        return Response({
            'user_id': user.id,
            'is_online': is_currently_online,
            'last_seen': user.last_seen
        })
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def set_typing_status(request):
    """Mettre à jour le statut 'en train d'écrire' dans le cache Redis"""
    conversation_id = request.data.get('conversation_id')
    is_typing = request.data.get('is_typing', False)

    if not conversation_id:
        return Response({'error': 'conversation_id required'}, status=status.HTTP_400_BAD_REQUEST)

    # Stocker dans Redis avec expiration de 5 secondes
    cache_key = f'typing_{conversation_id}_{request.user.id}'

    if is_typing:
        cache.set(cache_key, True, timeout=5)
    else:
        cache.delete(cache_key)

    return Response({'status': 'ok'})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_typing_status(request, conversation_id):
    """Récupérer le statut 'en train d'écrire' pour une conversation"""
    # Récupérer tous les utilisateurs en train d'écrire dans cette conversation
    # sauf l'utilisateur actuel
    typing_users = []

    # Récupérer la conversation pour identifier l'autre utilisateur
    try:
        conversation = Conversation.objects.get(id=conversation_id)
        other_user = conversation.participant2 if conversation.participant1.id == request.user.id else conversation.participant1

        cache_key = f'typing_{conversation_id}_{other_user.id}'
        is_typing = cache.get(cache_key, False)

        if is_typing:
            typing_users.append({
                'user_id': other_user.id,
                'first_name': other_user.first_name,
                'last_name': other_user.last_name
            })
    except Conversation.DoesNotExist:
        pass

    return Response({'typing_users': typing_users})

