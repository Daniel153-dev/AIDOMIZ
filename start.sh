#!/bin/bash

# Script de démarrage pour l'application de services à domicile

echo "🚀 Démarrage de l'application de services à domicile"
echo "================================================"

# Vérifier si nous sommes dans le bon répertoire
if [ ! -d "backend" ] || [ ! -d "mobile" ]; then
    echo "❌ Erreur: Ce script doit être exécuté depuis la racine du projet"
    exit 1
fi

# Fonction pour vérifier si un service est en cours d'exécution
check_service() {
    if pgrep -f "$1" > /dev/null; then
        echo "✅ $2 est en cours d'exécution"
        return 0
    else
        echo "❌ $2 n'est pas en cours d'exécution"
        return 1
    fi
}

# Vérifier PostgreSQL
echo "🔍 Vérification des services..."
check_service "postgres" "PostgreSQL"
POSTGRES_RUNNING=$?

# Démarrer le backend Django
echo ""
echo "🐍 Démarrage du backend Django..."
cd backend

# Vérifier si l'environnement virtuel existe
if [ ! -d "venv" ]; then
    echo "📦 Création de l'environnement virtuel..."
    python3 -m venv venv
fi

# Activer l'environnement virtuel
source venv/bin/activate

# Installer les dépendances si nécessaire
if [ ! -f ".deps_installed" ]; then
    echo "📥 Installation des dépendances Python..."
    pip install -r requirements.txt
    touch .deps_installed
fi

# Créer le fichier .env s'il n'existe pas
if [ ! -f ".env" ]; then
    echo "⚙️  Création du fichier .env..."
    cp .env.example .env
    echo "📝 Veuillez éditer le fichier backend/.env avec vos paramètres de base de données"
fi

# Appliquer les migrations
echo "🗄️  Application des migrations..."
python manage.py makemigrations
python manage.py migrate

# Démarrer le serveur Django en arrière-plan
echo "🚀 Démarrage du serveur Django sur http://localhost:8000"
python manage.py runserver > ../logs/django.log 2>&1 &
DJANGO_PID=$!

cd ..

# Démarrer l'application mobile
echo ""
echo "📱 Démarrage de l'application mobile..."
cd mobile

# Installer les dépendances si nécessaire
if [ ! -d "node_modules" ]; then
    echo "📥 Installation des dépendances Node.js..."
    npm install
fi

# Créer le répertoire logs s'il n'existe pas
mkdir -p ../logs

echo "🚀 Démarrage d'Expo sur http://localhost:19006"
echo ""
echo "Options disponibles :"
echo "  - Appuyez sur 'w' pour ouvrir dans le navigateur"
echo "  - Appuyez sur 'a' pour ouvrir sur Android"
echo "  - Appuyez sur 'i' pour ouvrir sur iOS"
echo "  - Scannez le QR code avec Expo Go sur votre téléphone"
echo ""

# Démarrer Expo
npx expo start

# Nettoyer à la sortie
echo ""
echo "🛑 Arrêt des services..."
kill $DJANGO_PID 2>/dev/null
echo "✅ Services arrêtés"