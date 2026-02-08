# Configuration PWA

## Icônes manquantes

Les icônes PNG (192x192 et 512x512) ne sont pas incluses par défaut.
Le SVG fonctionne pour la plupart des navigateurs modernes.

### Pour créer les icônes PNG (optionnel) :

**Option 1 : En ligne (recommandé)**
1. Aller sur https://realfavicongenerator.net/
2. Uploader `frontend/public/favicon.svg`
3. Télécharger le package généré
4. Copier les PNG dans `frontend/public/`

**Option 2 : Avec ImageMagick**
```bash
cd frontend/public
convert -background none -density 300 -resize 192x192 favicon.svg pwa-192x192.png
convert -background none -density 300 -resize 512x512 favicon.svg pwa-512x512.png
```

**Option 3 : Avec Node.js (sharp)**
```bash
npm install -g sharp-cli
cd frontend/public
sharp -i favicon.svg -o pwa-192x192.png resize 192 192
sharp -i favicon.svg -o pwa-512x512.png resize 512 512
```

## Service Worker

Le service worker est généré automatiquement par Vite PWA lors du build :
- `dist/sw.js` - Service worker principal
- `dist/workbox-*.js` - Bibliothèque Workbox

### Pour vérifier le service worker :

1. Ouvrir http://localhost
2. F12 (DevTools)
3. Onglet "Application" → "Service Workers"
4. Vous devriez voir le SW enregistré

### Pour forcer le rebuild avec SW :

```bash
docker-compose build --no-cache frontend
docker-compose up -d
```

## Uploads d'images

Les images uploadées sont stockées dans :
- Conteneur backend : `/app/uploads/`
- Volume Docker : `uploads_data`

Accès via : `http://localhost/uploads/nom-fichier.jpg`

Le proxy Nginx redirige `/uploads/` vers `http://backend:8000/uploads/`

### Debug uploads :

```bash
# Lister les fichiers uploadés
docker-compose exec backend ls -la /app/uploads/

# Tester l'accès direct au backend
curl http://localhost:8000/uploads/

# Tester via Nginx
curl http://localhost/uploads/
```
