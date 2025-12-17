# 📦 Gestionnaire de Base de Données Django

Scripts Python pour gérer la sauvegarde et la restauration complète de votre base de données Django.

## 📋 Scripts disponibles

### 1. `backup_database.py` - Sauvegarde complète
Crée une sauvegarde JSON de toutes les tables et données de la base de données.

### 2. `restore_database.py` - Restauration
Restaure la base de données depuis un fichier de sauvegarde.

### 3. `auto_backup.sh` - Sauvegarde automatique
Script bash pour automatiser les sauvegardes (peut être ajouté à un cron job).

---

## 🚀 Utilisation

### Créer une sauvegarde

```bash
cd backend
python3 backup_database.py
```

**Ce que fait le script :**
- ✅ Liste tous les modèles de la base de données
- ✅ Affiche les statistiques (nombre d'enregistrements par table)
- ✅ Crée un fichier JSON avec toutes les données
- ✅ Sauvegarde dans le dossier `backups/` avec horodatage

**Exemple de sortie :**
```
📊 STATISTIQUES DE LA BASE DE DONNÉES
📦 comptes
  • User                          150 enregistrements
  • TOTAL                         150 enregistrements

📦 payments
  • Payment                        45 enregistrements
  • Balance                        30 enregistrements
  • Payout                         12 enregistrements
  • TOTAL                          87 enregistrements

🎯 TOTAL GLOBAL: 237 enregistrements
```

**Fichier créé :**
```
backups/database_backup_20251202_143025.json
```

---

### Restaurer une sauvegarde

```bash
cd backend
python3 restore_database.py
```

**Ce que fait le script :**
- ✅ Liste toutes les sauvegardes disponibles
- ✅ Affiche la date et la taille de chaque sauvegarde
- ✅ Permet de choisir quelle sauvegarde restaurer
- ✅ Vide la base actuelle
- ✅ Restaure toutes les données

**⚠️ ATTENTION :** Cette opération est irréversible et supprime toutes les données actuelles !

---

### Sauvegarde automatique (cron)

Pour automatiser les sauvegardes quotidiennes :

```bash
# Éditer le crontab
crontab -e

# Ajouter cette ligne pour une sauvegarde tous les jours à 2h du matin
0 2 * * * /chemin/vers/backend/auto_backup.sh >> /var/log/db_backup.log 2>&1
```

Ou sauvegarde toutes les heures :
```bash
0 * * * * /chemin/vers/backend/auto_backup.sh >> /var/log/db_backup.log 2>&1
```

---

## 📊 Fonctionnalités

### backup_database.py

**Fonctions :**
- `backup_all_data()` - Crée la sauvegarde
- `list_all_models()` - Liste tous les modèles
- `get_database_statistics()` - Affiche les statistiques

**Sauvegarde :**
- ✅ Toutes les applications Django (sauf les internes)
- ✅ Toutes les tables et leurs données
- ✅ Format JSON lisible (indent=2)
- ✅ Relations naturelles préservées
- ✅ Horodatage dans le nom du fichier

### restore_database.py

**Fonctions :**
- `list_backups()` - Liste les sauvegardes disponibles
- `restore_database()` - Restaure depuis un fichier

**Sécurité :**
- ✅ Vérification du fichier
- ✅ Affichage de la taille
- ✅ Double confirmation requise
- ✅ Messages d'avertissement clairs

---

## 🗂️ Structure des fichiers

```
backend/
├── backup_database.py          # Script de sauvegarde
├── restore_database.py         # Script de restauration
├── auto_backup.sh              # Script automatique
└── backups/                    # Dossier de sauvegardes (créé automatiquement)
    ├── database_backup_20251202_143025.json
    ├── database_backup_20251201_020000.json
    └── database_backup_20251130_020000.json
```

---

## 📝 Exemples d'utilisation

### Sauvegarde avant mise à jour

```bash
# Avant de faire des modifications importantes
python3 backup_database.py
# Puis faire vos modifications
# Si problème, restaurer avec :
python3 restore_database.py
```

### Migration vers un autre serveur

```bash
# Sur l'ancien serveur
python3 backup_database.py
# Copier le fichier .json vers le nouveau serveur
scp backups/database_backup_*.json user@nouveau-serveur:/chemin/vers/backend/backups/

# Sur le nouveau serveur
python3 restore_database.py
```

### Sauvegarde manuelle avec Django

```bash
# Alternative avec les commandes Django natives
python manage.py dumpdata --indent=2 > backup.json
python manage.py loaddata backup.json
```

---

## 🔧 Personnalisation

### Exclure certaines applications

Dans `backup_database.py`, modifiez :

```python
# Exclure certaines apps
excluded_apps = ['sessions', 'admin', 'contenttypes']

for app_config in apps.get_app_configs():
    if app_config.name not in excluded_apps:
        # ... code de sauvegarde
```

### Changer le dossier de sauvegarde

```python
backup_dir = os.path.join(os.path.dirname(__file__), 'mes_sauvegardes')
```

### Format de date personnalisé

```python
timestamp = datetime.now().strftime('%d-%m-%Y_%Hh%M')
# Résultat: database_backup_02-12-2025_14h30.json
```

---

## ⚠️ Notes importantes

1. **Taille des fichiers** : Les fichiers JSON peuvent être volumineux pour de grandes bases de données
2. **Performances** : La sauvegarde peut prendre du temps pour des millions d'enregistrements
3. **Permissions** : Assurez-vous d'avoir les permissions d'écriture dans le dossier `backups/`
4. **Sécurité** : Les fichiers de sauvegarde contiennent des données sensibles (mots de passe hashés, etc.)
5. **Espace disque** : Vérifiez l'espace disponible avant de créer des sauvegardes

---

## 🆘 Dépannage

### Erreur "No module named 'django'"
```bash
# Activer l'environnement virtuel
source venv/bin/activate
# Ou installer Django
pip install django
```

### Erreur de permissions
```bash
chmod +x backup_database.py restore_database.py auto_backup.sh
```

### Erreur "Unable to serialize database"
Vérifiez que tous vos modèles sont correctement configurés et que la base de données est cohérente.

---

## 📞 Support

Pour toute question ou problème, consultez la documentation Django :
- [Django dumpdata](https://docs.djangoproject.com/en/4.2/ref/django-admin/#dumpdata)
- [Django loaddata](https://docs.djangoproject.com/en/4.2/ref/django-admin/#loaddata)

---

**Auteur :** Système de gestion de base de données Django
**Version :** 1.0
**Date :** Décembre 2025
