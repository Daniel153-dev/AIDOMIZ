#!/usr/bin/env python3
"""
Solution temporaire: Créer des comptes Stripe factices pour le développement
ATTENTION: À utiliser uniquement en développement/test !
"""
import os
import django
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from comptes.models import User
from payments.models import StripeAccount
from django.utils import timezone

def create_fake_stripe_accounts():
    """Créer des comptes Stripe factices pour le développement"""
    
    providers = User.objects.filter(user_type='provider')
    
    print(f"\n📊 {providers.count()} prestataires trouvés\n")
    print("⚠️  MODE DÉVELOPPEMENT: Création de comptes factices\n")
    
    for provider in providers:
        existing = StripeAccount.objects.filter(user=provider).first()
        
        if existing and existing.stripe_account_id:
            print(f"✓ {provider.username} a déjà un compte")
            continue
        
        # Créer un ID factice pour le développement
        fake_account_id = f"acct_fake_{provider.id}_{provider.username[:10]}"
        
        stripe_account, created = StripeAccount.objects.update_or_create(
            user=provider,
            defaults={
                'stripe_account_id': fake_account_id,
                'is_onboarded': True,  # Actif pour dev
                'charges_enabled': True,  # Peut recevoir des paiements
                'payouts_enabled': True,  # Peut faire des retraits
                'onboarding_completed_at': timezone.now(),
            }
        )
        
        if created:
            print(f"✅ Compte créé pour {provider.username}")
        else:
            print(f"✅ Compte mis à jour pour {provider.username}")
        print(f"   → ID: {fake_account_id}")
    
    print("\n✅ Tous les prestataires peuvent maintenant recevoir des paiements!\n")
    print("⚠️  N'oubliez pas d'activer Stripe Connect sur votre compte:")
    print("   https://dashboard.stripe.com/settings/connect\n")

if __name__ == '__main__':
    create_fake_stripe_accounts()
