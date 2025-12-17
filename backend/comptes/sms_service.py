# SMS Configuration for Backend
# Système simple avec Twilio
from django.conf import settings
from decouple import config

# Twilio Configuration
TWILIO_ACCOUNT_SID = config('TWILIO_ACCOUNT_SID', default='')
TWILIO_AUTH_TOKEN = config('TWILIO_AUTH_TOKEN', default='')
TWILIO_PHONE_NUMBER = config('TWILIO_PHONE_NUMBER', default='')


def send_via_twilio(phone_number, code):
    """Envoie SMS via Twilio."""
    try:
        from twilio.rest import Client

        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        message = client.messages.create(
            body=f"Votre code de vérification Mandjelet: {code}. Valide 10 minutes.",
            from_=TWILIO_PHONE_NUMBER,
            to=phone_number
        )

        print(f"✅ [Twilio] SMS envoyé à {phone_number}: {message.sid}")
        return True

    except Exception as e:
        print(f"❌ [Twilio] Erreur: {e}")
        return False


def send_via_logs(phone_number, code):
    """Mode développement : affiche le code dans les logs."""
    print(f"\n{'='*50}")
    print(f"📱 SMS CODE POUR {phone_number}")
    print(f"🔑 Code: {code}")
    print(f"{'='*50}\n")
    return True


def send_sms_code(phone_number, code):
    """
    Envoie un SMS via Twilio.

    TOUJOURS envoie via Twilio (même en DEBUG)
    Affiche aussi dans les logs pour debug
    """
    print(f"📍 Envoi SMS à {phone_number} via Twilio")

    # Envoyer via Twilio
    success = send_via_twilio(phone_number, code)

    # Afficher aussi dans les logs en mode DEBUG
    if settings.DEBUG:
        send_via_logs(phone_number, code)

    # Fallback si échec
    if not success:
        print(f"⚠️ Échec Twilio: Code uniquement dans les logs")
        return send_via_logs(phone_number, code)

    return success
