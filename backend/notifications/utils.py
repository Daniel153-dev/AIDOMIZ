"""
Utilitaires pour l'envoi de notifications
"""
from django.utils import timezone
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from .models import Notification, DeviceToken, NotificationLog


def get_requests_session():
    """
    Créer une session requests avec retries et meilleure gestion SSL
    """
    session = requests.Session()
    
    # Configuration des retries
    retry_strategy = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["POST"]
    )
    
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    
    return session


def send_welcome_notification(user):
    """
    Envoie une notification de bienvenue à un utilisateur après connexion
    """
    try:
        # Récupérer les tokens actifs de l'utilisateur
        device_tokens = DeviceToken.objects.filter(
            user=user,
            is_active=True
        )

        if not device_tokens.exists():
            print(f"Aucun token actif pour l'utilisateur {user.username}")
            return False

        # Préparer le message de bienvenue
        title = f"Bienvenue {user.first_name or user.username} !"
        body = "Nous sommes ravis de vous revoir. Découvrez les nouveaux services disponibles."

        # Créer les messages pour Expo
        expo_messages = []
        notification_ids = []

        for device_token in device_tokens:
            # Créer la notification en base de données
            notification = Notification.objects.create(
                user=user,
                notification_type='promotional',
                title=title,
                message=body,
                priority='normal',
                metadata={'type': 'welcome', 'login': True},
                is_sent_push=False
            )
            notification_ids.append(notification.id)

            # Préparer le message Expo
            expo_messages.append({
                'to': device_token.token,
                'sound': 'default',
                'title': title,
                'body': body,
                'data': {
                    'notification_id': notification.id,
                    'type': 'welcome',
                    'screen': 'Home'
                },
                'priority': 'normal',
                'channelId': 'default'
            })

        if not expo_messages:
            return False

        # Envoyer via l'API Expo avec session et retries
        session = get_requests_session()
        response = session.post(
            'https://exp.host/--/api/v2/push/send',
            headers={
                'Accept': 'application/json',
                'Accept-Encoding': 'gzip, deflate',
                'Content-Type': 'application/json',
            },
            json=expo_messages,
            timeout=30,
            verify=True
        )

        if response.status_code == 200:
            # Marquer les notifications comme envoyées
            Notification.objects.filter(
                id__in=notification_ids
            ).update(
                is_sent_push=True,
                sent_at=timezone.now()
            )

            # Logger les envois
            result = response.json()
            for i, ticket in enumerate(result.get('data', [])):
                if 'id' in ticket:
                    NotificationLog.objects.create(
                        notification_id=notification_ids[i],
                        channel='push',
                        status='sent',
                        external_id=ticket['id']
                    )

            print(f"✅ Notification de bienvenue envoyée à {user.username}")
            return True
        else:
            print(f"❌ Erreur Expo: {response.status_code} - {response.text}")
            return False

    except Exception as e:
        print(f"❌ Erreur lors de l'envoi de la notification de bienvenue: {e}")
        return False


