"""
Script pour supprimer les comptes Stripe fake et préparer la production

À utiliser APRÈS avoir activé Stripe Connect sur ton compte.

Usage:
    python3 delete_fake_accounts.py
"""

import os
import sys
import django

# Configuration Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from payments.models import StripeAccount, Payment, Balance
from comptes.models import User

def delete_fake_accounts():
    """Supprimer tous les comptes Stripe fake"""
    
    print("=" * 70)
    print("🗑️  SUPPRESSION DES COMPTES STRIPE FAKE")
    print("=" * 70)
    print()
    
    # Compter les comptes fake
    fake_accounts = StripeAccount.objects.filter(
        stripe_account_id__startswith='acct_fake_'
    )
    
    count = fake_accounts.count()
    
    if count == 0:
        print("✅ Aucun compte fake trouvé !")
        print("   Tous les comptes sont déjà des vrais comptes Stripe Connect.")
        return
    
    print(f"📊 {count} compte(s) fake trouvé(s)")
    print()
    
    # Afficher la liste
    for account in fake_accounts:
        user = account.user
        print(f"   • {user.username} ({user.email})")
        print(f"     ID fake : {account.stripe_account_id}")
    
    print()
    print("⚠️  ATTENTION : Cette action est IRRÉVERSIBLE !")
    print()
    confirmation = input("Voulez-vous VRAIMENT supprimer ces comptes ? (oui/non) : ")
    
    if confirmation.lower() != 'oui':
        print()
        print("❌ Annulé. Aucun compte supprimé.")
        return
    
    print()
    print("🔄 Suppression en cours...")
    print()
    
    deleted_count = 0
    
    for account in fake_accounts:
        user = account.user
        account_id = account.stripe_account_id
        
        try:
            # Supprimer le compte
            account.delete()
            deleted_count += 1
            print(f"   ✅ {user.username} → Compte fake supprimé")
            
        except Exception as e:
            print(f"   ❌ {user.username} → Erreur : {e}")
    
    print()
    print("=" * 70)
    print(f"✅ Suppression terminée : {deleted_count}/{count} compte(s) supprimé(s)")
    print("=" * 70)
    print()
    print("📝 PROCHAINES ÉTAPES :")
    print("   1. Les prestataires doivent maintenant activer leur compte via l'app")
    print("   2. Ils seront redirigés vers Stripe pour l'onboarding")
    print("   3. Après validation, ils pourront recevoir de vrais paiements")
    print()


def show_statistics():
    """Afficher les statistiques des comptes"""
    
    print()
    print("=" * 70)
    print("📊 STATISTIQUES")
    print("=" * 70)
    print()
    
    total_accounts = StripeAccount.objects.count()
    fake_accounts = StripeAccount.objects.filter(
        stripe_account_id__startswith='acct_fake_'
    ).count()
    real_accounts = total_accounts - fake_accounts
    
    onboarded = StripeAccount.objects.filter(is_onboarded=True).count()
    charges_enabled = StripeAccount.objects.filter(charges_enabled=True).count()
    payouts_enabled = StripeAccount.objects.filter(payouts_enabled=True).count()
    
    total_providers = User.objects.filter(user_type='provider').count()
    providers_with_account = StripeAccount.objects.values('user').distinct().count()
    providers_without_account = total_providers - providers_with_account
    
    print(f"   Prestataires totaux          : {total_providers}")
    print(f"   Avec compte Stripe           : {providers_with_account}")
    print(f"   Sans compte Stripe           : {providers_without_account}")
    print()
    print(f"   Comptes Stripe totaux        : {total_accounts}")
    print(f"   - Comptes fake (dev)         : {fake_accounts}")
    print(f"   - Comptes réels (production) : {real_accounts}")
    print()
    print(f"   Onboarding complété          : {onboarded}")
    print(f"   Paiements activés            : {charges_enabled}")
    print(f"   Retraits activés             : {payouts_enabled}")
    print()
    
    # Paiements
    total_payments = Payment.objects.count()
    completed_payments = Payment.objects.filter(status='succeeded').count()
    pending_payments = Payment.objects.filter(status='pending').count()
    
    print(f"   Paiements totaux             : {total_payments}")
    print(f"   - Réussis                    : {completed_payments}")
    print(f"   - En attente                 : {pending_payments}")
    print()
    
    # Soldes
    total_balances = Balance.objects.count()
    if total_balances > 0:
        from decimal import Decimal
        total_available = sum(b.available for b in Balance.objects.all())
        total_pending = sum(b.pending for b in Balance.objects.all())
        
        print(f"   Soldes totaux                : {total_balances} prestataire(s)")
        print(f"   - Disponible                 : {total_available:.2f} €")
        print(f"   - En attente                 : {total_pending:.2f} €")
    
    print("=" * 70)
    print()


if __name__ == '__main__':
    print()
    print("╔══════════════════════════════════════════════════════════════════════╗")
    print("║                                                                      ║")
    print("║          GESTION DES COMPTES STRIPE - MODE PRODUCTION               ║")
    print("║                                                                      ║")
    print("╚══════════════════════════════════════════════════════════════════════╝")
    
    # Afficher les statistiques
    show_statistics()
    
    # Demander l'action
    print("ACTIONS DISPONIBLES :")
    print("   1. Supprimer les comptes fake")
    print("   2. Voir les statistiques seulement")
    print("   3. Quitter")
    print()
    
    choice = input("Votre choix (1/2/3) : ")
    
    if choice == '1':
        delete_fake_accounts()
    elif choice == '2':
        print("\n✅ Statistiques affichées ci-dessus.")
    else:
        print("\n👋 Au revoir !")
