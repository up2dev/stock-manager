# Stock Manager - Déploiement Production

## 🚀 Déploiement sur Proxmox avec Caddy

### Prérequis
- Proxmox avec LXC ou VM Ubuntu/Debian
- Docker et Docker Compose installés
- Caddy configuré comme reverse proxy
- Port 3000 disponible pour le frontend
- Port 8000 disponible pour le backend (API)

### Installation

1. **Cloner le repository**
```bash
git clone <your-repo-url> stock-manager
cd stock-manager
```

2. **Lancer l'application**
```bash
docker-compose up -d
```

3. **Vérifier que tout fonctionne**
```bash
docker-compose ps
docker-compose logs -f
```

4. **Initialiser avec des données d'exemple (optionnel)**
```bash
docker-compose exec backend python -m app.init_sample_data
```

### Configuration Caddy

Ajoutez cette configuration à votre Caddyfile :

```caddy
stock.votredomaine.com {
    reverse_proxy localhost:3000
}

# Si vous voulez aussi exposer l'API directement
api.stock.votredomaine.com {
    reverse_proxy localhost:8000
}
```

Puis rechargez Caddy :
```bash
sudo systemctl reload caddy
```

### Ports utilisés

**Mode développement (sans Caddy):**
- **80** : Frontend direct (accès via http://localhost)
- **3000** : Frontend alternatif (même conteneur)
- **8000** : Backend API (accès direct pour debug)

**Mode production (avec Caddy):**
- **3000** : Frontend (Caddy reverse proxy vers ce port)
- **8000** : Backend (Caddy reverse proxy vers ce port)
- Caddy écoute sur 80/443 et dispatche vers 3000 et 8000

### Volumes Docker persistants

- `db_data` : Base de données SQLite
- `uploads_data` : Images des produits

### Sauvegarde

```bash
# Sauvegarder la base de données
docker-compose exec backend sqlite3 /app/stock_manager.db .dump > backup-$(date +%Y%m%d).sql

# Sauvegarder les uploads
docker cp stock-manager-backend:/app/uploads ./uploads-backup-$(date +%Y%m%d)
```

### Restauration

```bash
# Restaurer la base
cat backup.sql | docker-compose exec -T backend sqlite3 /app/stock_manager.db

# Restaurer les uploads
docker cp ./uploads-backup stock-manager-backend:/app/uploads
```

### Mise à jour

```bash
git pull
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Logs

```bash
# Tous les logs
docker-compose logs -f

# Backend uniquement
docker-compose logs -f backend

# Frontend uniquement
docker-compose logs -f frontend
```

### Troubleshooting

**Les images ne s'affichent pas**
```bash
docker-compose exec backend chmod -R 777 /app/uploads
```

**Erreur de connexion à la base**
```bash
docker-compose down -v
docker-compose up -d
```

**Rebuild complet**
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Monitoring

```bash
# Espace disque utilisé
docker system df

# Stats des conteneurs
docker stats

# Santé de l'API
curl http://localhost:8000/health
```

### Sécurité

En production, pensez à :
- [ ] Configurer HTTPS via Caddy (automatique avec Let's Encrypt)
- [ ] Changer les secrets dans `.env` si vous en ajoutez
- [ ] Limiter l'accès SSH à votre serveur
- [ ] Configurer un firewall (ufw)
- [ ] Mettre en place des sauvegardes automatiques

### Variables d'environnement (optionnel)

Créez un fichier `.env` à la racine :

```env
# Base de données
DATABASE_URL=sqlite:///./stock_manager.db

# Uploads
UPLOAD_DIR=/app/uploads

# CORS (si nécessaire)
# ALLOWED_ORIGINS=https://stock.votredomaine.com
```

### Support

Pour toute question ou problème :
- Vérifier les logs : `docker-compose logs`
- Consulter la documentation : `README.md`
- Tester l'API : http://localhost:8000/docs