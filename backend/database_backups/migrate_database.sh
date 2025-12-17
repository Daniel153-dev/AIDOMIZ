#!/bin/bash
# Script de Migration de Base de Données PostgreSQL
# Prestation Service - Mandjelet
# Date: 29 octobre 2025

set -e  # Arrêter en cas d'erreur

# Couleurs pour l'affichage
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration source
SOURCE_HOST="localhost"
SOURCE_PORT="5432"
SOURCE_USER="postgres"
SOURCE_PASSWORD="postgres"
SOURCE_DB="prestation_service"

# Fonction d'affichage
print_header() {
    echo -e "\n${BLUE}═══════════════════════════════════════════════════════════${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}═══════════════════════════════════════════════════════════${NC}\n"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Menu principal
show_menu() {
    clear
    print_header "MIGRATION BASE DE DONNÉES - PRESTATION SERVICE"
    
    echo "1. 📦 Créer un backup complet (structure + données)"
    echo "2. 🏗️  Créer un backup de structure uniquement"
    echo "3. 📊 Créer un backup de données uniquement"
    echo "4. 🔄 Restaurer un backup dans une nouvelle base locale"
    echo "5. 🌐 Migrer vers un serveur distant"
    echo "6. ☁️  Migrer vers Heroku"
    echo "7. 🔍 Vérifier l'intégrité d'une base"
    echo "8. 📋 Lister tous les backups"
    echo "9. 🗑️  Nettoyer les anciens backups"
    echo "0. 🚪 Quitter"
    echo ""
    read -p "Choisir une option [0-9]: " choice
    
    case $choice in
        1) create_full_backup ;;
        2) create_schema_backup ;;
        3) create_data_backup ;;
        4) restore_local ;;
        5) migrate_remote ;;
        6) migrate_heroku ;;
        7) verify_database ;;
        8) list_backups ;;
        9) cleanup_backups ;;
        0) exit 0 ;;
        *) print_error "Option invalide" && sleep 2 && show_menu ;;
    esac
}

# 1. Backup complet
create_full_backup() {
    print_header "BACKUP COMPLET"
    
    DATE=$(date +%Y%m%d_%H%M%S)
    BACKUP_FILE="prestation_service_full_backup_$DATE.sql"
    
    print_info "Création du backup : $BACKUP_FILE"
    
    export PGPASSWORD=$SOURCE_PASSWORD
    pg_dump -h $SOURCE_HOST -p $SOURCE_PORT -U $SOURCE_USER -d $SOURCE_DB \
            -F p -f "$BACKUP_FILE"
    
    if [ $? -eq 0 ]; then
        FILE_SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
        print_success "Backup créé avec succès ! Taille: $FILE_SIZE"
        print_info "Fichier: $BACKUP_FILE"
    else
        print_error "Échec de la création du backup"
    fi
    
    unset PGPASSWORD
    read -p "Appuyer sur ENTER pour continuer..."
    show_menu
}

# 2. Backup structure
create_schema_backup() {
    print_header "BACKUP STRUCTURE UNIQUEMENT"
    
    DATE=$(date +%Y%m%d_%H%M%S)
    BACKUP_FILE="prestation_service_schema_$DATE.sql"
    
    print_info "Création du backup de structure..."
    
    export PGPASSWORD=$SOURCE_PASSWORD
    pg_dump -h $SOURCE_HOST -p $SOURCE_PORT -U $SOURCE_USER -d $SOURCE_DB \
            -s -F p -f "$BACKUP_FILE"
    
    if [ $? -eq 0 ]; then
        FILE_SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
        print_success "Backup de structure créé ! Taille: $FILE_SIZE"
    else
        print_error "Échec de la création du backup"
    fi
    
    unset PGPASSWORD
    read -p "Appuyer sur ENTER pour continuer..."
    show_menu
}

# 3. Backup données
create_data_backup() {
    print_header "BACKUP DONNÉES UNIQUEMENT"
    
    DATE=$(date +%Y%m%d_%H%M%S)
    BACKUP_FILE="prestation_service_data_$DATE.sql"
    
    print_info "Création du backup de données..."
    
    export PGPASSWORD=$SOURCE_PASSWORD
    pg_dump -h $SOURCE_HOST -p $SOURCE_PORT -U $SOURCE_USER -d $SOURCE_DB \
            -a -F p -f "$BACKUP_FILE"
    
    if [ $? -eq 0 ]; then
        FILE_SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
        print_success "Backup de données créé ! Taille: $FILE_SIZE"
    else
        print_error "Échec de la création du backup"
    fi
    
    unset PGPASSWORD
    read -p "Appuyer sur ENTER pour continuer..."
    show_menu
}

