#!/usr/bin/env python3
"""
Script de sauvegarde PostgreSQL au format SQL
Exporte toute la base de données dans un fichier .sql
"""
import os
import sys
import subprocess
from datetime import datetime
from pathlib import Path

# Configuration depuis .env
from decouple import config

DB_NAME = config('DB_NAME', default='prestation_service')
DB_USER = config('DB_USER', default='postgres')
DB_PASSWORD = config('DB_PASSWORD', default='postgres')
DB_HOST = config('DB_HOST', default='localhost')
DB_PORT = config('DB_PORT', default='5432')


def backup_postgresql():
    """Sauvegarde complète de PostgreSQL au format SQL"""
    
    # Créer le dossier de sauvegarde
    script_dir = Path(__file__).parent
    backup_dir = script_dir / 'backups'
    backup_dir.mkdir(exist_ok=True)
    
    # Nom du fichier avec horodatage
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = backup_dir / f'postgresql_backup_{timestamp}.sql'
    
    print("=" * 70)
    print("🐘 SAUVEGARDE POSTGRESQL - FORMAT SQL")
    print("=" * 70)
    print(f"📁 Dossier     : {backup_dir}")
    print(f"📄 Fichier     : {backup_file.name}")
    print(f"🗄️  Base       : {DB_NAME}")
    print(f"👤 Utilisateur : {DB_USER}")
    print(f"🌐 Hôte        : {DB_HOST}:{DB_PORT}")
    print("-" * 70)
    
    # Définir la variable d'environnement pour le mot de passe
    env = os.environ.copy()
    env['PGPASSWORD'] = DB_PASSWORD
    
    print("💾 Sauvegarde en cours...")
    print("⏳ Veuillez patienter...\n")
    
    try:
        # Commande pg_dump pour exporter la base de données
        command = [
            'pg_dump',
            '-h', DB_HOST,
            '-p', DB_PORT,
            '-U', DB_USER,
            '-d', DB_NAME,
            '--clean',              # Ajouter DROP avant CREATE
            '--if-exists',          # Ajouter IF EXISTS aux DROP
            '--create',             # Inclure CREATE DATABASE
            '--format=plain',       # Format SQL lisible
            '--encoding=UTF8',      # Encodage UTF-8
            '--no-owner',           # Ne pas inclure les propriétaires
            '--no-privileges',      # Ne pas inclure les privilèges
            '-f', str(backup_file)  # Fichier de sortie
        ]
        
        # Exécuter la commande
        result = subprocess.run(
            command,
            env=env,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            # Obtenir la taille du fichier
            file_size = backup_file.stat().st_size
            size_mb = file_size / (1024 * 1024)
            
            # Compter les lignes
            with open(backup_file, 'r', encoding='utf-8') as f:
                line_count = sum(1 for _ in f)
            
            print("=" * 70)
            print("✅ SAUVEGARDE TERMINÉE AVEC SUCCÈS!")
            print("=" * 70)
            print(f"📄 Fichier créé : {backup_file}")
            print(f"📦 Taille       : {size_mb:.2f} MB ({file_size:,} bytes)")
            print(f"📝 Lignes       : {line_count:,}")
            print(f"📅 Date         : {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
            print("=" * 70)
            print("\n💡 RESTAURATION:")
            print(f"   psql -h {DB_HOST} -U {DB_USER} -d {DB_NAME} < {backup_file}")
            print("\n💡 OU utilisez le script de restauration:")
            print(f"   python3 restore_postgresql.py")
            print("=" * 70)
            
            return backup_file
        else:
            print("=" * 70)
            print("❌ ERREUR LORS DE LA SAUVEGARDE")
            print("=" * 70)
            print(f"Code de retour: {result.returncode}")
            if result.stderr:
                print(f"Erreur: {result.stderr}")
            print("=" * 70)
            
            # Supprimer le fichier partiel si créé
            if backup_file.exists():
                backup_file.unlink()
            
            return None
            
    except FileNotFoundError:
        print("=" * 70)
        print("❌ ERREUR: pg_dump non trouvé!")
        print("=" * 70)
        print("PostgreSQL n'est pas installé ou pg_dump n'est pas dans le PATH")
        print("\n💡 Installation:")
        print("   Ubuntu/Debian: sudo apt install postgresql-client")
        print("   Fedora/RHEL:   sudo dnf install postgresql")
        print("   macOS:         brew install postgresql")
        print("=" * 70)
        return None
        
    except Exception as e:
        print("=" * 70)
        print("❌ ERREUR INATTENDUE")
        print("=" * 70)
        print(f"Erreur: {str(e)}")
        print("=" * 70)
        return None


def get_database_info():
    """Obtenir les informations sur la base de données"""
    
    env = os.environ.copy()
    env['PGPASSWORD'] = DB_PASSWORD
    
    print("\n" + "=" * 70)
    print("📊 INFORMATIONS SUR LA BASE DE DONNÉES")
    print("=" * 70)
    
    try:
        # Obtenir la taille de la base de données
        query = f"SELECT pg_size_pretty(pg_database_size('{DB_NAME}'));"
        result = subprocess.run(
            ['psql', '-h', DB_HOST, '-p', DB_PORT, '-U', DB_USER, '-d', DB_NAME, 
             '-t', '-c', query],
            env=env,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            db_size = result.stdout.strip()
            print(f"💾 Taille de la base : {db_size}")
        
        # Obtenir le nombre de tables
        query = "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public';"
        result = subprocess.run(
            ['psql', '-h', DB_HOST, '-p', DB_PORT, '-U', DB_USER, '-d', DB_NAME,
             '-t', '-c', query],
            env=env,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            table_count = result.stdout.strip()
            print(f"📋 Nombre de tables : {table_count}")
        
        # Lister les tables avec leur nombre de lignes
        query = """
        SELECT schemaname, tablename, 
               pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
        FROM pg_tables 
        WHERE schemaname = 'public' 
        ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
        """
        result = subprocess.run(
            ['psql', '-h', DB_HOST, '-p', DB_PORT, '-U', DB_USER, '-d', DB_NAME,
             '-c', query],
            env=env,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print("\n📊 TABLES ET TAILLES:")
            print(result.stdout)
        
        print("=" * 70)
        
    except Exception as e:
        print(f"⚠️  Impossible d'obtenir les informations: {str(e)}")
        print("=" * 70)


def main():
    """Fonction principale"""
    
    print("\n" + "=" * 70)
    print("🐘 GESTIONNAIRE DE SAUVEGARDE POSTGRESQL")
    print("=" * 70)
    
    # Afficher les informations
    get_database_info()
    
    # Demander confirmation
    print("\n" + "=" * 70)
    response = input("Voulez-vous créer une sauvegarde SQL maintenant? (o/n): ")
    
    if response.lower() in ['o', 'oui', 'y', 'yes']:
        backup_file = backup_postgresql()
        
        if backup_file:
            print("\n✅ Sauvegarde créée avec succès!")
    else:
        print("\n⚠️  Sauvegarde annulée.")
    
    print()


if __name__ == '__main__':
    main()
