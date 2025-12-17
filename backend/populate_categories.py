#!/usr/bin/env python
"""
Script pour peupler la base de données avec les 25 catégories de services.
Ces IDs correspondent aux catégories définies dans frontend/constants/categories.ts

Usage:
    python manage.py shell < populate_categories.py
    # ou
    python populate_categories.py (si vous configurez DJANGO_SETTINGS_MODULE)
"""

import os
import django

# Configuration Django (si lancé directement)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from prestations.models import ServiceCategory, Service


def populate_categories():
    """Créer les 25 catégories de services avec leurs IDs correspondants"""

    categories_data = [
        # Pôle 1: Entretien & Gestion (101-105)
        {
            "id": 101,
            "name": "Ménage et Nettoyage",
            "description": "Entretien régulier, grand ménage, nettoyage de vitres",
            "icon": "cleaning-services",
        },
        {
            "id": 102,
            "name": "Repassage et Linge",
            "description": "Repassage à domicile, lessive, pliage",
            "icon": "iron",
        },
        {
            "id": 103,
            "name": "Jardinage & Extérieurs",
            "description": "Tonte de pelouse, taille de haies, entretien des massifs",
            "icon": "nature",
        },
        {
            "id": 104,
            "name": "Conciergerie & Gardiennage",
            "description": "Surveillance temporaire, relevé de courrier",
            "icon": "shield-checkmark",
        },
        {
            "id": 105,
            "name": "Organisation & Rangement",
            "description": "Home Organising, aide au tri de documents",
            "icon": "filing",
        },

        # Pôle 2: Bricolage & Dépannage (201-205)
        {
            "id": 201,
            "name": "Petits Travaux",
            "description": "Montage de meubles, fixation d'étagères",
            "icon": "hammer",
        },
        {
            "id": 202,
            "name": "Plomberie",
            "description": "Petites fuites, remplacement de joints, débouchage",
            "icon": "water",
        },
        {
            "id": 203,
            "name": "Électricité",
            "description": "Raccordement, installation de luminaires",
            "icon": "flash",
        },
        {
            "id": 204,
            "name": "Peinture & Rénovation",
            "description": "Peinture intérieure, retouches murales",
            "icon": "color-palette",
        },
        {
            "id": 205,
            "name": "Déménagement & Manutention",
            "description": "Aide au port de charges lourdes",
            "icon": "cube",
        },

        # Pôle 3: Famille & Éducation (301-304)
        {
            "id": 301,
            "name": "Garde d'Enfants",
            "description": "Babysitting occasionnel, garde régulière",
            "icon": "happy",
        },
        {
            "id": 302,
            "name": "Soutien Scolaire",
            "description": "Cours particuliers tous niveaux",
            "icon": "school",
        },
        {
            "id": 303,
            "name": "Cours à Domicile",
            "description": "Cours de langues, musique, coaching",
            "icon": "book",
        },
        {
            "id": 304,
            "name": "Aide aux Devoirs",
            "description": "Supervision des devoirs et examens",
            "icon": "pencil",
        },

        # Pôle 4: Services Personnels (401-404)
        {
            "id": 401,
            "name": "Beauté & Coiffure",
            "description": "Coiffure, esthétique à domicile",
            "icon": "cut",
        },
        {
            "id": 402,
            "name": "Sport & Relaxation",
            "description": "Coaching sportif, yoga, massages",
            "icon": "fitness",
        },
        {
            "id": 403,
            "name": "Livraison de Proximité",
            "description": "Livraison de courses, repas",
            "icon": "cart",
        },
        {
            "id": 404,
            "name": "Couture & Retouches",
            "description": "Ourlets, réparation de vêtements",
            "icon": "cut-outline",
        },

        # Pôle 5: Assistance Numérique (501-503)
        {
            "id": 501,
            "name": "Assistance Informatique",
            "description": "Installation d'équipements, dépannage",
            "icon": "laptop",
        },
        {
            "id": 502,
            "name": "Assistance Administrative",
            "description": "Aide aux déclarations, formulaires",
            "icon": "document-text",
        },
        {
            "id": 503,
            "name": "Sécurité & Domotique",
            "description": "Installation de systèmes de sécurité",
            "icon": "lock-closed",
        },

        # Pôle 6: Services Spécialisés (601-604)
        {
            "id": 601,
            "name": "Soins Animaux",
            "description": "Promenade de chien, Pet-sitting",
            "icon": "paw",
        },
        {
            "id": 602,
            "name": "Chef à Domicile",
            "description": "Préparation de repas, Batch Cooking",
            "icon": "restaurant",
        },
        {
            "id": 603,
            "name": "Aide à la Personne",
            "description": "Assistance aux personnes âgées",
            "icon": "heart",
        },
        {
            "id": 604,
            "name": "Entretien de Véhicules",
            "description": "Lavage et nettoyage de voiture",
            "icon": "car",
        },
    ]

    created_count = 0
    updated_count = 0

    for cat_data in categories_data:
        category, created = ServiceCategory.objects.update_or_create(
            id=cat_data["id"],
            defaults={
                "name": cat_data["name"],
                "description": cat_data["description"],
                "icon": cat_data["icon"],
                "is_active": True,
                "order": cat_data["id"],
            }
        )

        if created:
            created_count += 1
            print(f"✅ Créé: {category.name} (ID: {category.id})")
        else:
            updated_count += 1
            print(f"🔄 Mis à jour: {category.name} (ID: {category.id})")

        # Créer un service par défaut pour chaque catégorie (optionnel)
        service, service_created = Service.objects.get_or_create(
            category=category,
            name=f"Service {category.name}",
            defaults={
                "description": cat_data["description"],
                "pricing_type": "hourly",
                "base_price": 30.00,
                "is_active": True,
            }
        )

        if service_created:
            print(f"  └─ Service créé: {service.name}")

    print(f"\n📊 Résumé:")
    print(f"   - Catégories créées: {created_count}")
    print(f"   - Catégories mises à jour: {updated_count}")
    print(f"   - Total: {created_count + updated_count}")
    print(f"\n✅ Base de données peuplée avec succès!")


if __name__ == "__main__":
    populate_categories()
