# 🗄️ Migration de la Base de Données - Prestation Service

Date de création : 29 octobre 2025

## 📦 Fichiers de Backup

### 1. **prestation_service_full_dump_*.sql** (126 KB)
- Contient : **STRUCTURE + DONNÉES**
- Utilisation : Migration complète vers nouvelle base
- Recommandé : Pour cloner la base entière

### 2. **prestation_service_schema_only_*.sql** (87 KB)
- Contient : **STRUCTURE UNIQUEMENT** (tables, index, contraintes)
- Utilisation : Créer une base vide avec la même structure
- Recommandé : Pour environnement de développement

### 3. **prestation_service_data_only_*.sql** (40 KB)
- Contient : **DONNÉES UNIQUEMENT** (INSERT statements)
- Utilisation : Importer les données dans une base existante
- Recommandé : Pour mise à jour de données

---

## 🚀 Instructions de Migration

### **Option 1 : Migration Complète (Structure + Données)**

```bash
# 1. Créer une nouvelle base de données
psql -h localhost -U postgres -c "CREATE DATABASE prestation_service_new;"

# 2. Restaurer le dump complet
psql -h localhost -U postgres -d prestation_service_new -f prestation_service_full_dump_20251029_193718.sql

# 3. Vérifier l'import
psql -h localhost -U postgres -d prestation_service_new -c "\dt"
```

### **Option 2 : Structure Uniquement**

```bash
# Créer une base vide avec la structure
psql -h localhost -U postgres -c "CREATE DATABASE prestation_service_dev;"
psql -h localhost -U postgres -d prestation_service_dev -f prestation_service_schema_only_20251029_193732.sql
```

### **Option 3 : Données Uniquement**

```bash
# Importer uniquement les données (la structure doit déjà exister)
psql -h localhost -U postgres -d prestation_service_dev -f prestation_service_data_only_20251029_193750.sql
```

---

## 🌐 Migration vers Serveur Distant

### **Exemple : Migration vers serveur de production**

```bash
# 1. Transférer le fichier vers le serveur
scp prestation_service_full_dump_20251029_193718.sql user@serveur:/tmp/

# 2. Se connecter au serveur
ssh user@serveur

# 3. Créer la base de données
psql -h localhost -U postgres -c "CREATE DATABASE prestation_service;"

# 4. Restaurer le dump
psql -h localhost -U postgres -d prestation_service -f /tmp/prestation_service_full_dump_20251029_193718.sql

# 5. Nettoyer
rm /tmp/prestation_service_full_dump_20251029_193718.sql
```

---

## 🐘 Migration vers un autre SGBD

### **PostgreSQL → PostgreSQL (autre serveur)**

```bash
# Migration directe via pipe (plus rapide)
pg_dump -h localhost -U postgres prestation_service | \
psql -h serveur_distant -U postgres -d prestation_service_new
```

### **PostgreSQL → MySQL** (NON RECOMMANDÉ)

Si tu veux vraiment migrer vers MySQL :

1. Utiliser **pgloader** :
```bash
sudo apt install pgloader
pgloader postgresql://postgres:postgres@localhost/prestation_service \
         mysql://user:password@localhost/prestation_service
```

2. ⚠️ **Attention** : Django utilise des fonctionnalités PostgreSQL spécifiques :
   - JSON fields
   - ArrayField
   - Full-text search
   
   Ces fonctionnalités ne fonctionneront pas correctement sur MySQL !

---

## ☁️ Migration vers Services Cloud

### **Heroku PostgreSQL**

```bash
# 1. Créer l'addon PostgreSQL
heroku addons:create heroku-postgresql:mini -a ton-app

# 2. Récupérer l'URL de la base
heroku config:get DATABASE_URL -a ton-app

# 3. Restaurer le dump
heroku pg:psql -a ton-app < prestation_service_full_dump_20251029_193718.sql
```

### **AWS RDS PostgreSQL**

```bash
# Restaurer vers RDS
psql -h ton-instance.rds.amazonaws.com -U admin -d prestation_service \
     -f prestation_service_full_dump_20251029_193718.sql
```

### **Google Cloud SQL**

```bash
# Via Cloud SQL Proxy
./cloud_sql_proxy -instances=INSTANCE_CONNECTION_NAME=tcp:5432 &
psql -h 127.0.0.1 -U postgres -d prestation_service \
     -f prestation_service_full_dump_20251029_193718.sql
```

### **Railway.app**

```bash
# Railway fournit une DATABASE_URL
psql $DATABASE_URL -f prestation_service_full_dump_20251029_193718.sql
```

---

## 🔍 Vérification Après Migration