# 4. Restauration locale
restore_local() {
    print_header "RESTAURER BACKUP EN LOCAL"
    
    # Lister les backups
    echo "Backups disponibles :"
    echo ""
    ls -lh *.sql 2>/dev/null | awk '{print NR". "$9" ("$5")"}'
    echo ""
    
    read -p "Nom du fichier backup: " backup_file
    
    if [ ! -f "$backup_file" ]; then
        print_error "Fichier non trouvé: $backup_file"
        read -p "Appuyer sur ENTER pour continuer..."
        show_menu
        return
    fi
    
    read -p "Nom de la nouvelle base de données: " new_db_name
    
    print_warning "Cette opération va créer une nouvelle base: $new_db_name"
    read -p "Continuer ? (y/N): " confirm
    
    if [[ ! $confirm =~ ^[Yy]$ ]]; then
        print_info "Opération annulée"
        read -p "Appuyer sur ENTER pour continuer..."
        show_menu
        return
    fi
    
    export PGPASSWORD=$SOURCE_PASSWORD
    
    # Créer la base
    print_info "Création de la base $new_db_name..."
    psql -h $SOURCE_HOST -p $SOURCE_PORT -U $SOURCE_USER -c "CREATE DATABASE $new_db_name;"
    
    # Restaurer le backup
    print_info "Restauration du backup..."
    psql -h $SOURCE_HOST -p $SOURCE_PORT -U $SOURCE_USER -d $new_db_name -f "$backup_file"
    
    if [ $? -eq 0 ]; then
        print_success "Base restaurée avec succès !"
        print_info "Nouvelle base: $new_db_name"
    else
        print_error "Échec de la restauration"
    fi
    
    unset PGPASSWORD
    read -p "Appuyer sur ENTER pour continuer..."
    show_menu
}

# 5. Migration vers serveur distant
migrate_remote() {
    print_header "MIGRATION VERS SERVEUR DISTANT"
    
    # Lister les backups
    echo "Backups disponibles :"
    echo ""
    ls -lh *.sql 2>/dev/null | awk '{print NR". "$9" ("$5")"}'
    echo ""
    
    read -p "Nom du fichier backup: " backup_file
    
    if [ ! -f "$backup_file" ]; then
        print_error "Fichier non trouvé: $backup_file"
        read -p "Appuyer sur ENTER pour continuer..."
        show_menu
        return
    fi
    
    echo ""
    print_info "Configuration du serveur distant"
    read -p "Host (IP ou domaine): " remote_host
    read -p "Port [5432]: " remote_port
    remote_port=${remote_port:-5432}
    read -p "Utilisateur: " remote_user
    read -sp "Mot de passe: " remote_password
    echo ""
    read -p "Nom de la base: " remote_db
    
    print_warning "Restauration sur $remote_host:$remote_port/$remote_db"
    read -p "Continuer ? (y/N): " confirm
    
    if [[ ! $confirm =~ ^[Yy]$ ]]; then
        print_info "Opération annulée"
        read -p "Appuyer sur ENTER pour continuer..."
        show_menu
        return
    fi
    
    export PGPASSWORD=$remote_password
    
    print_info "Restauration en cours..."
    psql -h $remote_host -p $remote_port -U $remote_user -d $remote_db -f "$backup_file"
    
    if [ $? -eq 0 ]; then
        print_success "Migration réussie !"
    else
        print_error "Échec de la migration"
    fi
    
    unset PGPASSWORD
    read -p "Appuyer sur ENTER pour continuer..."
    show_menu
}

# 6. Migration Heroku
migrate_heroku() {
    print_header "MIGRATION VERS HEROKU"
    
    if ! command -v heroku &> /dev/null; then
        print_error "Heroku CLI n'est pas installé"
        print_info "Installation: curl https://cli-assets.heroku.com/install.sh | sh"
        read -p "Appuyer sur ENTER pour continuer..."
        show_menu
        return
    fi
    
    # Lister les backups
    echo "Backups disponibles :"
    echo ""
    ls -lh *.sql 2>/dev/null | awk '{print NR". "$9" ("$5")"}'
    echo ""
    
    read -p "Nom du fichier backup: " backup_file
    
    if [ ! -f "$backup_file" ]; then
        print_error "Fichier non trouvé: $backup_file"
        read -p "Appuyer sur ENTER pour continuer..."
        show_menu
        return
    fi
    
    read -p "Nom de l'application Heroku: " heroku_app
    
    print_info "Restauration sur Heroku..."
    heroku pg:psql -a $heroku_app < "$backup_file"
    
    if [ $? -eq 0 ]; then
        print_success "Migration Heroku réussie !"
    else
        print_error "Échec de la migration Heroku"
    fi
    
    read -p "Appuyer sur ENTER pour continuer..."
    show_menu
}

