#!/usr/bin/env python3
"""
Script de restauration de la base de données Django
Restaure toutes les données depuis un fichier de sauvegarde
"""
import os
import sys
import django
from datetime import datetime
import glob

# Configuration Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.core.management import call_command


def list_backups():
    """Liste tous les fichiers de sauvegarde disponibles"""
    
    backup_dir = os.path.join(os.path.dirname(__file__), 'backups')
    
    if not os.path.exists(backup_dir):
        print("❌ Aucun dossier de sauvegarde trouvé!")
        return []
    
    # Trouver tous les fichiers de sauvegarde
    backup_files = glob.glob(os.path.join(backup_dir, 'database_backup_*.json'))
    backup_files.sort(reverse=True)  # Plus récent en premier
    
    return backup_files


def restore_database(backup_file):
    """Restaure la base de données depuis un fichier"""
    
    print("=" * 60)
    print("🔄 RESTAURATION DE LA BASE DE DONNÉES")
    print("=" * 60)
    print(f"📄 Fichier: {os.path.basename(backup_file)}")
    print("-" * 60)
    
    # Vérifier que le fichier existe
    if not os.path.exists(backup_file):
        print("❌ Fichier de sauvegarde introuvable!")
        return False
    
    # Obtenir la taille du fichier
    file_size = os.path.getsize(backup_file)
    size_mb = file_size / (1024 * 1024)
    print(f"📦 Taille: {size_mb:.2f} MB ({file_size:,} bytes)")
    print("-" * 60)
    
    # AVERTISSEMENT
    print("⚠️  ATTENTION!")
    print("Cette opération va:")
    print("  1. Vider toutes les tables existantes")
    print("  2. Restaurer les données depuis la sauvegarde")
    print("  3. Peut prendre plusieurs minutes selon la taille")
    print("-" * 60)
    
    response = input("Êtes-vous sûr de vouloir continuer? (tapez 'OUI' pour confirmer): ")
    
    if response != 'OUI':
        print("\n⚠️  Restauration annulée.")
        return False
    
    print("\n💾 Restauration en cours...")
    print("⏳ Veuillez patienter...\n")
    
    try:
        # Vider la base de données
        print("1️⃣  Vidage de la base de données...")
        call_command('flush', '--no-input', verbosity=0)
        print("   ✅ Base de données vidée")
        
        # Restaurer les données
        print("\n2️⃣  Restauration des données...")
        call_command('loaddata', backup_file, verbosity=2)
        
        print("\n" + "=" * 60)
        print("✅ RESTAURATION TERMINÉE AVEC SUCCÈS!")
        print("=" * 60)
        print(f"📅 Date: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print("\n" + "=" * 60)
        print("❌ ERREUR LORS DE LA RESTAURATION")
        print("=" * 60)
        print(f"Erreur: {str(e)}")
        print("=" * 60)
        return False


def main():
    """Fonction principale"""
    
    print("\n" + "=" * 60)
    print("🗄️  RESTAURATION DE LA BASE DE DONNÉES DJANGO")
    print("=" * 60)
    
    # Lister les sauvegardes disponibles
    backups = list_backups()
    
    if not backups:
        print("\n❌ Aucune sauvegarde trouvée!")
        print("💡 Créez d'abord une sauvegarde avec:")
        print("   python backup_database.py")
        return
    
    print(f"\n📋 {len(backups)} sauvegarde(s) trouvée(s):\n")
    
    for i, backup in enumerate(backups, 1):
        # Extraire la date du nom du fichier
        basename = os.path.basename(backup)
        timestamp_str = basename.replace('database_backup_', '').replace('.json', '')
        
        try:
            timestamp = datetime.strptime(timestamp_str, '%Y%m%d_%H%M%S')
            date_str = timestamp.strftime('%d/%m/%Y %H:%M:%S')
        except:
            date_str = timestamp_str
        
        # Taille du fichier
        file_size = os.path.getsize(backup)
        size_mb = file_size / (1024 * 1024)
        
        print(f"  {i}. {basename}")
        print(f"     📅 Date: {date_str}")
        print(f"     📦 Taille: {size_mb:.2f} MB")
        print()
    
    # Demander quelle sauvegarde restaurer
    print("=" * 60)
    try:
        choice = int(input(f"Choisissez une sauvegarde (1-{len(backups)}) ou 0 pour annuler: "))
        
        if choice == 0:
            print("\n⚠️  Restauration annulée.")
            return
        
        if 1 <= choice <= len(backups):
            backup_file = backups[choice - 1]
            restore_database(backup_file)
        else:
            print("\n❌ Choix invalide!")
            
    except ValueError:
        print("\n❌ Entrée invalide!")
    except KeyboardInterrupt:
        print("\n\n⚠️  Opération interrompue par l'utilisateur.")
    
    print("\n✅ Terminé!\n")


if __name__ == '__main__':
    main()
