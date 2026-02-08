#!/bin/bash

echo "🔍 Test du backend Stock Manager"
echo ""

echo "1️⃣ Vérification des conteneurs..."
docker-compose ps

echo ""
echo "2️⃣ Test de santé du backend..."
curl -s http://localhost:8000/health || echo "❌ Backend inaccessible"

echo ""
echo "3️⃣ Derniers logs du backend..."
docker-compose logs --tail=30 backend

echo ""
echo "4️⃣ État des processus dans le conteneur..."
docker-compose exec backend ps aux || echo "Conteneur non démarré"