# 7. Vérifier la base
verify_database() {
    print_header "VÉRIFICATION DE LA BASE DE DONNÉES"
    
    read -p "Nom de la base à vérifier [$SOURCE_DB]: " db_name
    db_name=${db_name:-$SOURCE_DB}
    
    export PGPASSWORD=$SOURCE_PASSWORD
    
    print_info "Vérification de: $db_name"
    echo ""
    
    # Nombre de tables
    echo "📊 Nombre de tables:"
    psql -h $SOURCE_HOST -p $SOURCE_PORT -U $SOURCE_USER -d $db_name -t -c \
        "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public';"
    
    echo ""
    echo "📋 Tables et nombre d'enregistrements:"
    psql -h $SOURCE_HOST -p $SOURCE_PORT -U $SOURCE_USER -d $db_name -c \
        "SELECT schemaname, tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename;"
    
    echo ""
    echo "💾 Taille de la base:"
    psql -h $SOURCE_HOST -p $SOURCE_PORT -U $SOURCE_USER -d $db_name -c \
        "SELECT pg_size_pretty(pg_database_size('$db_name'));"
    
    unset PGPASSWORD
    read -p "Appuyer sur ENTER pour continuer..."
    show_menu
}

# 8. Lister les backups
list_backups() {
    print_header "LISTE DES BACKUPS"
    
    if ls *.sql 1> /dev/null 2>&1; then
        echo "Backups disponibles:"
        echo ""
        ls -lht *.sql | awk '{print $9" - "$5" - "$6" "$7" "$8}'
        echo ""
        
        TOTAL_SIZE=$(du -ch *.sql | grep total | cut -f1)
        print_info "Taille totale: $TOTAL_SIZE"
    else
        print_warning "Aucun backup trouvé dans ce répertoire"
    fi
    
    read -p "Appuyer sur ENTER pour continuer..."
    show_menu
}

# 9. Nettoyer les backups
cleanup_backups() {
    print_header "NETTOYAGE DES BACKUPS"
    
    if ! ls *.sql 1> /dev/null 2>&1; then
        print_warning "Aucun backup à nettoyer"
        read -p "Appuyer sur ENTER pour continuer..."
        show_menu
        return
    fi
    
    BACKUP_COUNT=$(ls -1 *.sql 2>/dev/null | wc -l)
    print_info "Nombre de backups: $BACKUP_COUNT"
    
    read -p "Garder les N derniers backups [7]: " keep_count
    keep_count=${keep_count:-7}
    
    if [ $BACKUP_COUNT -le $keep_count ]; then
        print_info "Pas assez de backups pour nettoyer (minimum: $keep_count)"
        read -p "Appuyer sur ENTER pour continuer..."
        show_menu
        return
    fi
    
    DELETE_COUNT=$((BACKUP_COUNT - keep_count))
    
    print_warning "Cela va supprimer $DELETE_COUNT ancien(s) backup(s)"
    read -p "Continuer ? (y/N): " confirm
    
    if [[ $confirm =~ ^[Yy]$ ]]; then
        ls -t *.sql | tail -n +$((keep_count + 1)) | xargs rm -f
        print_success "$DELETE_COUNT backup(s) supprimé(s)"
    else
        print_info "Opération annulée"
    fi
    
    read -p "Appuyer sur ENTER pour continuer..."
    show_menu
}

# Point d'entrée
main() {
    # Vérifier que PostgreSQL est installé
    if ! command -v psql &> /dev/null; then
        print_error "PostgreSQL n'est pas installé ou pas dans le PATH"
        exit 1
    fi
    
    # Vérifier que pg_dump est disponible
    if ! command -v pg_dump &> /dev/null; then
        print_error "pg_dump n'est pas disponible"
        exit 1
    fi
    
    show_menu
}

# Démarrer le script
main
