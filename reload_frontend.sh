#!/bin/bash

# 🔄 Script de rechargement React Native / Expo
# Utilisation: ./reload_frontend.sh

echo "🔄 Rechargement de l'application React Native..."
echo ""

# Naviguer vers le dossier frontend
cd "$(dirname "$0")/frontend" || exit

echo "📁 Dossier actuel: $(pwd)"
echo ""

# Arrêter les processus Metro Bundler existants
echo "🛑 Arrêt des processus Metro Bundler..."
pkill -f "metro" 2>/dev/null || true
pkill -f "expo start" 2>/dev/null || true
sleep 2

# Option 1: Reload simple (rapide)
if [ "$1" = "quick" ] || [ "$1" = "q" ]; then
    echo "⚡ Reload rapide (sans effacer le cache)..."
    npx expo start
    exit 0
fi

# Option 2: Reload avec clear cache Metro (recommandé)
if [ "$1" = "clear" ] || [ "$1" = "c" ] || [ -z "$1" ]; then
    echo "🧹 Nettoyage du cache Metro..."
    npx expo start --clear
    exit 0
fi

# Option 3: Reload complet avec suppression des caches
if [ "$1" = "full" ] || [ "$1" = "f" ]; then
    echo "🗑️  Suppression de tous les caches..."
    
    # Supprimer les caches Expo
    rm -rf .expo
    rm -rf .expo-shared
    echo "   ✅ Cache .expo supprimé"
    
    # Supprimer le cache Metro
    rm -rf node_modules/.cache
    echo "   ✅ Cache Metro supprimé"
    
    # Supprimer le cache watchman (si installé)
    if command -v watchman &> /dev/null; then
        watchman watch-del-all 2>/dev/null || true
        echo "   ✅ Cache Watchman supprimé"
    fi
    
    echo ""
    echo "🚀 Redémarrage avec cache clean..."
    npx expo start --clear
    exit 0
fi

# Option 4: Réinstallation complète
if [ "$1" = "reinstall" ] || [ "$1" = "r" ]; then
    echo "⚠️  RÉINSTALLATION COMPLÈTE (cela peut prendre du temps)..."
    read -p "Êtes-vous sûr ? (o/N) " -n 1 -r
    echo ""
    
    if [[ $REPLY =~ ^[Oo]$ ]]; then
        echo "🗑️  Suppression de node_modules..."
        rm -rf node_modules
        rm -rf .expo
        rm -rf .expo-shared
        rm -rf package-lock.json
        
        echo "📦 Réinstallation des dépendances..."
        npm install
        
        echo "🚀 Démarrage avec cache clean..."
        npx expo start --clear
    else
        echo "❌ Annulé"
        exit 1
    fi
    exit 0
fi

# Aide
echo "❌ Option invalide: $1"
echo ""
echo "Usage: ./reload_frontend.sh [option]"
echo ""
echo "Options:"
echo "  (vide) ou clear, c    Reload avec clear cache (RECOMMANDÉ)"
echo "  quick, q              Reload rapide sans clear cache"
echo "  full, f               Reload complet avec suppression de tous les caches"
echo "  reinstall, r          Réinstallation complète (node_modules)"
echo ""
echo "Exemples:"
echo "  ./reload_frontend.sh          # Reload avec clear cache"
echo "  ./reload_frontend.sh quick    # Reload rapide"
echo "  ./reload_frontend.sh full     # Nettoyage complet"
echo "  ./reload_frontend.sh reinstall # Réinstaller tout"
