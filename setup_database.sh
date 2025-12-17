#!/bin/bash

# ============================================
# Script d'installation de la base de données
# Système de Réservation de Services
# ============================================

echo "=========================================="
echo "Installation de la base de données PostgreSQL"
echo "=========================================="
echo ""

# Charger les variables d'environnement depuis .env
if [ -f backend/.env ]; then
    source backend/.env
    echo "✓ Fichier .env chargé"
else
    echo "✗ Fichier .env non trouvé dans backend/"
    echo "Utilisation des valeurs par défaut..."
    DB_NAME="prestation_service"
    DB_USER="postgres"
    DB_PASSWORD="postgres"
    DB_HOST="localhost"
    DB_PORT="5432"
fi

echo ""
echo "Configuration de la base de données:"
echo "  - Nom: $DB_NAME"
echo "  - Utilisateur: $DB_USER"
echo "  - Hôte: $DB_HOST"
echo "  - Port: $DB_PORT"
echo ""

# Vérifier si PostgreSQL est installé
if ! command -v psql &> /dev/null; then
    echo "✗ PostgreSQL n'est pas installé sur ce système"
    echo "  Installez PostgreSQL avec:"
    echo "  - Ubuntu/Debian: sudo apt-get install postgresql postgresql-contrib"
    echo "  - MacOS: brew install postgresql"
    echo "  - Arch: sudo pacman -S postgresql"
    exit 1
fi

echo "✓ PostgreSQL est installé"
echo ""

# Vérifier si le service PostgreSQL est en cours d'exécution
if ! pg_isready -h $DB_HOST -p $DB_PORT &> /dev/null; then
    echo "✗ Le service PostgreSQL n'est pas en cours d'exécution"
    echo "  Démarrez PostgreSQL avec:"
    echo "  - Ubuntu/Debian: sudo systemctl start postgresql"
    echo "  - MacOS: brew services start postgresql"
    echo "  - Arch: sudo systemctl start postgresql"
    exit 1
fi

echo "✓ PostgreSQL est en cours d'exécution"
echo ""

# Demander confirmation avant de continuer
read -p "Voulez-vous continuer avec l'installation? (o/n) " -n 1 -r
echo ""
if [[ ! $REPLY =~ ^[Oo]$ ]]; then
    echo "Installation annulée."
    exit 0
fi

echo ""
echo "=========================================="
echo "Création de la base de données..."
echo "=========================================="
echo ""

# Exécuter le script SQL
export PGPASSWORD=$DB_PASSWORD
psql -h $DB_HOST -p $DB_PORT -U $DB_USER -f database_schema.sql

if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "✓ Base de données créée avec succès!"
    echo "=========================================="
    echo ""
    echo "Prochaines étapes:"
    echo "  1. Vérifier le fichier backend/.env"
    echo "  2. Installer les dépendances Python: cd backend && pip install -r requirements.txt"
    echo "  3. Exécuter les migrations Django: cd backend && python manage.py migrate"
    echo "  4. Créer un superutilisateur: cd backend && python manage.py createsuperuser"
    echo "  5. Lancer le serveur: cd backend && python manage.py runserver"
    echo ""
else
    echo ""
    echo "=========================================="
    echo "✗ Erreur lors de la création de la base de données"
    echo "=========================================="
    echo ""
    echo "Vérifiez:"
    echo "  - Les identifiants de connexion dans backend/.env"
    echo "  - Les permissions de l'utilisateur PostgreSQL"
    echo "  - Les logs d'erreur ci-dessus"
    echo ""
    exit 1
fi
