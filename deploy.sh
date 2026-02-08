#!/bin/bash

set -e

echo "🚀 Déploiement de Stock Manager"
echo ""

# Couleurs
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Vérifier Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker n'est pas installé${NC}"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}❌ Docker Compose n'est pas installé${NC}"
    exit 1
fi

echo -e "${BLUE}1️⃣  Arrêt des conteneurs existants...${NC}"
docker-compose down

echo ""
echo -e "${BLUE}2️⃣  Build des images...${NC}"
docker-compose build --no-cache

echo ""
echo -e "${BLUE}3️⃣  Démarrage des conteneurs...${NC}"
docker-compose up -d

echo ""
echo -e "${BLUE}4️⃣  Vérification du démarrage...${NC}"
sleep 5

if docker-compose ps | grep -q "Up"; then
    echo ""
    echo -e "${GREEN}✅ Stock Manager déployé avec succès !${NC}"
    echo ""
    echo "📍 URLs:"
    echo "   - Application: http://localhost:3000"
    echo "   - API: http://localhost:8000"
    echo "   - API Docs: http://localhost:8000/docs"
    echo ""
    echo "📊 Status:"
    docker-compose ps
    echo ""
    echo "💡 Commandes utiles:"
    echo "   - Logs: docker-compose logs -f"
    echo "   - Arrêter: docker-compose down"
    echo "   - Redémarrer: docker-compose restart"
    echo ""
else
    echo -e "${RED}❌ Erreur lors du démarrage${NC}"
    echo ""
    echo "📋 Logs:"
    docker-compose logs --tail=50
    exit 1
fi