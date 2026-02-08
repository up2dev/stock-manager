#!/bin/bash

echo "🔍 Diagnostic des uploads d'images"
echo ""

echo "1️⃣ Vérification du dossier uploads dans le backend..."
docker-compose exec backend ls -la /app/uploads/ || echo "❌ Erreur d'accès"

echo ""
echo "2️⃣ Test d'accès direct au backend..."
curl -I http://localhost:8000/uploads/ 2>/dev/null | head -1

echo ""
echo "3️⃣ Test d'accès via Nginx..."
curl -I http://localhost/uploads/ 2>/dev/null | head -1

echo ""
echo "4️⃣ Permissions du dossier uploads..."
docker-compose exec backend stat /app/uploads/ | grep -E "Access|Uid|Gid"

echo ""
echo "5️⃣ Variables d'environnement..."
docker-compose exec backend printenv | grep UPLOAD

echo ""
echo "💡 Pour uploader un fichier test:"
echo "   1. Créer un produit"
echo "   2. Cliquer sur 'Modifier'"  
echo "   3. Uploader une image"
echo "   4. Vérifier avec: docker-compose exec backend ls -la /app/uploads/"
