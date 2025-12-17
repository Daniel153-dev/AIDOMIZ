#!/usr/bin/env python3
"""
Script de sauvegarde complète de la base de données Django
Sauvegarde toutes les tables et données dans un fichier JSON
"""
import os
import sys
import django
from datetime import datetime
import json

# Configuration Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.core.management import call_command
from django.apps import apps


def backup_all_data():
    """Sauvegarde complète de toutes les données"""
    
    # Créer le dossier de sauvegarde s'il n'existe pas
    backup_dir = os.path.join(os.path.dirname(__file__), 'backups')
    os.makedirs(backup_dir, exist_ok=True)
    
    # Nom du fichier avec date et heure
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = os.path.join(backup_dir, f'database_backup_{timestamp}.json')
    
    print("=" * 60)
    print("🔄 SAUVEGARDE COMPLÈTE DE LA BASE DE DONNÉES")
    print("=" * 60)
    print(f"📁 Dossier: {backup_dir}")
    print(f"📄 Fichier: {os.path.basename(backup_file)}")
    print("-" * 60)
    
    # Obtenir toutes les applications et modèles
    all_models = []
    for app_config in apps.get_app_configs():
        if not app_config.name.startswith('django.'):  # Exclure les apps Django internes
            for model in app_config.get_models():
                app_label = model._meta.app_label
                model_name = model._meta.model_name
                all_models.append(f"{app_label}.{model_name}")
    
    print(f"📊 Nombre de modèles à sauvegarder: {len(all_models)}")
    print("-" * 60)
    
    # Liste des modèles sauvegardés
    for i, model in enumerate(all_models, 1):
        print(f"  {i}. {model}")
    
    print("-" * 60)
    print("💾 Sauvegarde en cours...")
    
    try:
        # Utiliser dumpdata pour sauvegarder toutes les données
        with open(backup_file, 'w', encoding='utf-8') as f:
            call_command(
                'dumpdata',
                *all_models,
                indent=2,
                stdout=f,
                natural_foreign=True,
                natural_primary=True
            )
        
        # Obtenir la taille du fichier
        file_size = os.path.getsize(backup_file)
        size_mb = file_size / (1024 * 1024)
        
        print("=" * 60)
        print("✅ SAUVEGARDE TERMINÉE AVEC SUCCÈS!")
        print("=" * 60)
        print(f"📄 Fichier créé: {backup_file}")
        print(f"📦 Taille: {size_mb:.2f} MB ({file_size:,} bytes)")
        print(f"📅 Date: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        print("=" * 60)
        
        return backup_file
        
    except Exception as e:
        print("=" * 60)
        print("❌ ERREUR LORS DE LA SAUVEGARDE")
        print("=" * 60)
        print(f"Erreur: {str(e)}")
        print("=" * 60)
        return None


def list_all_models():
    """Liste tous les modèles de la base de données"""
    
    print("\n" + "=" * 60)
    print("📋 LISTE DE TOUS LES MODÈLES DE LA BASE DE DONNÉES")
    print("=" * 60)
    
    for app_config in apps.get_app_configs():
        if not app_config.name.startswith('django.'):
            models = app_config.get_models()
            if models:
                print(f"\n📦 Application: {app_config.verbose_name} ({app_config.name})")
                print("-" * 60)
                
                for model in models:
                    # Compter les enregistrements
                    try:
                        count = model.objects.count()
                        print(f"  • {model.__name__}: {count:,} enregistrements")
                    except Exception as e:
                        print(f"  • {model.__name__}: Erreur - {str(e)}")
    
    print("=" * 60)


def get_database_statistics():
    """Obtenir les statistiques de la base de données"""
    
    print("\n" + "=" * 60)
    print("📊 STATISTIQUES DE LA BASE DE DONNÉES")
    print("=" * 60)
    
    total_records = 0
    stats = {}
    
    for app_config in apps.get_app_configs():
        if not app_config.name.startswith('django.'):
            app_name = app_config.name
            stats[app_name] = {'models': [], 'total': 0}
            
            for model in app_config.get_models():
                try:
                    count = model.objects.count()
                    total_records += count
                    stats[app_name]['models'].append({
                        'name': model.__name__,
                        'count': count
                    })
                    stats[app_name]['total'] += count
                except Exception:
                    pass
    
    # Afficher les statistiques
    for app_name, data in stats.items():
        if data['models']:
            print(f"\n📦 {app_name}")
            print("-" * 60)
            for model_data in sorted(data['models'], key=lambda x: x['count'], reverse=True):
                print(f"  • {model_data['name']:<30} {model_data['count']:>10,} enregistrements")
            print(f"  {'TOTAL':<30} {data['total']:>10,} enregistrements")
    
    print("\n" + "=" * 60)
    print(f"🎯 TOTAL GLOBAL: {total_records:,} enregistrements")
    print("=" * 60)
    
    return stats


def main():
    """Fonction principale"""
    
    print("\n" + "=" * 60)
    print("🗄️  GESTIONNAIRE DE BASE DE DONNÉES DJANGO")
    print("=" * 60)
    
    # Afficher les statistiques
    get_database_statistics()
    
    # Lister tous les modèles
    list_all_models()
    
    # Demander confirmation
    print("\n" + "=" * 60)
    response = input("Voulez-vous créer une sauvegarde maintenant? (o/n): ")
    
    if response.lower() in ['o', 'oui', 'y', 'yes']:
        backup_file = backup_all_data()
        
        if backup_file:
            print("\n💡 RESTAURATION:")
            print(f"   python manage.py loaddata {backup_file}")
            print("\n💡 OU utilisez le script de restauration:")
            print(f"   python restore_database.py")
    else:
        print("\n⚠️  Sauvegarde annulée.")
    
    print("\n✅ Terminé!\n")


if __name__ == '__main__':
    main()