```bash
# Vérifier les tables
psql -h localhost -U postgres -d prestation_service_new -c "\dt"

# Compter les enregistrements par table
psql -h localhost -U postgres -d prestation_service_new << 'EOF'
SELECT 
    schemaname,
    tablename,
    (xpath('/row/cnt/text()', xml_count))[1]::text::int as row_count
FROM (
    SELECT 
        schemaname, 
        tablename, 
        query_to_xml(format('SELECT COUNT(*) AS cnt FROM %I.%I', schemaname, tablename), false, true, '') AS xml_count
    FROM pg_tables
    WHERE schemaname = 'public'
) t
ORDER BY row_count DESC;
EOF

# Vérifier les connexions
psql -h localhost -U postgres -d prestation_service_new -c "SELECT datname, numbackends FROM pg_stat_database WHERE datname = 'prestation_service_new';"

# Tester une requête
psql -h localhost -U postgres -d prestation_service_new -c "SELECT COUNT(*) FROM comptes_user;"
```

---

## 🔧 Mise à Jour du .env Django

Après la migration, n'oublie pas de mettre à jour le fichier `.env` :

```env
# Ancienne configuration
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/prestation_service

# Nouvelle configuration (exemple)
DATABASE_URL=postgresql://postgres:nouveau_mot_de_passe@serveur_distant:5432/prestation_service_new
DB_NAME=prestation_service_new
DB_USER=postgres
DB_PASSWORD=nouveau_mot_de_passe
DB_HOST=serveur_distant
DB_PORT=5432
```

Puis redémarre Django :
```bash
python manage.py migrate
python manage.py runserver
```

---

## 📊 Informations de la Base

**Base source :** `prestation_service`
**Serveur :** localhost:5432
**Utilisateur :** postgres
**Taille totale :** ~126 KB (avec données)
**Tables principales :**
- comptes_user
- prestations_prestation
- reservations_reservation
- paiements_paiement
- notifications_notification
- avis_avis
- comptes_prestataireprofile
- comptes_produit
- comptes_conversation
- comptes_message
- comptes_booking

---

## 🆘 Dépannage

### Erreur : "role postgres does not exist"
```bash
# Créer l'utilisateur postgres
sudo -u postgres createuser -s nom_utilisateur
```

### Erreur : "database already exists"
```bash
# Supprimer l'ancienne base
psql -h localhost -U postgres -c "DROP DATABASE IF EXISTS prestation_service_new;"
```

### Erreur : Permission denied
```bash
# Donner les droits sur la base
psql -h localhost -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE prestation_service_new TO postgres;"
```

### Performance lente
```bash
# Reconstruire les index
psql -h localhost -U postgres -d prestation_service_new -c "REINDEX DATABASE prestation_service_new;"

# Mettre à jour les statistiques
psql -h localhost -U postgres -d prestation_service_new -c "ANALYZE;"
```

---

## 📝 Notes Importantes

1. ⚠️ **Toujours tester** la migration sur un environnement de test avant la production
2. 🔒 **Sauvegarder** l'ancienne base avant toute migration
3. 🔐 **Changer les mots de passe** en production
4. 📊 **Vérifier les migrations Django** après l'import :
   ```bash
   python manage.py showmigrations
   python manage.py migrate --fake-initial
   ```
5. 🧪 **Tester l'application** après la migration

---

## 🔄 Automatiser les Backups

Créer un script de backup automatique :

```bash
#!/bin/bash
# backup_db.sh

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/home/nithadiene/Projects/project CLIENT/mandjelet/prestation_service/backend/database_backups"
DB_NAME="prestation_service"

echo "🔄 Backup de $DB_NAME..."

PGPASSWORD=postgres pg_dump -h localhost -U postgres -d $DB_NAME \
    -F p -f "$BACKUP_DIR/prestation_service_backup_$DATE.sql"

# Garder seulement les 7 derniers backups
cd $BACKUP_DIR
ls -t prestation_service_backup_*.sql | tail -n +8 | xargs rm -f

echo "✅ Backup terminé : prestation_service_backup_$DATE.sql"
```

Rendre le script exécutable :
```bash
chmod +x backup_db.sh
```

Ajouter dans crontab pour backup quotidien :
```bash
# Backup tous les jours à 2h du matin
0 2 * * * /chemin/vers/backup_db.sh
```

---

## 📞 Support

En cas de problème, vérifie :
- Les logs PostgreSQL : `/var/log/postgresql/`
- Les logs Django : `/tmp/django.log`
- La connexion réseau vers la base distante

**Date de création :** 29 octobre 2025  
**Version Django :** 4.2.7  
**Version PostgreSQL :** 12+  
**Créé par :** Mandjelet Prestation Service Team
