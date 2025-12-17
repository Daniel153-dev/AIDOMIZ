#!/usr/bin/env python3
"""
Script de test pour vérifier le système de paiements et retraits
"""
import os
import sys
import django

# Configuration Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from comptes.models import User
from payments.models import Payment, Payout, Balance
from decimal import Decimal
from django.utils import timezone

def test_payment_withdrawal_system():
    print("=" * 80)
    print("🧪 TEST DU SYSTÈME DE PAIEMENTS ET RETRAITS")
    print("=" * 80)
    
    # 1. Trouver un prestataire
    provider = User.objects.filter(user_type='provider').first()
    if not provider:
        print("❌ Aucun prestataire trouvé")
        return
    
    print(f"\n✅ Prestataire: {provider.get_full_name()} ({provider.email})")
    
    # 2. Vérifier ses paiements
    all_payments = Payment.objects.filter(provider=provider, status='succeeded')
    non_withdrawn = all_payments.filter(withdrawn=False)
    withdrawn = all_payments.filter(withdrawn=True)
    
    print(f"\n📊 STATISTIQUES DES PAIEMENTS:")
    print(f"   Total paiements réussis: {all_payments.count()}")
    print(f"   Non retirés: {non_withdrawn.count()}")
    print(f"   Retirés: {withdrawn.count()}")
    
    if non_withdrawn.exists():
        print(f"\n💰 PAIEMENTS NON RETIRÉS:")
        total_available = Decimal('0')
        for payment in non_withdrawn[:5]:  # Montrer les 5 premiers
            print(f"   - {payment.created_at.strftime('%d/%m/%Y %H:%M')} | "
                  f"Client: {payment.client.get_full_name()} | "
                  f"Montant: {payment.amount}€ | Part: {payment.provider_amount}€")
            total_available += payment.provider_amount
        
        if non_withdrawn.count() > 5:
            print(f"   ... et {non_withdrawn.count() - 5} autres")
        
        print(f"\n   💵 Total disponible: {total_available}€")
    else:
        print(f"\n   ℹ️  Aucun paiement non retiré")
    
    # 3. Vérifier le solde
    try:
        balance = Balance.objects.get(provider=provider)
        print(f"\n💰 SOLDE:")
        print(f"   Disponible: {balance.available}€")
        print(f"   En attente: {balance.pending}€")
    except Balance.DoesNotExist:
        print(f"\n   ℹ️  Aucun solde trouvé")
    
    # 4. Vérifier les retraits
    payouts = Payout.objects.filter(provider=provider).order_by('-created_at')
    if payouts.exists():
        print(f"\n📤 RETRAITS:")
        for payout in payouts[:5]:
            status_icon = {
                'pending': '⏳',
                'approved': '✓',
                'paid': '✅',
                'refused': '❌',
            }.get(payout.status, '?')
            
            print(f"   {status_icon} {payout.created_at.strftime('%d/%m/%Y')} | "
                  f"{payout.amount}€ | {payout.status}")
            
            if payout.status == 'paid' and hasattr(payout, 'included_payments'):
                withdrawn_count = payout.included_payments.count()
                if withdrawn_count > 0:
                    print(f"      → {withdrawn_count} paiements retirés")
    else:
        print(f"\n   ℹ️  Aucun retrait trouvé")
    
    # 5. Vérifier les paiements retirés
    if withdrawn.exists():
        print(f"\n✅ PAIEMENTS RETIRÉS:")
        for payment in withdrawn[:3]:
            payout_info = ""
            if payment.payout:
                payout_info = f" (Retrait #{payment.payout.id})"
            print(f"   - {payment.created_at.strftime('%d/%m/%Y %H:%M')} | "
                  f"{payment.provider_amount}€ | "
                  f"Retiré le {payment.withdrawn_at.strftime('%d/%m/%Y') if payment.withdrawn_at else 'N/A'}"
                  f"{payout_info}")
    
    print("\n" + "=" * 80)
    print("✅ Test terminé")
    print("=" * 80)

if __name__ == '__main__':
    test_payment_withdrawal_system()
