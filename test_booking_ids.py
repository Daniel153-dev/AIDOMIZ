#!/usr/bin/env python3
"""
Script de test pour vérifier que les réservations sont créées
avec le bon prestataire.
"""

import os
import sys
import django

# Setup Django
sys.path.append('/home/nithadiene/Projects/project CLIENT/mandjelet/prestation_service/backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from comptes.models import User, Booking
from django.utils import timezone

def test_booking_ids():
    """Vérifier les IDs des utilisateurs et réservations"""
    
    print("\n" + "="*60)
    print("🔍 TEST : Vérification des IDs prestataires")
    print("="*60 + "\n")
    
    # 1. Lister tous les prestataires
    print("📋 Liste des prestataires disponibles:\n")
    providers = User.objects.filter(user_type='provider')
    
    for provider in providers:
        print(f"  User ID: {provider.id:2d} | Nom: {provider.first_name} {provider.last_name}")
    
    print("\n" + "-"*60 + "\n")
    
    # 2. Vérifier les réservations existantes
    print("📅 Réservations existantes:\n")
    bookings = Booking.objects.all().order_by('-created_at')[:10]
    
    if not bookings:
        print("  ❌ Aucune réservation trouvée")
    else:
        for booking in bookings:
            status_emoji = {
                'pending': '⏳',
                'confirmed': '✅',
                'in_progress': '🔄',
                'completed': '✔️',
                'cancelled': '❌'
            }.get(booking.status, '❓')
            
            print(f"  ID: {booking.id:2d} | {status_emoji} {booking.status:12s} | "
                  f"Provider: {booking.provider.first_name} {booking.provider.last_name:15s} "
                  f"(ID: {booking.provider.id:2d}) | "
                  f"Service: {booking.service_name}")
    
    print("\n" + "-"*60 + "\n")
    
    # 3. Trouver le prestataire "Coiffeur 237"
    print("🎯 Recherche du Coiffeur 237:\n")
    
    try:
        coiffeur = User.objects.get(
            first_name__icontains='coiffeur',
            last_name='237',
            user_type='provider'
        )
        print(f"  ✅ Trouvé: {coiffeur.first_name} {coiffeur.last_name}")
        print(f"     User ID: {coiffeur.id}")
        print(f"     Email: {coiffeur.username}")
        
        # Vérifier ses réservations
        coiffeur_bookings = Booking.objects.filter(provider=coiffeur)
        print(f"\n  📊 Réservations pour ce prestataire: {coiffeur_bookings.count()}")
        
        if coiffeur_bookings.exists():
            print("\n  Détails:")
            for booking in coiffeur_bookings:
                print(f"    - {booking.service_name} | {booking.booking_date} | {booking.status}")
        
    except User.DoesNotExist:
        print("  ❌ Coiffeur 237 non trouvé dans la base")
    
    print("\n" + "-"*60 + "\n")
    
    # 4. Vérifier Demo User
    print("👤 Recherche de Demo User:\n")
    
    try:
        demo = User.objects.get(
            first_name='Demo',
            last_name='User',
            user_type='provider'
        )
        print(f"  ✅ Trouvé: {demo.first_name} {demo.last_name}")
        print(f"     User ID: {demo.id}")
        
        demo_bookings = Booking.objects.filter(provider=demo)
        print(f"\n  📊 Réservations pour Demo User: {demo_bookings.count()}")
        
        if demo_bookings.exists():
            print("\n  Détails:")
            for booking in demo_bookings:
                print(f"    - {booking.service_name} | {booking.booking_date} | {booking.status}")
        
    except User.DoesNotExist:
        print("  ❌ Demo User non trouvé")
    
    print("\n" + "="*60)
    print("✅ Test terminé")
    print("="*60 + "\n")
    
    # 5. Instructions
    print("📝 Pour tester la correction du bug:\n")
    print("  1. Lancer l'application mobile")
    print("  2. Se connecter avec un compte client")
    print("  3. Aller sur Recherche → Beauté & Coiffure")
    print("  4. Cliquer sur 'Coiffeur 237'")
    print("  5. Cliquer sur 'Réserver'")
    print("  6. Remplir et confirmer la réservation")
    print("  7. Relancer ce script pour vérifier\n")
    print(f"  La nouvelle réservation DOIT avoir provider_id = {coiffeur.id if 'coiffeur' in locals() else '?'}")
    print(f"  Et PAS provider_id = {demo.id if 'demo' in locals() else '?'}\n")

if __name__ == '__main__':
    test_booking_ids()
