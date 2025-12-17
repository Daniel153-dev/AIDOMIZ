#!/usr/bin/env python3
"""
Script de test pour le système de paiement TikTok
"""

import os
import django
import sys

# Configuration Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'prestation_service.settings')
django.setup()

from comptes.models import User
from payments.models import Balance, Payment
from decimal import Decimal
from django.utils import timezone

def main():
    print("\n" + "="*80)
    print("🧪 TEST DU SYSTÈME DE PAIEMENT TIKTOK")
    print("="*80 + "\n")
    
    # 1. Vérifier les utilisateurs
    print("📋 1. VÉRIFICATION DES UTILISATEURS")
    print("-" * 80)
    
    clients = User.objects.filter(user_type='client')
    providers = User.objects.filter(user_type='provider')
    
    print(f"   Clients trouvés: {clients.count()}")
    for client in clients:
        print(f"      • {client.username} ({client.email})")
    
    print(f"\n   Prestataires trouvés: {providers.count()}")
    for provider in providers:
        print(f"      • {provider.username} ({provider.email})")
    
    if not clients.exists():
        print("\n   ⚠️  Aucun client trouvé! Création d'un client test...")
        client = User.objects.create_user(
            username='client_test',
            email='client@test.com',
            password='test123',
            phone='+33612345678',
            user_type='client',
            phone_verified=True
        )
        print(f"   ✅ Client créé: {client.username}")
    else:
        client = clients.first()
    
    if not providers.exists():
        print("\n   ⚠️  Aucun prestataire trouvé! Création d'un prestataire test...")
        provider = User.objects.create_user(
            username='provider_test',
            email='provider@test.com',
            password='test123',
            phone='+33687654321',
            user_type='provider',
            phone_verified=True
        )
        print(f"   ✅ Prestataire créé: {provider.username}")
    else:
        provider = providers.first()
    
    # 2. Vérifier les balances
    print("\n📊 2. VÉRIFICATION DES BALANCES")
    print("-" * 80)
    
    for provider in User.objects.filter(user_type='provider'):
        balance, created = Balance.objects.get_or_create(
            provider=provider,
            defaults={
                'available': Decimal('0.00'),
                'pending': Decimal('0.00')
            }
        )
        status_icon = "✅ créé" if created else "✓ existe"
        print(f"   {status_icon} Balance pour {provider.username}:")
        print(f"      • Disponible: {balance.available}€")
        print(f"      • En attente: {balance.pending}€")
    
    # 3. Créer des paiements de test
    print("\n💳 3. CRÉATION DE PAIEMENTS DE TEST")
    print("-" * 80)
    
    test_payments = [
        {'amount': Decimal('50.00'), 'description': 'Coupe de cheveux'},
        {'amount': Decimal('30.00'), 'description': 'Barbe'},
        {'amount': Decimal('80.00'), 'description': 'Coloration'},
    ]
    
    provider = User.objects.filter(user_type='provider').first()
    client = User.objects.filter(user_type='client').first()
    
    for payment_data in test_payments:
        amount = payment_data['amount']
        platform_fee = (amount * Decimal('0.15')).quantize(Decimal('0.01'))
        provider_amount = amount - platform_fee
        
        payment = Payment.objects.create(
            client=client,
            provider=provider,
            amount=amount,
            platform_fee=platform_fee,
            provider_amount=provider_amount,
            stripe_payment_intent_id=f'pi_test_{timezone.now().timestamp()}',
            status='succeeded',
            description=payment_data['description'],
            withdrawn=False
        )
        
        # Mettre à jour le balance
        balance = Balance.objects.get(provider=provider)
        balance.available += provider_amount
        balance.save()
        
        print(f"   ✅ Paiement créé: {amount}€")
        print(f"      • Client: {client.username}")
        print(f"      • Prestataire: {provider.username}")
        print(f"      • Commission (15%): {platform_fee}€")
        print(f"      • Pour prestataire: {provider_amount}€")
        print(f"      • Description: {payment_data['description']}")
        print()
    
    # 4. Afficher le résumé
    print("📈 4. RÉSUMÉ FINAL")
    print("-" * 80)
    
    for provider in User.objects.filter(user_type='provider'):
        balance = Balance.objects.get(provider=provider)
        payments = Payment.objects.filter(
            provider=provider,
            status='succeeded',
            withdrawn=False
        )
        
        print(f"\n   👤 {provider.username} ({provider.email})")
        print(f"      💰 Solde disponible: {balance.available}€")
        print(f"      ⏳ En attente: {balance.pending}€")
        print(f"      📝 Paiements non retirés: {payments.count()}")
        
        if payments.exists():
            print(f"\n      Détail des paiements:")
            for payment in payments:
                print(f"         • {payment.created_at.strftime('%d/%m/%Y %H:%M')} | "
                      f"{payment.amount}€ (reçu: {payment.provider_amount}€) | "
                      f"{payment.client.username}")
    
    print("\n" + "="*80)
    print("✅ TEST TERMINÉ")
    print("="*80)
    print("\n💡 PROCHAINES ÉTAPES:")
    print("   1. Ouvrir l'app mobile")
    print("   2. Se connecter comme client")
    print("   3. Entrer dans une conversation avec un prestataire")
    print("   4. Cliquer sur l'icône de paiement")
    print("   5. Le paiement devrait fonctionner maintenant! ✨")
    print()

if __name__ == '__main__':
    main()