def send_notification_to_user(user, title, body, notification_type='promotional', priority='normal', metadata=None, action_url=''):
    """
    Envoie une notification push générique à un utilisateur

    Args:
        user: L'utilisateur destinataire
        title: Titre de la notification
        body: Corps du message
        notification_type: Type de notification (booking_created, message_received, etc.)
        priority: Priorité (low, normal, high, urgent)
        metadata: Dictionnaire de métadonnées additionnelles
        action_url: URL d'action

    Returns:
        bool: True si envoyé avec succès, False sinon
    """
    try:
        # Récupérer les tokens actifs de l'utilisateur
        device_tokens = DeviceToken.objects.filter(
            user=user,
            is_active=True
        )

        if not device_tokens.exists():
            print(f"Aucun token actif pour l'utilisateur {user.username}")
            return False

        # Vérifier les préférences
        try:
            prefs = user.notification_preferences
            if not prefs.enable_push_notifications:
                print(f"Notifications push désactivées pour {user.username}")
                return False
        except Exception:
            pass  # Pas de préférences = OK

        metadata = metadata or {}
        expo_messages = []
        notification_ids = []

        for device_token in device_tokens:
            # Créer la notification en base de données
            notification = Notification.objects.create(
                user=user,
                notification_type=notification_type,
                title=title,
                message=body,
                priority=priority,
                action_url=action_url,
                metadata=metadata,
                is_sent_push=False
            )
            notification_ids.append(notification.id)

            # Préparer le message Expo
            expo_messages.append({
                'to': device_token.token,
                'sound': 'default',
                'title': title,
                'body': body,
                'data': {
                    'notification_id': notification.id,
                    'type': notification_type,
                    'action_url': action_url,
                    **metadata
                },
                'priority': 'high' if priority in ['high', 'urgent'] else 'normal',
                'channelId': _get_channel_for_type(notification_type)
            })

        if not expo_messages:
            return False

        # Envoyer via l'API Expo avec session et retries
        session = get_requests_session()
        response = session.post(
            'https://exp.host/--/api/v2/push/send',
            headers={
                'Accept': 'application/json',
                'Accept-Encoding': 'gzip, deflate',
                'Content-Type': 'application/json',
            },
            json=expo_messages,
            timeout=30,
            verify=True
        )

        if response.status_code == 200:
            # Marquer les notifications comme envoyées
            Notification.objects.filter(
                id__in=notification_ids
            ).update(
                is_sent_push=True,
                sent_at=timezone.now()
            )

            # Logger les envois
            result = response.json()
            for i, ticket in enumerate(result.get('data', [])):
                if 'id' in ticket:
                    NotificationLog.objects.create(
                        notification_id=notification_ids[i],
                        channel='push',
                        status='sent',
                        external_id=ticket['id']
                    )

            print(f"✅ Notification envoyée à {user.username}: {title}")
            return True
        else:
            print(f"❌ Erreur Expo: {response.status_code} - {response.text}")
            return False

    except Exception as e:
        print(f"❌ Erreur lors de l'envoi de la notification: {e}")
        return False


def _get_channel_for_type(notification_type):
    """
    Retourne le canal Android approprié selon le type de notification
    """
    if 'message' in notification_type.lower():
        return 'messages'
    elif 'booking' in notification_type.lower():
        return 'bookings'
    else:
        return 'default'


def send_booking_notification(booking, notification_type):
    """
    Envoie une notification pour une réservation

    Args:
        booking: L'objet Booking
        notification_type: Type (booking_created, booking_accepted, etc.)
    """
    messages = {
        'booking_created': {
            'client_title': 'Demande envoyée',
            'client_body': f'Votre demande pour {booking.service.name} a été envoyée au prestataire.',
            'prestataire_title': 'Nouvelle demande',
            'prestataire_body': f'Nouvelle demande de {booking.client.first_name or booking.client.username} pour {booking.service.name}.'
        },
        'booking_accepted': {
            'title': 'Réservation acceptée',
            'body': f'Votre réservation pour {booking.service.name} a été acceptée !'
        },
        'booking_rejected': {
            'title': 'Réservation refusée',
            'body': f'Votre réservation pour {booking.service.name} a été refusée.'
        },
        'booking_completed': {
            'title': 'Service terminé',
            'body': f'Le service {booking.service.name} est terminé. Laissez un avis !'
        }
    }

    msg = messages.get(notification_type, {})

    if notification_type == 'booking_created':
        # Notifier le client
        send_notification_to_user(
            booking.client,
            msg['client_title'],
            msg['client_body'],
            notification_type,
            'normal',
            {'booking_id': booking.id, 'screen': 'BookingDetail'},
            f'/bookings/{booking.id}'
        )
        # Notifier le prestataire
        send_notification_to_user(
            booking.prestataire,
            msg['prestataire_title'],
            msg['prestataire_body'],
            notification_type,
            'high',
            {'booking_id': booking.id, 'screen': 'BookingDetail'},
            f'/bookings/{booking.id}'
        )
    else:
        # Notifier le client uniquement
        send_notification_to_user(
            booking.client,
            msg.get('title', 'Mise à jour'),
            msg.get('body', 'Votre réservation a été mise à jour.'),
            notification_type,
            'normal',
            {'booking_id': booking.id, 'screen': 'BookingDetail'},
            f'/bookings/{booking.id}'
        )


def send_message_notification(message):
    """
    Envoie une notification pour un nouveau message

    Args:
        message: L'objet Message
    """
    # Déterminer le destinataire (l'autre personne dans la conversation)
    conversation = message.conversation
    recipient = conversation.participant2 if message.sender == conversation.participant1 else conversation.participant1

    send_notification_to_user(
        recipient,
        f'Message de {message.sender.first_name or message.sender.username}',
        message.content[:100],  # Limiter à 100 caractères
        'message_received',
        'high',
        {
            'conversation_id': conversation.id,
            'message_id': message.id,
            'screen': 'Conversation'
        },
        f'/conversations/{conversation.id}'
    )
