#!/usr/bin/env python
"""
Script Django pour vérifier les tokens de notification
"""
import os
import sys
import django

# Configuration Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from notifications.models import DeviceToken
from comptes.models import User

print("🔍 Vérification des tokens de notification")
print("=" * 60)

# Tous les tokens
all_tokens = DeviceToken.objects.all()
print(f"\n📊 Nombre total de tokens : {all_tokens.count()}")

if all_tokens.exists():
    print("\n📱 Liste des tokens :")
    for token in all_tokens:
        status = "✅ Actif" if token.is_active else "❌ Inactif"
        print(f"   {status} - User ID {token.user_id} ({token.user.username})")
        print(f"      Token: {token.token[:50]}...")
        print(f"      Plateforme: {token.platform}")
        print(f"      Créé le: {token.created_at}")
        print()
else:
    print("   ❌ Aucun token enregistré")

# Vérifier pour l'utilisateur ID 12
print("\n" + "=" * 60)
print("🔍 Vérification pour l'utilisateur ID 12")
user_12_tokens = DeviceToken.objects.filter(user_id=12)

if user_12_tokens.exists():
    print(f"   ✅ {user_12_tokens.count()} token(s) trouvé(s)")
    for token in user_12_tokens:
        print(f"      - {token.token[:50]}...")
        print(f"        Actif: {token.is_active}")
else:
    print("   ❌ Aucun token trouvé pour l'utilisateur ID 12")
    print("\n   💡 Solution :")
    print("      1. Se déconnecter de l'app")
    print("      2. Se reconnecter")
    print("      3. Autoriser les notifications quand demandé")
    print("      4. Vérifier les logs de la console")

print("\n" + "=" * 60)
