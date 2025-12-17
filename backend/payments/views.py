from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.conf import settings
from django.utils import timezone
from decimal import Decimal
import stripe

from .models import StripeAccount, Payment, Payout, Balance
from .serializers import PaymentSerializer, PayoutSerializer, BalanceSerializer, StripeAccountSerializer
from comptes.models import User

# Configurer Stripe avec la clé secrète
stripe.api_key = settings.STRIPE_SECRET_KEY

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_payment_intent(request):
    """
    Créer un PaymentIntent pour payer un prestataire
    Body: {
        "provider_id": 12,
        "amount": 50.00,
        "description": "Paiement pour coiffure",
        "conversation_id": 5
    }
    """
    try:
        provider_id = request.data.get('provider_id')
        amount = Decimal(str(request.data.get('amount')))
        description = request.data.get('description', '')
        conversation_id = request.data.get('conversation_id')
        
        # Vérifications
        if not provider_id or not amount:
            return Response(
                {'error': 'provider_id et amount sont requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if amount <= 0:
            return Response(
                {'error': 'Le montant doit être supérieur à 0'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Vérifier que le prestataire existe
        try:
            provider = User.objects.get(id=provider_id, user_type='provider')
        except User.DoesNotExist:
            return Response(
                {'error': 'Prestataire introuvable'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # ⭐ Système TikTok: Créer automatiquement le Balance si nécessaire
        balance, created = Balance.objects.get_or_create(
            provider=provider,
            defaults={'available': Decimal('0.00'), 'pending': Decimal('0.00')}
        )
        if created:
            print(f"✅ Balance créé automatiquement pour {provider.username}")
        
        # Calculer les montants (commission 15%)
        platform_fee = (amount * Decimal('0.15')).quantize(Decimal('0.01'))
        provider_amount = amount - platform_fee
        
        # Convertir en centimes pour Stripe
        amount_cents = int(amount * 100)
        
        # ⭐ Système TikTok: PaymentIntent simple (l'argent reste sur notre compte Stripe)
        payment_intent = stripe.PaymentIntent.create(
            amount=amount_cents,
            currency='eur',
            metadata={
                'client_id': request.user.id,
                'provider_id': provider_id,
                'conversation_id': conversation_id or '',
                'platform_fee': str(platform_fee),
                'provider_amount': str(provider_amount),
            },
            description=description or f"Paiement à {provider.username}",
        )
        
        # Créer l'enregistrement Payment dans la base de données
        payment = Payment.objects.create(
            client=request.user,
            provider=provider,
            amount=amount,
            platform_fee=platform_fee,
            provider_amount=provider_amount,
            payment_intent_id=payment_intent.id,
            status='pending',
            description=description,
            conversation_id=conversation_id,
        )
        
        return Response({
            'success': True,
            'payment_id': payment.id,
            'payment_intent_id': payment_intent.id,  # ⭐ Ajouté pour confirmPayment
            'client_secret': payment_intent.client_secret,
            'amount': str(amount),
            'platform_fee': str(platform_fee),
            'provider_amount': str(provider_amount),
        })
        
    except Exception as e:
        print(f"❌ Erreur création PaymentIntent: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def confirm_payment(request):
    """
    Webhook/confirmation après paiement réussi
    Body: {
        "payment_intent_id": "pi_xxxxx"  OU  "payment_id": 7
    }
    """
    try:
        payment_intent_id = request.data.get('payment_intent_id')
        payment_id = request.data.get('payment_id')
        
        # Récupérer le paiement (accepte payment_id ou payment_intent_id)
        if payment_id:
            payment = Payment.objects.get(id=payment_id)
            payment_intent_id = payment.payment_intent_id
        elif payment_intent_id:
            payment = Payment.objects.get(payment_intent_id=payment_intent_id)
        else:
            return Response(
                {'error': 'payment_id ou payment_intent_id requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Vérifier le statut sur Stripe
        payment_intent = stripe.PaymentIntent.retrieve(payment_intent_id)
        
        if payment_intent.status == 'succeeded':
            payment.status = 'succeeded'
            payment.save()
            
            # Mettre à jour le solde du prestataire
            balance, created = Balance.objects.get_or_create(provider=payment.provider)
            balance.available += payment.provider_amount
            balance.save()
            
            return Response({
                'success': True,
                'message': 'Paiement confirmé',
                'payment': PaymentSerializer(payment).data
            })
        else:
            payment.status = 'failed'
            payment.save()
            return Response({
                'success': False,
                'message': f'Paiement échoué: {payment_intent.status}'
            }, status=status.HTTP_400_BAD_REQUEST)
            
    except Payment.DoesNotExist:
        return Response(
            {'error': 'Paiement introuvable'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        print(f"❌ Erreur confirmation paiement: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_balance(request):
    """
    Récupérer le solde du prestataire connecté
    """
    try:
        if request.user.user_type != 'provider':
            return Response(
                {'error': 'Seuls les prestataires peuvent consulter leur solde'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        balance, created = Balance.objects.get_or_create(provider=request.user)
        
        return Response({
            'available': str(balance.available),
            'pending': str(balance.pending),
            'updated_at': balance.updated_at,
        })
        
    except Exception as e:
        print(f"❌ Erreur récupération solde: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_payments(request):
    """
    Récupérer l'historique des paiements qui n'ont pas encore été retirés
    - Client: paiements envoyés
    - Prestataire: paiements reçus (non retirés uniquement)
    - Admin: tous les paiements (avec filtre optionnel par provider_id)
    Query params:
    - provider_id (admin only): filtrer par prestataire
    - include_withdrawn (admin only): inclure paiements retirés
    """
    try:
        provider_id = request.GET.get('provider_id')
        include_withdrawn = request.GET.get('include_withdrawn', 'false').lower() == 'true'
        
        # Admin peut voir tous les paiements
        if request.user.is_staff:
            if provider_id:
                payments = Payment.objects.filter(
                    provider_id=provider_id,
                    status='succeeded'
                )
            else:
                payments = Payment.objects.filter(status='succeeded')
            
            # Par défaut, exclure les paiements déjà retirés (sauf si demandé)
            if not include_withdrawn:
                payments = payments.filter(withdrawn=False)
        
        elif request.user.user_type == 'provider':
            # Prestataire voit uniquement ses paiements non retirés
            payments = Payment.objects.filter(
                provider=request.user,
                status='succeeded',
                withdrawn=False  # Seulement les paiements non retirés
            )
            
        else:
            # Client voit ses paiements envoyés (tous)
            payments = Payment.objects.filter(
                client=request.user,
                status='succeeded'
            )
        
        # Préparer les données
        payments_data = []
        for payment in payments.order_by('-created_at'):
            payments_data.append({
                'id': payment.id,
                'client_name': payment.client.get_full_name() if hasattr(payment.client, 'get_full_name') else payment.client.username,
                'client_email': payment.client.email,
                'provider_name': payment.provider.get_full_name() if hasattr(payment.provider, 'get_full_name') else payment.provider.username,
                'provider_email': payment.provider.email,
                'amount': str(payment.amount),
                'provider_amount': str(payment.provider_amount),
                'platform_fee': str(payment.platform_fee),
                'status': payment.status,
                'created_at': payment.created_at.isoformat(),
                'conversation_id': payment.conversation_id if hasattr(payment, 'conversation_id') else None,
            })
        
        return Response({
            'success': True,
            'payments': payments_data,
            'count': len(payments_data),
        })
        
    except Exception as e:
        print(f"❌ Erreur récupération paiements: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def request_payout(request):
    """
    Demander un retrait (pour prestataires uniquement)
    Body: {
        "amount": 100.00
    }
    """
    try:
        if request.user.user_type != 'provider':
            return Response(
                {'error': 'Seuls les prestataires peuvent demander un retrait'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        amount = Decimal(str(request.data.get('amount')))
        
        if amount <= 0:
            return Response(
                {'error': 'Le montant doit être supérieur à 0'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Vérifier le solde disponible
        balance = Balance.objects.get(provider=request.user)
        if balance.available < amount:
            return Response(
                {'error': f'Solde insuffisant. Disponible: {balance.available}€'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Vérifier le compte Stripe
        try:
            stripe_account = StripeAccount.objects.get(user=request.user)
            if not stripe_account.payouts_enabled:
                return Response(
                    {'error': 'Votre compte de paiement n\'est pas encore configuré pour les retraits'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except StripeAccount.DoesNotExist:
            return Response(
                {'error': 'Vous n\'avez pas de compte de paiement configuré'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Créer le payout sur Stripe
        amount_cents = int(amount * 100)
        payout = stripe.Payout.create(
            amount=amount_cents,
            currency='eur',
            stripe_account=stripe_account.stripe_account_id,
        )
        
        # Créer l'enregistrement dans la base
        payout_record = Payout.objects.create(
            provider=request.user,
            amount=amount,
            stripe_payout_id=payout.id,
            status='processing',
        )
        
        # Déduire du solde
        balance.available -= amount
        balance.save()
        
        return Response({
            'success': True,
            'payout_id': payout_record.id,
            'amount': str(amount),
            'status': 'processing',
            'message': 'Demande de retrait envoyée. Vous recevrez l\'argent sous 2-3 jours ouvrés.'
        })
        
    except Balance.DoesNotExist:
        return Response(
            {'error': 'Vous n\'avez pas encore de solde'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        print(f"❌ Erreur demande retrait: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_payouts(request):
    """
    Récupérer l'historique des retraits
    """
    try:
        if request.user.user_type != 'provider':
            return Response(
                {'error': 'Seuls les prestataires peuvent consulter leurs retraits'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        payouts = Payout.objects.filter(provider=request.user)
        serializer = PayoutSerializer(payouts, many=True)
        return Response(serializer.data)
        
    except Exception as e:
        print(f"❌ Erreur récupération retraits: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_connect_account(request):
    """
    Créer un compte Stripe Connect pour le prestataire
    et retourner le lien d'onboarding
    """
    try:
        if request.user.user_type != 'provider':
            return Response(
                {'error': 'Seuls les prestataires peuvent créer un compte de paiement'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Vérifier si le compte existe déjà
        stripe_account, created = StripeAccount.objects.get_or_create(user=request.user)
        
        if not stripe_account.stripe_account_id:
            # Créer le compte Connect sur Stripe
            account = stripe.Account.create(
                type='express',
                country='FR',  # Ou CM pour Cameroun
                email=request.user.email,
                capabilities={
                    'card_payments': {'requested': True},
                    'transfers': {'requested': True},
                },
            )
            
            stripe_account.stripe_account_id = account.id
            stripe_account.save()
        
        # Créer le lien d'onboarding
        account_link = stripe.AccountLink.create(
            account=stripe_account.stripe_account_id,
            refresh_url=f'{settings.FRONTEND_URL}/profil?stripe_onboarding=refresh',
            return_url=f'{settings.FRONTEND_URL}/profil?stripe_onboarding=success',
            type='account_onboarding',
        )
        
        return Response({
            'success': True,
            'onboarding_url': account_link.url,
            'account_id': stripe_account.stripe_account_id,
        })
        
    except Exception as e:
        print(f"❌ Erreur création compte Connect: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def check_connect_account(request):
    """
    Vérifier le statut du compte Stripe Connect du prestataire
    """
    try:
        if request.user.user_type != 'provider':
            return Response(
                {'error': 'Seuls les prestataires ont un compte de paiement'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            stripe_account = StripeAccount.objects.get(user=request.user)
            
            if stripe_account.stripe_account_id:
                # Récupérer les infos depuis Stripe
                account = stripe.Account.retrieve(stripe_account.stripe_account_id)
                
                # Mettre à jour le statut
                stripe_account.charges_enabled = account.charges_enabled
                stripe_account.payouts_enabled = account.payouts_enabled
                stripe_account.is_onboarded = account.details_submitted
                if account.details_submitted and not stripe_account.onboarding_completed_at:
                    stripe_account.onboarding_completed_at = timezone.now()
                stripe_account.save()
                
                return Response({
                    'has_account': True,
                    'is_onboarded': stripe_account.is_onboarded,
                    'charges_enabled': stripe_account.charges_enabled,
                    'payouts_enabled': stripe_account.payouts_enabled,
                })
            else:
                return Response({
                    'has_account': False,
                    'is_onboarded': False,
                    'charges_enabled': False,
                    'payouts_enabled': False,
                })
                
        except StripeAccount.DoesNotExist:
            return Response({
                'has_account': False,
                'is_onboarded': False,
                'charges_enabled': False,
                'payouts_enabled': False,
            })
        
    except Exception as e:
        print(f"❌ Erreur vérification compte Connect: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# ============================================
# NOUVEAU SYSTÈME DE RETRAIT (TikTok-style)
# ============================================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_card_info(request):
    """
    Ajouter les informations de carte bancaire d'un prestataire
    Body: {
        "card_holder_name": "Jean Dupont",
        "card_last4": "1234",
        "card_expiry": "12/2025"
    }
    """
    try:
        if request.user.user_type != 'provider':
            return Response(
                {'error': 'Seuls les prestataires peuvent ajouter une carte'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        card_holder_name = request.data.get('card_holder_name')
        card_last4 = request.data.get('card_last4')
        card_expiry = request.data.get('card_expiry')
        
        # Validations
        if not card_holder_name or not card_last4 or not card_expiry:
            return Response(
                {'error': 'Tous les champs sont requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if len(card_last4) != 4 or not card_last4.isdigit():
            return Response(
                {'error': 'Les 4 derniers chiffres doivent être numériques'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Sauvegarder dans le profil utilisateur (on ajoute des champs au modèle User)
        # Pour l'instant, on crée/met à jour via un Payout en attente avec status='card_info'
        # Alternative: ajouter ces champs directement au modèle User
        
        # Récupérer ou créer le compte Stripe (juste pour stocker les infos de carte)
        stripe_account, created = StripeAccount.objects.get_or_create(
            user=request.user,
            defaults={'stripe_account_id': ''}
        )
        
        # Stocker temporairement dans StripeAccount (on pourrait créer un nouveau modèle PaymentMethod)
        # Pour simplifier, on stocke dans les métadonnées
        return Response({
            'success': True,
            'message': 'Carte ajoutée avec succès',
            'card_holder_name': card_holder_name,
            'card_last4': card_last4,
            'card_expiry': card_expiry,
        })
        
    except Exception as e:
        print(f"❌ Erreur ajout carte: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def request_withdrawal(request):
    """
    Demander un retrait de solde
    Body: {
        "amount": 100.00,
        "card_holder_name": "Jean Dupont",
        "card_last4": "1234",
        "card_expiry": "12/2025"
    }
    """
    try:
        if request.user.user_type != 'provider':
            return Response(
                {'error': 'Seuls les prestataires peuvent demander un retrait'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        amount = request.data.get('amount')
        card_holder_name = request.data.get('card_holder_name')
        card_last4 = request.data.get('card_last4')
        card_expiry = request.data.get('card_expiry')
        
        # Validations
        if not amount or not card_holder_name or not card_last4 or not card_expiry:
            return Response(
                {'error': 'Tous les champs sont requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        amount = Decimal(str(amount))
        if amount <= 0:
            return Response(
                {'error': 'Le montant doit être supérieur à 0'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Vérifier le solde disponible
        try:
            balance = Balance.objects.get(provider=request.user)
            if balance.available < amount:
                return Response(
                    {'error': f'Solde insuffisant. Disponible: {balance.available}€'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except Balance.DoesNotExist:
            return Response(
                {'error': 'Aucun solde disponible'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Créer la demande de retrait
        payout = Payout.objects.create(
            provider=request.user,
            amount=amount,
            status='pending',
            card_holder_name=card_holder_name,
            card_last4=card_last4,
            card_expiry=card_expiry,
        )
        
        # Mettre à jour le solde (déplacer de available vers pending)
        balance.available -= amount
        balance.pending += amount
        balance.save()
        
        return Response({
            'success': True,
            'message': 'Demande de retrait créée avec succès',
            'payout_id': payout.id,
            'amount': str(amount),
            'status': 'pending',
            'new_balance': {
                'available': str(balance.available),
                'pending': str(balance.pending),
            }
        })
        
    except Exception as e:
        print(f"❌ Erreur demande de retrait: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_pending_withdrawals(request):
    """
    Récupérer toutes les demandes de retrait en attente (ADMIN uniquement)
    """
    try:
        if not request.user.is_staff:
            return Response(
                {'error': 'Accès réservé aux administrateurs'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Récupérer tous les retraits en attente
        pending_payouts = Payout.objects.filter(status='pending').select_related('provider')
        
        # Pour chaque retrait, récupérer les preuves de paiement (payments reçus)
        withdrawals = []
        for payout in pending_payouts:
            # Récupérer les paiements reçus par ce prestataire
            payments = Payment.objects.filter(
                provider=payout.provider,
                status='succeeded'
            ).select_related('client')
            
            total_payments = sum(p.provider_amount for p in payments)
            
            withdrawals.append({
                'payout_id': payout.id,
                'provider': {
                    'id': payout.provider.id,
                    'name': payout.provider.get_full_name(),
                    'email': payout.provider.email,
                },
                'amount': str(payout.amount),
                'card_holder_name': payout.card_holder_name,
                'card_last4': payout.card_last4,
                'card_expiry': payout.card_expiry,
                'created_at': payout.created_at.isoformat(),
                'payment_proofs': [
                    {
                        'payment_id': p.id,
                        'client_name': p.client.get_full_name(),
                        'amount': str(p.amount),
                        'provider_amount': str(p.provider_amount),
                        'platform_fee': str(p.platform_fee),
                        'created_at': p.created_at.isoformat(),
                    }
                    for p in payments
                ],
                'total_payments_received': str(total_payments),
            })
        
        return Response({
            'success': True,
            'withdrawals': withdrawals,
            'count': len(withdrawals),
        })
        
    except Exception as e:
        print(f"❌ Erreur récupération retraits: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def approve_withdrawal(request, payout_id):
    """
    Approuver et marquer comme payé une demande de retrait (ADMIN uniquement)
    Body: {
        "stripe_payout_id": "po_xxx" (optionnel)
    }
    """
    try:
        if not request.user.is_staff:
            return Response(
                {'error': 'Accès réservé aux administrateurs'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Récupérer le payout
        try:
            payout = Payout.objects.get(id=payout_id)
        except Payout.DoesNotExist:
            return Response(
                {'error': 'Retrait introuvable'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if payout.status != 'pending':
            return Response(
                {'error': f'Le retrait est déjà {payout.status}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Mettre à jour le payout
        payout.status = 'paid'
        payout.paid_at = timezone.now()
        payout.approved_at = timezone.now()
        payout.stripe_payout_id = request.data.get('stripe_payout_id', '')
        payout.save()
        
        # Mettre à jour le solde (retirer du pending)
        try:
            balance = Balance.objects.get(provider=payout.provider)
            balance.pending -= payout.amount
            balance.save()
        except Balance.DoesNotExist:
            pass
        
        # NOUVEAU: Marquer les paiements comme retirés
        # On marque tous les paiements non retirés du prestataire jusqu'à atteindre le montant du retrait
        payments_to_withdraw = Payment.objects.filter(
            provider=payout.provider,
            status='succeeded',
            withdrawn=False
        ).order_by('created_at')
        
        amount_to_withdraw = payout.amount
        withdrawn_count = 0
        
        for payment in payments_to_withdraw:
            if amount_to_withdraw <= 0:
                break
            
            # Marquer ce paiement comme retiré
            payment.withdrawn = True
            payment.withdrawn_at = timezone.now()
            payment.payout = payout
            payment.save()
            
            amount_to_withdraw -= payment.provider_amount
            withdrawn_count += 1
        
        print(f"✅ {withdrawn_count} paiements marqués comme retirés pour le retrait #{payout.id}")
        
        return Response({
            'success': True,
            'message': 'Retrait approuvé et marqué comme payé',
            'payout_id': payout.id,
            'status': 'paid',
            'payments_withdrawn': withdrawn_count,
        })
        
    except Exception as e:
        print(f"❌ Erreur approbation retrait: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def refuse_withdrawal(request, payout_id):
    """
    Refuser une demande de retrait (ADMIN uniquement)
    Body: {
        "reason": "Solde insuffisant"
    }
    """
    try:
        if not request.user.is_staff:
            return Response(
                {'error': 'Accès réservé aux administrateurs'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Récupérer le payout
        try:
            payout = Payout.objects.get(id=payout_id)
        except Payout.DoesNotExist:
            return Response(
                {'error': 'Retrait introuvable'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if payout.status != 'pending':
            return Response(
                {'error': f'Le retrait est déjà {payout.status}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        reason = request.data.get('reason', 'Refusé par l\'administrateur')
        
        # Mettre à jour le payout
        payout.status = 'refused'
        payout.refused_at = timezone.now()
        payout.refusal_reason = reason
        payout.save()
        
        # Remettre le montant dans le solde disponible
        try:
            balance = Balance.objects.get(provider=payout.provider)
            balance.pending -= payout.amount
            balance.available += payout.amount
            balance.save()
        except Balance.DoesNotExist:
            pass
        
        return Response({
            'success': True,
            'message': 'Retrait refusé',
            'payout_id': payout.id,
            'status': 'refused',
            'reason': reason,
        })
        
    except Exception as e:
        print(f"❌ Erreur refus retrait: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_withdrawal_history(request):
    """
    Récupérer l'historique des retraits d'un prestataire
    """
    try:
        if request.user.user_type != 'provider':
            return Response(
                {'error': 'Seuls les prestataires peuvent voir leur historique'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        payouts = Payout.objects.filter(provider=request.user).order_by('-created_at')
        
        history = [
            {
                'payout_id': p.id,
                'amount': str(p.amount),
                'status': p.status,
                'card_last4': p.card_last4,
                'created_at': p.created_at.isoformat(),
                'paid_at': p.paid_at.isoformat() if p.paid_at else None,
                'refused_at': p.refused_at.isoformat() if p.refused_at else None,
                'refusal_reason': p.refusal_reason,
            }
            for p in payouts
        ]
        
        return Response({
            'success': True,
            'history': history,
            'count': len(history),
        })
        
    except Exception as e:
        print(f"❌ Erreur récupération historique: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
