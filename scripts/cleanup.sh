#!/bin/bash

# 🧹 Cleanup Script
# Stops all services and optionally removes volumes and data

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo "================================================"
echo "🧹 Cleanup Script"
echo "================================================"
echo ""

# Check if we should remove volumes
REMOVE_VOLUMES=false
if [ "$1" == "--all" ] || [ "$1" == "-a" ]; then
  REMOVE_VOLUMES=true
fi

# Stop services
echo "🛑 Stopping Docker Compose services..."
docker-compose down

if [ $? -eq 0 ]; then
  echo -e "${GREEN}✅ Services stopped${NC}"
else
  echo -e "${RED}❌ Failed to stop services${NC}"
  exit 1
fi
echo ""

# Remove volumes if requested
if [ "$REMOVE_VOLUMES" = true ]; then
  echo -e "${YELLOW}⚠️  Removing all volumes (this will delete all data!)${NC}"
  read -p "Are you sure? (yes/no): " confirmation
  
  if [ "$confirmation" = "yes" ]; then
    docker-compose down -v
    echo -e "${GREEN}✅ Volumes removed${NC}"
    
    # Remove SQLite test database if exists
    if [ -f "backend/test.db" ]; then
      rm backend/test.db
      echo -e "${GREEN}✅ Test database removed${NC}"
    fi
    
    # Remove coverage files
    if [ -d "backend/htmlcov" ]; then
      rm -rf backend/htmlcov
      echo -e "${GREEN}✅ Coverage reports removed${NC}"
    fi
    
    if [ -f "backend/coverage.xml" ]; then
      rm backend/coverage.xml
    fi
    
    if [ -f "backend/.coverage" ]; then
      rm backend/.coverage
    fi
  else
    echo "Cleanup cancelled"
  fi
else
  echo -e "${BLUE}ℹ️  To remove volumes and data, run: $0 --all${NC}"
fi
echo ""

# Clean up dangling images
echo "🧹 Cleaning up dangling Docker images..."
docker image prune -f > /dev/null 2>&1
echo -e "${GREEN}✅ Dangling images removed${NC}"
echo ""

echo "================================================"
echo -e "${GREEN}✨ Cleanup complete!${NC}"
echo "================================================"
echo ""
echo "To start again, run:"
echo "  docker-compose up -d"
echo ""

