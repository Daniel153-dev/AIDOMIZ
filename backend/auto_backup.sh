#!/bin/bash
# Script de sauvegarde automatique de la base de données
# Utilise le script Python pour créer une sauvegarde

echo "🔄 Sauvegarde automatique de la base de données..."
cd "$(dirname "$0")"

# Activer l'environnement virtuel si il existe
if [ -d "venv" ]; then
    source venv/bin/activate
elif [ -d "../venv" ]; then
    source ../venv/bin/activate
fi

# Exécuter le script de sauvegarde
python3 backup_database.py

echo "✅ Script terminé!"
