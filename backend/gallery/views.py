from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model

from .models import ProviderGallery
from .serializers import ProviderGallerySerializer, ProviderGalleryUploadSerializer

User = get_user_model()


class ProviderGalleryViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour gérer les photos de galerie des prestataires
    """
    serializer_class = ProviderGallerySerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    
    def get_queryset(self):
        """
        Retourne les photos de galerie
        """
        return ProviderGallery.objects.select_related('provider').all()

    @action(detail=False, methods=['post'], url_path='upload')
    def upload_photo(self, request):
        """
        Upload une photo pour le prestataire connecté
        POST /api/v1/gallery/upload/
        
        Body (multipart/form-data):
        - image: fichier image (required)
        - order: position dans la galerie 0-8 (optional, default=0)
        """
        serializer = ProviderGalleryUploadSerializer(
            data=request.data,
            context={'request': request}
        )
        
        if serializer.is_valid():
            photo = serializer.save()
            
            # Retourner les données de la photo créée
            response_serializer = ProviderGallerySerializer(
                photo,
                context={'request': request}
            )
            
            return Response(
                {
                    'success': True,
                    'message': 'Photo uploadée avec succès',
                    'photo': response_serializer.data
                },
                status=status.HTTP_201_CREATED
            )
        
        return Response(
            {
                'success': False,
                'errors': serializer.errors
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    @action(detail=False, methods=['get'], url_path='list/(?P<user_id>[0-9]+)')
    def list_user_photos(self, request, user_id=None):
        """
        Liste toutes les photos d'un prestataire
        GET /api/v1/gallery/list/<user_id>/
        
        Accessible par tous les utilisateurs authentifiés
        """
        try:
            user = get_object_or_404(User, id=user_id)
            
            # Vérifier que c'est un prestataire
            if user.user_type != 'provider':
                return Response(
                    {
                        'success': False,
                        'message': 'Cet utilisateur n\'est pas un prestataire'
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Ne retourner que les photos validées (sauf si c'est le prestataire lui-même ou un admin)
            if request.user.id == user_id or request.user.is_staff:
                photos = ProviderGallery.objects.filter(
                    provider_id=user_id
                ).order_by('order')
            else:
                photos = ProviderGallery.objects.filter(
                    provider_id=user_id,
                    statut='validee'
                ).order_by('order')
            
            serializer = ProviderGallerySerializer(
                photos,
                many=True,
                context={'request': request}
            )
            
            return Response(
                {
                    'success': True,
                    'count': photos.count(),
                    'photos': serializer.data
                },
                status=status.HTTP_200_OK
            )
            
        except User.DoesNotExist:
            return Response(
                {
                    'success': False,
                    'message': 'Utilisateur non trouvé'
                },
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=False, methods=['delete'], url_path='delete/(?P<photo_id>[0-9]+)')
    def delete_photo(self, request, photo_id=None):
        """
        Supprime une photo de galerie
        DELETE /api/v1/gallery/delete/<photo_id>/
        
        Seul le propriétaire peut supprimer ses photos
        """
        import os
        print(f'🗑️ DELETE_PHOTO appelée - User: {request.user.id}, Photo ID: {photo_id}')
        
        try:
            photo = ProviderGallery.objects.get(id=photo_id)
            print(f'✅ Photo trouvée - Provider: {photo.provider.id}')
            
            # Vérifier que l'utilisateur est le propriétaire
            if photo.provider.id != request.user.id:
                print(f'❌ Permission refusée - User {request.user.id} != Provider {photo.provider.id}')
                return Response(
                    {
                        'success': False,
                        'message': 'Vous n\'êtes pas autorisé à supprimer cette photo'
                    },
                    status=status.HTTP_403_FORBIDDEN
                )
            
            print(f'✅ Permission OK - Suppression de la photo...')
            
            # Supprimer le fichier physique
            if photo.image and os.path.isfile(photo.image.path):
                os.remove(photo.image.path)
                print(f'✅ Fichier physique supprimé: {photo.image.path}')
            
            # Supprimer l'entrée de la base de données
            photo.delete()
            print(f'✅ Entrée DB supprimée')
            
            return Response(
                {
                    'success': True,
                    'message': 'Photo supprimée avec succès'
                },
                status=status.HTTP_200_OK
            )
            
        except ProviderGallery.DoesNotExist:
            print(f'❌ Photo ID {photo_id} non trouvée dans la DB')
            return Response(
                {
                    'success': False,
                    'message': 'Photo non trouvée'
                },
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            print(f'❌ Erreur inattendue lors de la suppression: {str(e)}')
            return Response(
                {
                    'success': False,
                    'message': f'Erreur lors de la suppression: {str(e)}'
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=False, methods=['get'], url_path='my-photos')
    def my_photos(self, request):
        """
        Liste les photos du prestataire connecté
        GET /api/v1/gallery/my-photos/
        """
        if request.user.user_type != 'provider':
            return Response(
                {
                    'success': False,
                    'message': 'Vous devez être un prestataire pour accéder à cette fonctionnalité'
                },
                status=status.HTTP_403_FORBIDDEN
            )
        
        photos = ProviderGallery.objects.filter(
            provider=request.user
        ).order_by('order')
        
        serializer = ProviderGallerySerializer(
            photos,
            many=True,
            context={'request': request}
        )
        
        return Response(
            {
                'success': True,
                'count': photos.count(),
                'max_photos': 9,
                'can_add_more': photos.count() < 9,
                'photos': serializer.data
            },
            status=status.HTTP_200_OK
        )

    @action(detail=False, methods=['get'], url_path='admin/pending')
    def photos_en_attente(self, request):
        """
        Liste toutes les photos en attente de validation (ADMIN ONLY)
        GET /api/v1/gallery/admin/pending/
        """
        if not request.user.is_staff:
            return Response(
                {
                    'success': False,
                    'message': 'Accès réservé aux administrateurs'
                },
                status=status.HTTP_403_FORBIDDEN
            )
        
        photos = ProviderGallery.objects.filter(
            statut='en_attente'
        ).select_related('provider').order_by('-uploaded_at')
        
        serializer = ProviderGallerySerializer(
            photos,
            many=True,
            context={'request': request}
        )
        
        return Response(
            {
                'success': True,
                'count': photos.count(),
                'photos': serializer.data
            },
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['post'], url_path='admin/valider')
    def valider_photo(self, request, pk=None):
        """
        Valider une photo (ADMIN ONLY)
        POST /api/v1/gallery/<photo_id>/admin/valider/
        """
        if not request.user.is_staff:
            return Response(
                {
                    'success': False,
                    'message': 'Accès réservé aux administrateurs'
                },
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            from django.utils import timezone
            photo = ProviderGallery.objects.get(pk=pk)
            photo.statut = 'validee'
            photo.validee_par = request.user
            photo.date_validation = timezone.now()
            photo.motif_refus = None
            photo.save()
            
            serializer = ProviderGallerySerializer(
                photo,
                context={'request': request}
            )
            
            return Response(
                {
                    'success': True,
                    'message': 'Photo validée avec succès',
                    'photo': serializer.data
                },
                status=status.HTTP_200_OK
            )
        except ProviderGallery.DoesNotExist:
            return Response(
                {
                    'success': False,
                    'message': 'Photo non trouvée'
                },
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=True, methods=['post'], url_path='admin/refuser')
    def refuser_photo(self, request, pk=None):
        """
        Refuser une photo (ADMIN ONLY)
        POST /api/v1/gallery/<photo_id>/admin/refuser/
        Body: { "motif": "raison du refus" }
        
        La photo est automatiquement SUPPRIMÉE de la base de données
        """
        if not request.user.is_staff:
            return Response(
                {
                    'success': False,
                    'message': 'Accès réservé aux administrateurs'
                },
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            import os
            photo = ProviderGallery.objects.get(pk=pk)
            
            # Supprimer le fichier physique
            if photo.image and os.path.isfile(photo.image.path):
                os.remove(photo.image.path)
            
            # Supprimer l'entrée de la base de données
            photo.delete()
            
            return Response(
                {
                    'success': True,
                    'message': 'Photo refusée et supprimée'
                },
                status=status.HTTP_200_OK
            )
        except ProviderGallery.DoesNotExist:
            return Response(
                {
                    'success': False,
                    'message': 'Photo non trouvée'
                },
                status=status.HTTP_404_NOT_FOUND
            )
