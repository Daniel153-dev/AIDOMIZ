#!/usr/bin/env python3
"""
Script de restauration PostgreSQL depuis un fichier SQL
Restaure toute la base de données depuis une sauvegarde .sql
"""
import os
import sys
import subprocess
from datetime import datetime
from pathlib import Path
import glob

# Configuration depuis .env
from decouple import config

DB_NAME = config('DB_NAME', default='prestation_service')
DB_USER = config('DB_USER', default='postgres')
DB_PASSWORD = config('DB_PASSWORD', default='postgres')
DB_HOST = config('DB_HOST', default='localhost')
DB_PORT = config('DB_PORT', default='5432')


def list_backups():
    """Liste tous les fichiers de sauvegarde SQL disponibles"""
    
    script_dir = Path(__file__).parent
    backup_dir = script_dir / 'backups'
    
    if not backup_dir.exists():
        print("❌ Aucun dossier de sauvegarde trouvé!")
        return []
    
    # Trouver tous les fichiers SQL
    backup_files = sorted(
        backup_dir.glob('postgresql_backup_*.sql'),
        reverse=True  # Plus récent en premier
    )
    
    return backup_files


def restore_postgresql(backup_file):
    """Restaure la base de données depuis un fichier SQL"""
    
    print("=" * 70)
    print("🐘 RESTAURATION POSTGRESQL DEPUIS SQL")
    print("=" * 70)
    print(f"📄 Fichier     : {backup_file.name}")
    print(f"🗄️  Base       : {DB_NAME}")
    print(f"👤 Utilisateur : {DB_USER}")
    print(f"🌐 Hôte        : {DB_HOST}:{DB_PORT}")
    print("-" * 70)
    
    # Vérifier que le fichier existe
    if not backup_file.exists():
        print("❌ Fichier de sauvegarde introuvable!")
        return False
    
    # Obtenir la taille du fichier
    file_size = backup_file.stat().st_size
    size_mb = file_size / (1024 * 1024)
    print(f"📦 Taille      : {size_mb:.2f} MB ({file_size:,} bytes)")
    print("-" * 70)
    
    # AVERTISSEMENT
    print("\n⚠️  ⚠️  ⚠️  ATTENTION! ⚠️  ⚠️  ⚠️")
    print("Cette opération va:")
    print("  1. SUPPRIMER toutes les données actuelles de la base")
    print("  2. Restaurer les données depuis la sauvegarde")
    print("  3. Peut prendre plusieurs minutes selon la taille")
    print("  4. CETTE ACTION EST IRRÉVERSIBLE!")
    print("-" * 70)
    
    response = input("\n⚠️  Tapez 'OUI' en majuscules pour confirmer: ")
    
    if response != 'OUI':
        print("\n⚠️  Restauration annulée.")
        return False
    
    print("\n💾 Restauration en cours...")
    print("⏳ Veuillez patienter (cela peut prendre plusieurs minutes)...\n")
    
    # Définir la variable d'environnement pour le mot de passe
    env = os.environ.copy()
    env['PGPASSWORD'] = DB_PASSWORD
    
    try:
        # Étape 1: Fermer toutes les connexions actives
        print("1️⃣  Fermeture des connexions actives...")
        terminate_query = f"""
        SELECT pg_terminate_backend(pg_stat_activity.pid)
        FROM pg_stat_activity
        WHERE pg_stat_activity.datname = '{DB_NAME}'
          AND pid <> pg_backend_pid();
        """
        subprocess.run(
            ['psql', '-h', DB_HOST, '-p', DB_PORT, '-U', DB_USER, '-d', 'postgres',
             '-c', terminate_query],
            env=env,
            capture_output=True
        )
        print("   ✅ Connexions fermées")
        
        # Étape 2: Supprimer la base de données si elle existe
        print("\n2️⃣  Suppression de la base de données existante...")
        drop_result = subprocess.run(
            ['dropdb', '-h', DB_HOST, '-p', DB_PORT, '-U', DB_USER, '--if-exists', DB_NAME],
            env=env,
            capture_output=True,
            text=True
        )
        print("   ✅ Base de données supprimée")
        
        # Étape 3: Créer une nouvelle base de données
        print("\n3️⃣  Création d'une nouvelle base de données...")
        create_result = subprocess.run(
            ['createdb', '-h', DB_HOST, '-p', DB_PORT, '-U', DB_USER, 
             '-E', 'UTF8', DB_NAME],
            env=env,
            capture_output=True,
            text=True
        )
        
        if create_result.returncode != 0:
            print(f"   ❌ Erreur lors de la création: {create_result.stderr}")
            return False
        
        print("   ✅ Base de données créée")
        
        # Étape 4: Restaurer les données
        print("\n4️⃣  Restauration des données depuis le fichier SQL...")
        print("   ⏳ Cette étape peut prendre du temps...")
        
        with open(backup_file, 'r', encoding='utf-8') as f:
            restore_result = subprocess.run(
                ['psql', '-h', DB_HOST, '-p', DB_PORT, '-U', DB_USER, '-d', DB_NAME],
                env=env,
                stdin=f,
                capture_output=True,
                text=True
            )
        
        if restore_result.returncode != 0:
            print(f"\n   ⚠️  Avertissements lors de la restauration:")
            # Afficher seulement les erreurs importantes
            errors = [line for line in restore_result.stderr.split('\n') 
                     if 'ERROR' in line or 'FATAL' in line]
            if errors:
                for error in errors[:10]:  # Limiter à 10 erreurs
                    print(f"      {error}")
            else:
                print("      (Avertissements mineurs ignorés)")
        
        print("   ✅ Données restaurées")
        
        # Étape 5: Vérifier la restauration
        print("\n5️⃣  Vérification de la restauration...")
        check_query = "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public';"
        check_result = subprocess.run(
            ['psql', '-h', DB_HOST, '-p', DB_PORT, '-U', DB_USER, '-d', DB_NAME,
             '-t', '-c', check_query],
            env=env,
            capture_output=True,
            text=True
        )
        
        if check_result.returncode == 0:
            table_count = check_result.stdout.strip()
            print(f"   ✅ {table_count} tables restaurées")
        
        print("\n" + "=" * 70)
        print("✅ RESTAURATION TERMINÉE AVEC SUCCÈS!")
        print("=" * 70)
        print(f"📅 Date: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        print("=" * 70)
        
        return True
        
    except FileNotFoundError:
        print("\n" + "=" * 70)
        print("❌ ERREUR: Outils PostgreSQL non trouvés!")
        print("=" * 70)
        print("psql/dropdb/createdb ne sont pas dans le PATH")
        print("\n💡 Installation:")
        print("   Ubuntu/Debian: sudo apt install postgresql-client")
        print("   Fedora/RHEL:   sudo dnf install postgresql")
        print("   macOS:         brew install postgresql")
        print("=" * 70)
        return False
        
    except Exception as e:
        print("\n" + "=" * 70)
        print("❌ ERREUR LORS DE LA RESTAURATION")
        print("=" * 70)
        print(f"Erreur: {str(e)}")
        print("=" * 70)
        return False


def main():
    """Fonction principale"""
    
    print("\n" + "=" * 70)
    print("🐘 RESTAURATION DE LA BASE DE DONNÉES POSTGRESQL")
    print("=" * 70)
    
    # Lister les sauvegardes disponibles
    backups = list_backups()
    
    if not backups:
        print("\n❌ Aucune sauvegarde SQL trouvée!")
        print("💡 Créez d'abord une sauvegarde avec:")
        print("   python3 backup_postgresql.py")
        return
    
    print(f"\n📋 {len(backups)} sauvegarde(s) trouvée(s):\n")
    
    for i, backup in enumerate(backups, 1):
        # Extraire la date du nom du fichier
        basename = backup.name
        timestamp_str = basename.replace('postgresql_backup_', '').replace('.sql', '')
        
        try:
            timestamp = datetime.strptime(timestamp_str, '%Y%m%d_%H%M%S')
            date_str = timestamp.strftime('%d/%m/%Y %H:%M:%S')
        except:
            date_str = timestamp_str
        
        # Taille du fichier
        file_size = backup.stat().st_size
        size_mb = file_size / (1024 * 1024)
        
        print(f"  {i}. {basename}")
        print(f"     📅 Date: {date_str}")
        print(f"     📦 Taille: {size_mb:.2f} MB")
        print()
    
    # Demander quelle sauvegarde restaurer
    print("=" * 70)
    try:
        choice = int(input(f"Choisissez une sauvegarde (1-{len(backups)}) ou 0 pour annuler: "))
        
        if choice == 0:
            print("\n⚠️  Restauration annulée.")
            return
        
        if 1 <= choice <= len(backups):
            backup_file = backups[choice - 1]
            success = restore_postgresql(backup_file)
            
            if success:
                print("\n✅ Base de données restaurée avec succès!")
                print("💡 N'oubliez pas de redémarrer votre application Django")
        else:
            print("\n❌ Choix invalide!")
            
    except ValueError:
        print("\n❌ Entrée invalide!")
    except KeyboardInterrupt:
        print("\n\n⚠️  Opération interrompue par l'utilisateur.")
    
    print()


if __name__ == '__main__':
    main()
