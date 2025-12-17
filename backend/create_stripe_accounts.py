#!/usr/bin/env python3
"""
Script pour créer automatiquement des comptes Stripe Connect pour tous les prestataires
"""
import os
import django
import sys

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from comptes.models import User
from payments.models import StripeAccount
import stripe
from django.conf import settings

stripe.api_key = settings.STRIPE_SECRET_KEY

def create_stripe_accounts():
    """Créer des comptes Stripe Connect pour tous les prestataires"""
    
    # Récupérer tous les prestataires
    providers = User.objects.filter(user_type='provider')
    
    print(f"\n📊 {providers.count()} prestataires trouvés\n")
    
    for provider in providers:
        # Vérifier si le prestataire a déjà un compte
        existing = StripeAccount.objects.filter(user=provider).first()
        
        if existing and existing.stripe_account_id:
            print(f"✓ {provider.username} a déjà un compte Stripe: {existing.stripe_account_id}")
            continue
        
        try:
            # Créer un compte Stripe Connect Express
            account = stripe.Account.create(
                type='express',
                country='FR',  # Ou 'CM' pour Cameroun
                email=provider.email,
                capabilities={
                    'card_payments': {'requested': True},
                    'transfers': {'requested': True},
                },
                business_type='individual',
            )
            
            # Créer ou mettre à jour l'enregistrement dans la base
            stripe_account, created = StripeAccount.objects.update_or_create(
                user=provider,
                defaults={
                    'stripe_account_id': account.id,
                    'is_onboarded': False,
                    'charges_enabled': False,
                    'payouts_enabled': False,
                }
            )
            
            print(f"✅ Compte créé pour {provider.username}: {account.id}")
            
            # Pour le développement, activer automatiquement le compte
            # (En production, le prestataire devrait compléter l'onboarding)
            if settings.DEBUG:
                # Mettre à jour le compte pour le rendre actif en mode test
                stripe.Account.modify(
                    account.id,
                    business_profile={
                        'name': f"{provider.first_name} {provider.last_name}",
                        'url': 'https://example.com',
                    },
                    capabilities={
                        'card_payments': {'requested': True},
                        'transfers': {'requested': True},
                    },
                )
                
                # Marquer comme onboardé en base de données
                stripe_account.is_onboarded = True
                stripe_account.charges_enabled = True
                stripe_account.payouts_enabled = True
                stripe_account.save()
                
                print(f"   → Compte activé en mode développement")
            
        except Exception as e:
            print(f"❌ Erreur pour {provider.username}: {e}")
    
    print("\n✅ Traitement terminé!\n")

if __name__ == '__main__':
    create_stripe_accounts()
