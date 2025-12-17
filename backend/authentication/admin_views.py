from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from django.db.models import Q, Count, Max, Prefetch
from authentication.models import Utilisateur
from messages.models import Conversation, Message
from messages.serializers import MessageSerializer


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
def get_users_with_conversations(request):
    """
    Retourne tous les utilisateurs qui ont au moins une conversation
    Accessible uniquement aux administrateurs (is_staff=True)
    """
    try:
        # Récupérer tous les utilisateurs avec conversations
        users_with_convs = Utilisateur.objects.filter(
            Q(conversations_as_participant1__isnull=False) |
            Q(conversations_as_participant2__isnull=False)
        ).distinct().annotate(
            conversations_count=Count('conversations_as_participant1', distinct=True) +
                              Count('conversations_as_participant2', distinct=True),
            last_activity=Max('conversations_as_participant1__updated_at')
        ).order_by('-last_activity')

        # Sérialiser les données
        users_data = []
        for user in users_with_convs:
            # Calculer le nombre réel de conversations
            convs_count = Conversation.objects.filter(
                Q(participant1=user) | Q(participant2=user)
            ).count()

            # Trouver la dernière activité
            last_conv = Conversation.objects.filter(
                Q(participant1=user) | Q(participant2=user)
            ).order_by('-updated_at').first()

            users_data.append({
                'id': user.id,
                'username': user.username,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'profile_picture': request.build_absolute_uri(user.profile_picture.url) if user.profile_picture else None,
                'user_type': user.user_type,
                'conversations_count': convs_count,
                'last_activity': last_conv.updated_at if last_conv else None,
            })

        return Response(users_data, status=status.HTTP_200_OK)

    except Exception as e:
        return Response(
            {'error': f'Erreur lors de la récupération des utilisateurs: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
def get_user_conversations(request, user_id):
    """
    Retourne toutes les conversations d'un utilisateur spécifique
    Accessible uniquement aux administrateurs
    """
    try:
        # Vérifier que l'utilisateur existe
        try:
            target_user = Utilisateur.objects.get(id=user_id)
        except Utilisateur.DoesNotExist:
            return Response(
                {'error': 'Utilisateur non trouvé'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Récupérer toutes les conversations de cet utilisateur
        conversations = Conversation.objects.filter(
            Q(participant1=target_user) | Q(participant2=target_user)
        ).select_related('participant1', 'participant2').prefetch_related(
            Prefetch(
                'messages',
                queryset=Message.objects.order_by('-created_at')[:1],
                to_attr='last_message_obj'
            )
        ).order_by('-updated_at')

        # Sérialiser les conversations
        conversations_data = []
        for conv in conversations:
            # Déterminer l'autre utilisateur
            other_user = conv.participant2 if conv.participant1 == target_user else conv.participant1

            # Récupérer le dernier message
            last_message = None
            if hasattr(conv, 'last_message_obj') and conv.last_message_obj:
                last_msg = conv.last_message_obj[0]
                last_message = {
                    'content': last_msg.content,
                    'created_at': last_msg.created_at,
                    'sender_id': last_msg.sender_id,
                }

            # Compter les messages
            messages_count = conv.messages.count()

            conversations_data.append({
                'id': conv.id,
                'participant1': conv.participant1_id,
                'participant2': conv.participant2_id,
                'other_user': {
                    'id': other_user.id,
                    'username': other_user.username,
                    'first_name': other_user.first_name,
                    'last_name': other_user.last_name,
                    'profile_picture': request.build_absolute_uri(other_user.profile_picture.url) if other_user.profile_picture else None,
                },
                'last_message': last_message,
                'messages_count': messages_count,
                'created_at': conv.created_at,
                'updated_at': conv.updated_at,
            })

        return Response(conversations_data, status=status.HTTP_200_OK)

    except Exception as e:
        return Response(
            {'error': f'Erreur lors de la récupération des conversations: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
def get_conversation_messages(request, conversation_id):
    """
    Retourne tous les messages d'une conversation spécifique
    Accessible uniquement aux administrateurs
    Mode lecture seule
    """
    try:
        # Vérifier que la conversation existe
        try:
            conversation = Conversation.objects.select_related(
                'participant1', 'participant2'
            ).get(id=conversation_id)
        except Conversation.DoesNotExist:
            return Response(
                {'error': 'Conversation non trouvée'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Récupérer tous les messages
        messages = Message.objects.filter(
            conversation=conversation
        ).select_related('sender').order_by('created_at')

        # Sérialiser les messages
        messages_data = []
        for msg in messages:
            messages_data.append({
                'id': msg.id,
                'content': msg.content,
                'sender_id': msg.sender_id,
                'sender_name': f"{msg.sender.first_name} {msg.sender.last_name}".strip() or msg.sender.username,
                'created_at': msg.created_at,
                'is_read': msg.is_read,
            })

        return Response(messages_data, status=status.HTTP_200_OK)

    except Exception as e:
        return Response(
            {'error': f'Erreur lors de la récupération des messages: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
