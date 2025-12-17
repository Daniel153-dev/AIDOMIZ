#!/usr/bin/env python
"""
Script pour créer des comptes de test (client et prestataire)
"""
import os
import sys
import django

# Configurer Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from comptes.models import Utilisateur, ProfilPrestataire
from prestations.models import CategorieService

def create_test_users():
    print("🔄 Création des comptes de test...")

    # 1. CRÉER LE COMPTE CLIENT
    print("\n📝 Création du compte CLIENT...")
    client, created = Utilisateur.objects.get_or_create(
        email='client@test.com',
        defaults={
            'nom_utilisateur': 'client_test',
            'prenom': 'Jean',
            'nom': 'Dupont',
            'type_utilisateur': 'client',
            'numero_telephone': '+33612345678',
            'telephone_verifie': True,
            'email_verifie': True,
            'pays': 'FR',
            'ville': 'Paris',
            'code_postal': '75001',
            'est_actif': True,
        }
    )

    if created:
        client.set_password('Client123')
        client.save()
        print(f"✅ Compte CLIENT créé: {client.email}")
    else:
        client.set_password('Client123')
        client.save()
        print(f"⚠️  Compte CLIENT existe déjà, mot de passe réinitialisé: {client.email}")

    # 2. CRÉER LE COMPTE PRESTATAIRE
    print("\n📝 Création du compte PRESTATAIRE...")
    prestataire, created = Utilisateur.objects.get_or_create(
        email='prestataire@test.com',
        defaults={
            'nom_utilisateur': 'prestataire_test',
            'prenom': 'Marie',
            'nom': 'Martin',
            'type_utilisateur': 'provider',
            'numero_telephone': '+33698765432',
            'telephone_verifie': True,
            'email_verifie': True,
            'photo_profil': 'https://i.pravatar.cc/300?img=5',
            'pays': 'FR',
            'ville': 'Lyon',
            'code_postal': '69001',
            'est_actif': True,
        }
    )

    if created:
        prestataire.set_password('Prestataire123')
        prestataire.save()
        print(f"✅ Compte PRESTATAIRE créé: {prestataire.email}")
    else:
        prestataire.set_password('Prestataire123')
        prestataire.save()
        print(f"⚠️  Compte PRESTATAIRE existe déjà, mot de passe réinitialisé: {prestataire.email}")

    # 3. CRÉER LE PROFIL PRESTATAIRE
    print("\n📝 Création du profil prestataire...")
    profil, created = ProfilPrestataire.objects.get_or_create(
        utilisateur=prestataire,
        defaults={
            'nom_entreprise': 'Services Marie',
            'description': 'Prestataire de services professionnels avec 5 ans d\'expérience. Spécialisée dans le ménage et l\'entretien.',
            'annees_experience': 5,
            'tarif_horaire': 25.00,
            'distance_km': 20,
            'frais_deplacement_par_km': 1.50,
            'statut_verification': 'verifie',
            'est_disponible': True,
            'note_globale': 4.8,
            'total_avis': 45,
            'total_reservations': 120,
            'taux_acceptation': 95.5,
            'acceptation_automatique': False,
        }
    )

    if created:
        print(f"✅ Profil prestataire créé pour {prestataire.email}")
    else:
        print(f"⚠️  Profil prestataire existe déjà pour {prestataire.email}")

    # 4. AJOUTER DES CATÉGORIES DE SERVICES AU PRESTATAIRE
    print("\n📝 Ajout des catégories de services...")
    try:
        menage = CategorieService.objects.filter(nom__icontains='Ménage').first()
        nettoyage = CategorieService.objects.filter(nom__icontains='Nettoyage').first()

        if menage:
            profil.categories.add(menage)
            print(f"✅ Catégorie ajoutée: {menage.nom}")
        if nettoyage:
            profil.categories.add(nettoyage)
            print(f"✅ Catégorie ajoutée: {nettoyage.nom}")
    except Exception as e:
        print(f"⚠️  Erreur lors de l'ajout des catégories: {e}")

    # AFFICHER LES IDENTIFIANTS
    print("\n" + "="*60)
    print("🎉 COMPTES DE TEST CRÉÉS AVEC SUCCÈS!")
    print("="*60)
    print("\n📧 COMPTE CLIENT:")
    print(f"   Email: client@test.com")
    print(f"   Mot de passe: Client123")
    print(f"   Nom: {client.prenom} {client.nom}")
    print(f"   Type: Client")

    print("\n👔 COMPTE PRESTATAIRE:")
    print(f"   Email: prestataire@test.com")
    print(f"   Mot de passe: Prestataire123")
    print(f"   Nom: {prestataire.prenom} {prestataire.nom}")
    print(f"   Type: Prestataire")
    print(f"   Entreprise: {profil.nom_entreprise}")
    print(f"   Note: {profil.note_globale}/5")

    print("\n" + "="*60)
    print("✅ Vous pouvez maintenant vous connecter avec ces identifiants!")
    print("="*60 + "\n")

if __name__ == '__main__':
    create_test_users()
