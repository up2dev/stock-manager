#!/bin/bash

echo "🚀 Démarrage de Stock Manager..."
echo ""

# Vérifier que Docker est installé
if ! command -v docker &> /dev/null; then
    echo "❌ Docker n'est pas installé. Veuillez l'installer d'abord."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose n'est pas installé. Veuillez l'installer d'abord."
    exit 1
fi

# Construire et démarrer les conteneurs
echo "📦 Construction des images Docker..."
docker-compose build

echo ""
echo "🎯 Démarrage des conteneurs..."
docker-compose up -d

echo ""
echo "⏳ Attente du démarrage des services..."
sleep 5

# Vérifier que les services sont en cours d'exécution
if docker-compose ps | grep -q "Up"; then
    echo ""
    echo "✅ Stock Manager est maintenant en cours d'exécution !"
    echo ""
    echo "🌐 Accès à l'application:"
    echo "   - Frontend: http://localhost"
    echo "   - API Backend: http://localhost:8000"
    echo "   - Documentation API: http://localhost:8000/docs"
    echo ""
    echo "📝 Commandes utiles:"
    echo "   - Voir les logs: docker-compose logs -f"
    echo "   - Arrêter: docker-compose down"
    echo "   - Rebuild: docker-compose up -d --build"
    echo ""
else
    echo "❌ Erreur lors du démarrage. Vérifiez les logs avec: docker-compose logs"
    exit 1
fi
