"""
Script pour insérer les catégories de services dans la base de données
Exécuter avec: python manage.py shell < insert_categories.py
Ou: python insert_categories.py
"""

import os
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from prestations.models import ServiceCategory

def insert_categories():
    """Insère toutes les catégories de services organisées en 6 pôles"""

    categories = [
        # Pôle 1: Entretien & Gestion (101-199)
        {
            'id': 101,
            'name': 'Ménage et Nettoyage',
            'description': 'Entretien régulier, grand ménage, nettoyage de vitres, nettoyage après travaux, nettoyage de textiles (tapis, canapés)',
            'icon': 'cleaning-services',
            'order': 101
        },
        {
            'id': 102,
            'name': 'Repassage et Linge',
            'description': 'Repassage à domicile, lessive, pliage, collecte/livraison de linge au pressing',
            'icon': 'iron',
            'order': 102
        },
        {
            'id': 103,
            'name': 'Jardinage & Extérieurs',
            'description': 'Tonte de pelouse, taille de haies, entretien des massifs, désherbage, arrosage, nettoyage de terrasses et balcons',
            'icon': 'nature',
            'order': 103
        },
        {
            'id': 104,
            'name': 'Conciergerie & Gardiennage',
            'description': "Surveillance temporaire de la résidence (pendant les vacances), relevé de courrier, arrosage de plantes d'intérieur",
            'icon': 'shield-checkmark',
            'order': 104
        },
        {
            'id': 105,
            'name': 'Organisation & Rangement',
            'description': 'Home Organising (tri et organisation des espaces), aide au tri de documents',
            'icon': 'filing',
            'order': 105
        },

        # Pôle 2: Bricolage & Dépannage (201-299)
        {
            'id': 201,
            'name': 'Petits Travaux',
            'description': "Montage de meubles (IKEA, etc.), fixation d'étagères/tringles, changement d'ampoules",
            'icon': 'hammer',
            'order': 201
        },
        {
            'id': 202,
            'name': 'Plomberie',
            'description': 'Plomberie (petites fuites, remplacement de joints, débouchage)',
            'icon': 'water',
            'order': 202
        },
        {
            'id': 203,
            'name': 'Électricité',
            'description': 'Raccordement électrique, installation de luminaires, dépannage électrique',
            'icon': 'flash',
            'order': 203
        },
        {
            'id': 204,
            'name': 'Peinture & Rénovation',
            'description': 'Petites surfaces de peinture intérieure, retouches murales, pose de papier peint/revêtement simple',
            'icon': 'color-palette',
            'order': 204
        },
        {
            'id': 205,
            'name': 'Déménagement & Manutention',
            'description': "Aide au port de charges lourdes, aide logistique pour un déménagement, débarras d'encombrants",
            'icon': 'cube',
            'order': 205
        },

        # Pôle 3: Famille & Éducation (301-399)
        {
            'id': 301,
            'name': "Garde d'Enfants",
            'description': 'Babysitting occasionnel, garde régulière périscolaire, accompagnement aux activités',
            'icon': 'happy',
            'order': 301
        },
        {
            'id': 302,
            'name': 'Soutien Scolaire',
            'description': 'Cours particuliers toutes matières et tous niveaux (primaire, collège, lycée, supérieur)',
            'icon': 'school',
            'order': 302
        },
        {
            'id': 303,
            'name': 'Cours à Domicile',
            'description': 'Cours de langues étrangères, cours de musique (instrument), coaching de vie ou professionnel',
            'icon': 'book',
            'order': 303
        },
        {
            'id': 304,
            'name': 'Aide aux Devoirs',
            'description': 'Supervision des devoirs et préparation des examens pour les jeunes enfants',
            'icon': 'pencil',
            'order': 304
        },

        # Pôle 4: Services Personnels & Bien-être (401-499)
        {
            'id': 401,
            'name': 'Beauté & Coiffure',
            'description': 'Coiffure (coupe, brushing, couleur) / Esthétique (manucure, pédicure, épilation) à domicile',
            'icon': 'cut',
            'order': 401
        },
        {
            'id': 402,
            'name': 'Sport & Relaxation',
            'description': 'Coaching sportif personnalisé, séances de yoga/pilates, massages relaxants (non thérapeutiques)',
            'icon': 'fitness',
            'order': 402
        },
        {
            'id': 403,
            'name': 'Livraison de Proximité',
            'description': 'Livraison de courses alimentaires (drive, supermarché) ou de repas préparés, livraison de produits locaux',
            'icon': 'cart',
            'order': 403
        },
        {
            'id': 404,
            'name': 'Couture & Retouches',
            'description': 'Ourlets, réparation de fermetures éclair, retouches simples',
            'icon': 'cut-outline',
            'order': 404
        },

        # Pôle 5: Assistance Numérique & Administrative (501-599)
        {
            'id': 501,
            'name': 'Assistance Informatique',
            'description': "Installation d'équipements (box internet, imprimante), dépannage logiciel, initiation à l'informatique et au web",
            'icon': 'laptop',
            'order': 501
        },
        {
            'id': 502,
            'name': 'Assistance Administrative',
            'description': "Aide à la déclaration d'impôts, remplissage de formulaires, rédaction de courriers, classement de documents",
            'icon': 'document-text',
            'order': 502
        },
        {
            'id': 503,
            'name': 'Sécurité & Domotique',
            'description': 'Installation simple de systèmes de sécurité ou de gestion de la maison connectée',
            'icon': 'lock-closed',
            'order': 503
        },

        # Pôle 6: Services Spécialisés (601-699)
        {
            'id': 601,
            'name': 'Soins Animaux',
            'description': 'Promenade de chien, Pet-sitting (garde ponctuelle ou visite), soins simples (hors vétérinaire)',
            'icon': 'paw',
            'order': 601
        },
        {
            'id': 602,
            'name': 'Chef à Domicile',
            'description': 'Préparation de repas pour la semaine (Batch Cooking), service de Chef pour un événement spécial',
            'icon': 'restaurant',
            'order': 602
        },
        {
            'id': 603,
            'name': 'Aide à la Personne',
            'description': 'Assistance aux personnes âgées ou handicapées (aide au lever, toilette, repas, accompagnement extérieur)',
            'icon': 'heart',
            'order': 603
        },
        {
            'id': 604,
            'name': 'Entretien de Véhicules',
            'description': 'Lavage et nettoyage intérieur/extérieur du véhicule à domicile',
            'icon': 'car',
            'order': 604
        },
    ]

    created_count = 0
    updated_count = 0

    for cat_data in categories:
        cat_id = cat_data.pop('id')
        category, created = ServiceCategory.objects.update_or_create(
            id=cat_id,
            defaults=cat_data
        )

        if created:
            created_count += 1
            print(f"✓ Créée: {category.name} (ID: {category.id})")
        else:
            updated_count += 1
            print(f"↻ Mise à jour: {category.name} (ID: {category.id})")

    print(f"\n{'='*60}")
    print(f"✅ Résumé:")
    print(f"   - {created_count} catégories créées")
    print(f"   - {updated_count} catégories mises à jour")
    print(f"   - {created_count + updated_count} catégories au total")
    print(f"{'='*60}\n")

    # Vérification
    total = ServiceCategory.objects.count()
    print(f"Nombre total de catégories dans la BD: {total}")

    # Afficher par pôle
    poles = [
        ('Pôle 1: Entretien & Gestion', 101, 199),
        ('Pôle 2: Bricolage & Dépannage', 201, 299),
        ('Pôle 3: Famille & Éducation', 301, 399),
        ('Pôle 4: Services Personnels', 401, 499),
        ('Pôle 5: Assistance Numérique', 501, 599),
        ('Pôle 6: Services Spécialisés', 601, 699),
    ]

    print("\nCatégories par pôle:")
    for pole_name, min_id, max_id in poles:
        count = ServiceCategory.objects.filter(id__gte=min_id, id__lte=max_id).count()
        print(f"  - {pole_name}: {count} catégories")


if __name__ == '__main__':
    print("\n" + "="*60)
    print("Insertion des catégories de services")
    print("="*60 + "\n")
    insert_categories()
    print("\n✅ Terminé!\n")
