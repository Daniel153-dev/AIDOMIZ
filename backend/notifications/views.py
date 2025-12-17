from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Q
import json
import requests
from .models import (
    Notification,
    DeviceToken,
    NotificationPreference,
    NotificationLog
)
from comptes.models import User


@csrf_exempt
@require_http_methods(["POST"])
def register_device_token(request):
    """
    Enregistre un token de notification push pour un appareil
    Fonctionne avec et sans authentification (pour Expo Go)
    """
    try:
        data = json.loads(request.body)
        token = data.get('token')
        user_id = data.get('userId')
        platform = data.get('platform', 'android').lower()
        device_name = data.get('deviceName', '')
        device_model = data.get('deviceModel', '')

        if not token:
            return JsonResponse({
                'success': False,
                'error': 'Token requis'
            }, status=400)

        # Si on a un userId, on enregistre le token pour cet utilisateur
        if user_id:
            try:
                user = User.objects.get(id=user_id)

                # Vérifier si le token existe déjà
                device_token, created = DeviceToken.objects.update_or_create(
                    token=token,
                    defaults={
                        'user': user,
                        'platform': platform,
                        'device_id': f"{device_name}_{device_model}",
                        'is_active': True,
                    }
                )

                # Créer les préférences si elles n'existent pas
                NotificationPreference.objects.get_or_create(user=user)

                # Envoyer la notification de bienvenue à chaque connexion
                from .utils import send_welcome_notification
                try:
                    send_welcome_notification(user)
                    print(f"✅ Notification de bienvenue envoyée à {user.username}")
                except Exception as e:
                    print(f"⚠️ Erreur notification de bienvenue: {e}")

                return JsonResponse({
                    'success': True,
                    'message': 'Token enregistré avec succès',
                    'created': created
                })

            except User.DoesNotExist:
                return JsonResponse({
                    'success': False,
                    'error': 'Utilisateur non trouvé'
                }, status=404)

        # Si pas de userId (mode Expo Go), on retourne juste success
        return JsonResponse({
            'success': True,
            'message': 'Token reçu (mode développement)',
            'token': token[:20] + '...'  # Pour debug
        })

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'JSON invalide'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@login_required
@require_http_methods(["GET"])
def get_notifications(request):
    """
    Récupère les notifications d'un utilisateur
    """
    try:
        # Paramètres de pagination
        page = int(request.GET.get('page', 1))
        limit = int(request.GET.get('limit', 20))
        unread_only = request.GET.get('unread_only', 'false').lower() == 'true'

        # Construire la requête
        queryset = Notification.objects.filter(user=request.user)

        if unread_only:
            queryset = queryset.filter(is_read=False)

        # Pagination
        start = (page - 1) * limit
        end = start + limit
        notifications = queryset[start:end]
        total = queryset.count()

        # Formater les données
        notifications_data = [{
            'id': notif.id,
            'type': notif.notification_type,
            'title': notif.title,
            'message': notif.message,
            'priority': notif.priority,
            'is_read': notif.is_read,
            'action_url': notif.action_url,
            'metadata': notif.metadata,
            'created_at': notif.created_at.isoformat(),
            'read_at': notif.read_at.isoformat() if notif.read_at else None,
        } for notif in notifications]

        return JsonResponse({
            'success': True,
            'notifications': notifications_data,
            'total': total,
            'page': page,
            'pages': (total + limit - 1) // limit,
            'unread_count': queryset.filter(is_read=False).count()
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@login_required
@require_http_methods(["POST"])
def mark_as_read(request):
    """
    Marque une ou plusieurs notifications comme lues
    """
    try:
        data = json.loads(request.body)
        notification_ids = data.get('notification_ids', [])

        if not notification_ids:
            return JsonResponse({
                'success': False,
                'error': 'IDs de notifications requis'
            }, status=400)

        # Mettre à jour les notifications
        updated = Notification.objects.filter(
            id__in=notification_ids,
            user=request.user
        ).update(
            is_read=True,
            read_at=timezone.now()
        )

        return JsonResponse({
            'success': True,
            'updated': updated
        })

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'JSON invalide'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@login_required
@require_http_methods(["POST"])
def mark_all_as_read(request):
    """
    Marque toutes les notifications d'un utilisateur comme lues
    """
    try:
        updated = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).update(
            is_read=True,
            read_at=timezone.now()
        )

        return JsonResponse({
            'success': True,
            'updated': updated
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def send_push_notification(request):
    """
    Envoie une notification push à un ou plusieurs utilisateurs
    Utilise l'API Expo Push Notifications
    """
    try:
        data = json.loads(request.body)
        user_ids = data.get('user_ids', [])
        title = data.get('title')
        body = data.get('body')
        notification_type = data.get('type', 'promotional')
        priority = data.get('priority', 'normal')
        metadata = data.get('metadata', {})
        action_url = data.get('action_url', '')

        if not user_ids or not title or not body:
            return JsonResponse({
                'success': False,
                'error': 'user_ids, title et body requis'
            }, status=400)

        # Récupérer les tokens des utilisateurs
        device_tokens = DeviceToken.objects.filter(
            user_id__in=user_ids,
            is_active=True
        )

        if not device_tokens.exists():
            return JsonResponse({
                'success': False,
                'error': 'Aucun token actif trouvé pour ces utilisateurs'
            }, status=404)

        # Préparer les messages pour Expo
        expo_messages = []
        for device_token in device_tokens:
            # Vérifier les préférences de l'utilisateur
            try:
                prefs = device_token.user.notification_preferences
                if not prefs.enable_push_notifications:
                    continue
            except NotificationPreference.DoesNotExist:
                pass

            # Créer la notification en base de données
            notification = Notification.objects.create(
                user=device_token.user,
                notification_type=notification_type,
                title=title,
                message=body,
                priority=priority,
                action_url=action_url,
                metadata=metadata,
                is_sent_push=False
            )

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
                'channelId': 'default'
            })

        if not expo_messages:
            return JsonResponse({
                'success': False,
                'error': 'Aucun utilisateur n\'a activé les notifications push'
            }, status=400)

        # Envoyer via l'API Expo
        response = requests.post(
            'https://exp.host/--/api/v2/push/send',
            headers={
                'Accept': 'application/json',
                'Content-Type': 'application/json',
            },
            json=expo_messages
        )

        if response.status_code == 200:
            result = response.json()

            # Marquer les notifications comme envoyées
            Notification.objects.filter(
                id__in=[msg['data']['notification_id'] for msg in expo_messages]
            ).update(
                is_sent_push=True,
                sent_at=timezone.now()
            )

            # Logger les envois
            for i, ticket in enumerate(result.get('data', [])):
                if 'id' in ticket:
                    notification_id = expo_messages[i]['data']['notification_id']
                    NotificationLog.objects.create(
                        notification_id=notification_id,
                        channel='push',
                        status='sent',
                        external_id=ticket['id']
                    )

            return JsonResponse({
                'success': True,
                'sent': len(expo_messages),
                'expo_response': result
            })
        else:
            return JsonResponse({
                'success': False,
                'error': 'Erreur lors de l\'envoi via Expo',
                'details': response.text
            }, status=response.status_code)

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'JSON invalide'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@login_required
@require_http_methods(["GET"])
def get_notification_preferences(request):
    """
    Récupère les préférences de notifications d'un utilisateur
    """
    try:
        prefs, created = NotificationPreference.objects.get_or_create(
            user=request.user
        )

        return JsonResponse({
            'success': True,
            'preferences': {
                'enable_push_notifications': prefs.enable_push_notifications,
                'enable_email_notifications': prefs.enable_email_notifications,
                'enable_sms_notifications': prefs.enable_sms_notifications,
                'booking_notifications': prefs.booking_notifications,
                'payment_notifications': prefs.payment_notifications,
                'review_notifications': prefs.review_notifications,
                'message_notifications': prefs.message_notifications,
                'promotional_notifications': prefs.promotional_notifications,
                'quiet_hours_start': prefs.quiet_hours_start.isoformat() if prefs.quiet_hours_start else None,
                'quiet_hours_end': prefs.quiet_hours_end.isoformat() if prefs.quiet_hours_end else None,
            }
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@login_required
@require_http_methods(["POST"])
def update_notification_preferences(request):
    """
    Met à jour les préférences de notifications d'un utilisateur
    """
    try:
        data = json.loads(request.body)
        prefs, created = NotificationPreference.objects.get_or_create(
            user=request.user
        )

        # Mettre à jour les champs fournis
        for field in [
            'enable_push_notifications',
            'enable_email_notifications',
            'enable_sms_notifications',
            'booking_notifications',
            'payment_notifications',
            'review_notifications',
            'message_notifications',
            'promotional_notifications',
        ]:
            if field in data:
                setattr(prefs, field, data[field])

        if 'quiet_hours_start' in data:
            prefs.quiet_hours_start = data['quiet_hours_start']
        if 'quiet_hours_end' in data:
            prefs.quiet_hours_end = data['quiet_hours_end']

        prefs.save()

        return JsonResponse({
            'success': True,
            'message': 'Préférences mises à jour'
        })

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'JSON invalide'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)
