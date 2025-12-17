#!/bin/bash

# Script de test Firebase Phone Authentication
# Couleurs
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  Test Firebase Phone Authentication       ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════╝${NC}"
echo ""

# Vérifier que Firebase Phone Auth est activé
echo -e "${YELLOW}[1/4] Vérification activation Phone Auth...${NC}"
RESPONSE=$(curl -s -X POST "https://identitytoolkit.googleapis.com/v1/accounts:sendVerificationCode?key=AIzaSyCBRDcA4Tdzj2TPrHFLRDaAHH0eLLsfzXw" \
  -H "Content-Type: application/json" \
  -d '{"phoneNumber": "+237655205136"}')

if echo "$RESPONSE" | grep -q "error"; then
  ERROR_MSG=$(echo "$RESPONSE" | grep -o '"message":"[^"]*"' | cut -d'"' -f4)
  echo -e "${RED}❌ ERREUR: Phone Auth non activé ou numéro invalide${NC}"
  echo -e "${RED}   Message: $ERROR_MSG${NC}"
  echo ""
  echo -e "${YELLOW}➜ SOLUTION:${NC}"
  echo "   1. Allez sur: https://console.firebase.google.com/project/mediasocial-44a69/authentication/providers"
  echo "   2. Activez 'Phone' dans la liste"
  echo "   3. Ajoutez un numéro de test: +237655205136 → code: 123456"
  echo ""
  exit 1
else
  echo -e "${GREEN}✓ Phone Auth activé${NC}"
fi

# Vérifier que le backend tourne
echo -e "${YELLOW}[2/4] Vérification backend Django...${NC}"
BACKEND_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://192.168.1.101:8000/api/v1/auth/register/)
if [ "$BACKEND_RESPONSE" == "405" ] || [ "$BACKEND_RESPONSE" == "200" ]; then
  echo -e "${GREEN}✓ Backend accessible${NC}"
else
  echo -e "${RED}❌ Backend non accessible (HTTP $BACKEND_RESPONSE)${NC}"
  echo ""
  echo -e "${YELLOW}➜ SOLUTION:${NC}"
  echo "   cd backend"
  echo "   python manage.py runserver 0.0.0.0:8000"
  echo ""
  exit 1
fi

# Vérifier Firebase Admin SDK
echo -e "${YELLOW}[3/4] Test vérification token Firebase...${NC}"
# Ce test nécessite un vrai token, on vérifie juste que l'endpoint existe
VERIFY_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://192.168.1.101:8000/api/v1/auth/verify-phone-2fa/ -X POST)
if [ "$VERIFY_RESPONSE" == "400" ]; then
  echo -e "${GREEN}✓ Endpoint verify-phone-2fa opérationnel${NC}"
else
  echo -e "${RED}❌ Endpoint verify-phone-2fa non accessible (HTTP $VERIFY_RESPONSE)${NC}"
  exit 1
fi

# Vérifier que expo-firebase-recaptcha est installé
echo -e "${YELLOW}[4/4] Vérification packages frontend...${NC}"
cd frontend
if grep -q "expo-firebase-recaptcha" package.json; then
  echo -e "${GREEN}✓ expo-firebase-recaptcha installé${NC}"
else
  echo -e "${RED}❌ expo-firebase-recaptcha manquant${NC}"
  echo ""
  echo -e "${YELLOW}➜ SOLUTION:${NC}"
  echo "   npm install expo-firebase-recaptcha"
  echo ""
  exit 1
fi

echo ""
echo -e "${GREEN}╔════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║  ✓ Tous les tests passent !               ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${BLUE}📱 PROCHAINES ÉTAPES:${NC}"
echo ""
echo -e "${YELLOW}1. Activer Phone Auth dans Firebase Console (si pas fait):${NC}"
echo "   https://console.firebase.google.com/project/mediasocial-44a69/authentication/providers"
echo ""
echo -e "${YELLOW}2. Ajouter un numéro de test (recommandé):${NC}"
echo "   - Numéro: +237655205136"
echo "   - Code: 123456"
echo ""
echo -e "${YELLOW}3. Recharger l'application React Native:${NC}"
echo "   - Secouez le téléphone → 'Reload'"
echo "   - OU dans le terminal Expo: appuyez sur 'r'"
echo "   - OU: npx expo start --clear"
echo ""
echo -e "${YELLOW}4. Tester l'inscription:${NC}"
echo "   - Ouvrir l'app"
echo "   - Aller à 'Inscription'"
echo "   - Remplir le formulaire"
echo "   - Entrer votre numéro (ou +237655205136 pour test)"
echo "   - Cliquer 'S'inscrire'"
echo "   - Entrer le code SMS (ou 123456 pour test)"
echo "   - ✅ Compte créé avec phone_verified=true"
echo ""
echo -e "${GREEN}🎉 Configuration terminée !${NC}"
