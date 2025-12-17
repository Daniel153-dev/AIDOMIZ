#!/usr/bin/env python3
"""
Script de vérification avant passage en production.
Vérifie que tout est configuré correctement pour le mode LIVE.
"""

import os
import sys
import django

# Configuration Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.conf import settings
from payments.models import StripeAccount, Payment, Balance
from comptes.models import User
import stripe

def check_stripe_keys():
    """Vérifier les clés Stripe"""
    print("🔑 Vérification des clés Stripe...")
    
    pub_key = settings.STRIPE_PUBLISHABLE_KEY
    secret_key = settings.STRIPE_SECRET_KEY
    
    if not pub_key or not secret_key:
        print("   ❌ Clés Stripe manquantes dans .env")
        return False
    
    if 'test' in secret_key:
        print(f"   ⚠️  Mode TEST détecté : {pub_key[:20]}...")
        print("   💡 Pour passer en LIVE, utilise les clés pk_live_... et sk_live_...")
        return False
    
    if 'live' in secret_key:
        print(f"   ✅ Mode LIVE activé : {pub_key[:20]}...")
        return True
    
    print("   ⚠️  Impossible de déterminer le mode")
    return False

def check_fake_accounts():
    """Vérifier s'il reste des comptes fake"""
    print("\n🧹 Vérification des comptes fake...")
    
    fake_accounts = StripeAccount.objects.filter(stripe_account_id__startswith='acct_fake_')
    count = fake_accounts.count()
    
    if count > 0:
        print(f"   ⚠️  {count} comptes fake trouvés")
        print("   💡 Lance : python3 delete_fake_accounts.py")
        return False
    
    print("   ✅ Aucun compte fake")
    return True

def check_stripe_connect():
    """Vérifier si Stripe Connect est activé"""
    print("\n🔌 Vérification de Stripe Connect...")
    
    stripe.api_key = settings.STRIPE_SECRET_KEY
    
    try:
        # Essayer de créer un compte test (et l'annuler immédiatement)
        # Cela permet de vérifier si Connect est activé
        account = stripe.Account.create(
            type='express',
            country='FR',
            email='test@test.com',
            capabilities={
                'card_payments': {'requested': True},
                'transfers': {'requested': True},
            },
        )
        
        # Supprimer le compte test
        stripe.Account.delete(account.id)
        
        print("   ✅ Stripe Connect est activé !")
        return True
        
    except stripe.error.PermissionError:
        print("   ❌ Stripe Connect N'EST PAS activé")
        print("   💡 Va sur : https://dashboard.stripe.com/settings/connect")
        return False
    except Exception as e:
        print(f"   ⚠️  Erreur lors de la vérification : {e}")
        return False

def check_database():
    """Vérifier l'état de la base de données"""
    print("\n💾 Vérification de la base de données...")
    
    total_users = User.objects.count()
    providers = User.objects.filter(user_type='provider').count()
    clients = User.objects.filter(user_type='client').count()
    
    print(f"   • {total_users} utilisateurs au total")
    print(f"   • {providers} prestataires")
    print(f"   • {clients} clients")
    
    active_accounts = StripeAccount.objects.filter(is_onboarded=True).count()
    payments = Payment.objects.count()
    
    print(f"   • {active_accounts} comptes Stripe activés")
    print(f"   • {payments} paiements enregistrés")
    
    return True

def check_environment():
    """Vérifier les variables d'environnement"""
    print("\n🌍 Vérification de l'environnement...")
    
    checks = {
        'DEBUG': settings.DEBUG,
        'ALLOWED_HOSTS': settings.ALLOWED_HOSTS,
        'FRONTEND_URL': getattr(settings, 'FRONTEND_URL', None),
    }
    
    for key, value in checks.items():
        if value:
            if key == 'DEBUG' and value == True:
                print(f"   ⚠️  {key} = {value} (devrait être False en production)")
            else:
                print(f"   ✅ {key} = {value}")
        else:
            print(f"   ❌ {key} non défini")
    
    return True

def main():
    """Fonction principale"""
    print("╔═══════════════════════════════════════════════════════════╗")
    print("║                                                           ║")
    print("║     VÉRIFICATION AVANT PASSAGE EN PRODUCTION             ║")
    print("║                                                           ║")
    print("╚═══════════════════════════════════════════════════════════╝\n")
    
    results = {
        'Clés Stripe': check_stripe_keys(),
        'Comptes fake': check_fake_accounts(),
        'Stripe Connect': check_stripe_connect(),
        'Base de données': check_database(),
        'Environnement': check_environment(),
    }
    
    print("\n" + "="*60)
    print("📊 RÉSUMÉ")
    print("="*60 + "\n")
    
    all_ok = True
    for check, result in results.items():
        status = "✅" if result else "❌"
        print(f"{status} {check}")
        if not result:
            all_ok = False
    
    print("\n" + "="*60)
    
    if all_ok:
        print("\n🎉 TOUT EST PRÊT POUR LA PRODUCTION !\n")
        print("Prochaines étapes :")
        print("1. Active Stripe Connect : https://dashboard.stripe.com/settings/connect")
        print("2. Lance l'app et teste l'onboarding d'un prestataire")
        print("3. Teste un paiement réel avec une vraie carte")
        print("4. Vérifie le Dashboard Stripe\n")
    else:
        print("\n⚠️  ATTENTION : Certaines vérifications ont échoué\n")
        print("Corrige les problèmes avant de passer en production.\n")
        print("📚 Documentation : PASSAGE_EN_PRODUCTION.md\n")

if __name__ == '__main__':
    main()
