#!/bin/bash

# 🚀 Script de Démarrage Rapide - Mandjelèt
# Design Moderne avec Navigation Bleue (#00BFFF)

echo "🎨 Mandjelèt - Design Moderne"
echo "================================"
echo ""

# Couleurs pour le terminal
BLUE='\033[0;36m'
GREEN='\033[0;32m'
NC='\033[0m' # No Color

# Vérifier si nous sommes dans le bon répertoire
if [ ! -d "frontend" ]; then
    echo "❌ Erreur: Veuillez exécuter ce script depuis le dossier prestation_service"
    exit 1
fi

echo "${BLUE}📦 Installation des dépendances...${NC}"
cd frontend
npm install

echo ""
echo "${BLUE}🎯 Choix du mode de lancement:${NC}"
echo "1) 📱 Mode Mobile (Expo Go)"
echo "2) 🌐 Mode Web (Navigateur)"
echo "3) 📱🌐 Les deux en même temps"
echo ""
read -p "Votre choix (1-3): " choice

case $choice in
    1)
        echo ""
        echo "${GREEN}🚀 Lancement du mode Mobile...${NC}"
        echo "📱 Scannez le QR code avec Expo Go"
        echo ""
        npx expo start
        ;;
    2)
        echo ""
        echo "${GREEN}🌐 Lancement du mode Web...${NC}"
        echo "🔗 Ouverture automatique dans le navigateur"
        echo ""
        npx expo start --web
        ;;
    3)
        echo ""
        echo "${GREEN}🚀 Lancement des deux modes...${NC}"
        echo "📱 Mobile : Scannez le QR code"
        echo "🌐 Web : http://localhost:19006"
        echo ""
        npx expo start
        ;;
    *)
        echo "❌ Choix invalide"
        exit 1
        ;;
esac

echo ""
echo "${GREEN}✅ Application lancée avec succès !${NC}"
echo ""
echo "🎨 Design Features:"
echo "  - Navigation moderne sans labels"
echo "  - Thème sombre élégant (#1C1C1C)"
echo "  - Accent bleu vif (#00BFFF)"
echo "  - Icônes Ionicons (26px)"
echo "  - Hauteur navigation : 90px"
echo ""
echo "📱 Écrans disponibles:"
echo "  🏠 Accueil - Découvrez les services"
echo "  🔍 Recherche - Trouvez ce qu'il vous faut"
echo "  📅 Réservations - Gérez vos rendez-vous"
echo "  💬 Messages - Communiquez avec les prestataires"
echo "  👤 Profil - Votre compte"
echo ""
