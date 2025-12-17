#!/bin/bash

# Script pour obtenir l'adresse IP WiFi actuelle
# Usage: ./get_wifi_ip.sh

echo "🔍 Recherche de l'adresse IP WiFi..."
echo ""

# Obtenir l'IP WiFi (exclure localhost et autres interfaces)
WIFI_IP=$(ip addr show | grep "inet " | grep -v "127.0.0.1" | grep "wlp" | awk '{print $2}' | cut -d/ -f1 | head -n1)

if [ -z "$WIFI_IP" ]; then
    echo "❌ Aucune adresse IP WiFi trouvée"
    echo ""
    echo "Toutes les interfaces réseau :"
    ip addr show | grep "inet "
else
    echo "✅ Adresse IP WiFi trouvée : $WIFI_IP"
    echo ""
    echo "📝 Mettez à jour les fichiers suivants :"
    echo ""
    echo "1. Frontend (constants/api.ts) :"
    echo "   export const API_BASE_URL = 'http://$WIFI_IP:8000/api/v1';"
    echo ""
    echo "2. Backend (.env) :"
    echo "   ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0,$WIFI_IP"
    echo ""
    echo "3. Backend (config/settings.py) :"
    echo "   ALLOWED_HOSTS = [..., '$WIFI_IP']"
    echo ""
    echo "4. Redémarrer le serveur Django :"
    echo "   python3 manage.py runserver 0.0.0.0:8000"
    echo ""
    echo "5. Dans votre application mobile, l'API sera accessible à :"
    echo "   http://$WIFI_IP:8000"
fi
