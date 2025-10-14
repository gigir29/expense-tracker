#!/bin/bash

# 🧪 Test Script: Production Setup
# Verifies production Docker configuration

set -e

echo "================================================"
echo "🏭 Testing Production Setup"
echo "================================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Test 1: Check if Docker is running
echo "📝 Test 1: Check Docker daemon"
if docker info > /dev/null 2>&1; then
  echo -e "${GREEN}✅ Docker daemon is running${NC}"
else
  echo -e "${RED}❌ Docker daemon is not running${NC}"
  exit 1
fi
echo ""

# Test 2: Stop development services
echo "📝 Test 2: Stop development services"
docker-compose down > /dev/null 2>&1
echo -e "${GREEN}✅ Development services stopped${NC}"
echo ""

# Test 3: Build production images
echo "📝 Test 3: Build production images"
echo "This may take several minutes..."
docker-compose -f docker-compose.prod.yml build

if [ $? -eq 0 ]; then
  echo -e "${GREEN}✅ Production images built${NC}"
else
  echo -e "${RED}❌ Failed to build production images${NC}"
  exit 1
fi
echo ""

# Test 4: Start production services
echo "📝 Test 4: Start production services"
docker-compose -f docker-compose.prod.yml up -d

if [ $? -eq 0 ]; then
  echo -e "${GREEN}✅ Production services started${NC}"
else
  echo -e "${RED}❌ Failed to start production services${NC}"
  exit 1
fi
echo ""

# Wait for services
echo "⏳ Waiting for services to be ready..."
sleep 15

# Test 5: Check service status
echo "📝 Test 5: Check service status"
PROD_STATUS=$(docker-compose -f docker-compose.prod.yml ps)
echo "${PROD_STATUS}"
echo ""

# Test 6: Check backend health
echo "📝 Test 6: Check backend health"
MAX_RETRIES=30
RETRY_COUNT=0

while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
  HEALTH=$(curl -s http://localhost:8000/health || echo "failed")
  
  if echo "${HEALTH}" | grep -q "healthy"; then
    echo -e "${GREEN}✅ Backend is healthy${NC}"
    break
  else
    RETRY_COUNT=$((RETRY_COUNT + 1))
    if [ $RETRY_COUNT -lt $MAX_RETRIES ]; then
      echo "Waiting... (${RETRY_COUNT}/${MAX_RETRIES})"
      sleep 2
    else
      echo -e "${RED}❌ Backend health check failed${NC}"
      docker-compose -f docker-compose.prod.yml logs backend | tail -20
      exit 1
    fi
  fi
done
echo ""

# Test 7: Check frontend (Nginx)
echo "📝 Test 7: Check frontend (Nginx on port 80)"
FRONTEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:80)

if [ "${FRONTEND_STATUS}" = "200" ]; then
  echo -e "${GREEN}✅ Frontend is accessible${NC}"
else
  echo -e "${RED}❌ Frontend is not accessible (HTTP ${FRONTEND_STATUS})${NC}"
  
  # Try checking if it's on port 5173 instead
  ALT_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:5173 2>/dev/null)
  if [ "${ALT_STATUS}" = "200" ]; then
    echo -e "${YELLOW}⚠️  Frontend is on port 5173 instead of 80${NC}"
  fi
fi
echo ""

# Test 8: Check security headers
echo "📝 Test 8: Check security headers"
HEADERS=$(curl -sI http://localhost:80 2>/dev/null || curl -sI http://localhost:5173)

check_header() {
  local header=$1
  if echo "${HEADERS}" | grep -qi "${header}"; then
    echo -e "${GREEN}✅ ${header} present${NC}"
  else
    echo -e "${YELLOW}⚠️  ${header} missing${NC}"
  fi
}

check_header "X-Frame-Options"
check_header "X-Content-Type-Options"
check_header "X-XSS-Protection"
echo ""

# Test 9: Check gzip compression
echo "📝 Test 9: Check gzip compression"
ENCODING=$(curl -sI -H "Accept-Encoding: gzip" http://localhost:80 2>/dev/null | grep -i "content-encoding" || echo "none")

if echo "${ENCODING}" | grep -qi "gzip"; then
  echo -e "${GREEN}✅ Gzip compression enabled${NC}"
else
  echo -e "${YELLOW}⚠️  Gzip compression not detected${NC}"
fi
echo ""

# Test 10: Check Uvicorn workers
echo "📝 Test 10: Check Uvicorn workers"
WORKER_COUNT=$(docker-compose -f docker-compose.prod.yml exec -T backend ps aux | grep uvicorn | grep -v grep | wc -l | tr -d ' ')

echo "Uvicorn workers detected: ${WORKER_COUNT}"
if [ "${WORKER_COUNT}" -gt "1" ]; then
  echo -e "${GREEN}✅ Multiple workers running${NC}"
else
  echo -e "${YELLOW}⚠️  Only 1 worker detected (expected 4 in production)${NC}"
fi
echo ""

# Test 11: Check DEBUG mode
echo "📝 Test 11: Check DEBUG mode"
DEBUG_MODE=$(docker-compose -f docker-compose.prod.yml exec -T backend env | grep DEBUG || echo "DEBUG=true")

if echo "${DEBUG_MODE}" | grep -q "DEBUG=false"; then
  echo -e "${GREEN}✅ DEBUG mode is disabled${NC}"
else
  echo -e "${RED}❌ DEBUG mode is enabled (should be false in production)${NC}"
fi
echo ""

# Test 12: Test API endpoint
echo "📝 Test 12: Test API registration"
TEST_EMAIL="prod_test_$(date +%s)@example.com"
API_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"${TEST_EMAIL}\",
    \"name\": \"Production Test\",
    \"password\": \"TestPass123!\"
  }")

if echo "${API_RESPONSE}" | grep -q "access_token"; then
  echo -e "${GREEN}✅ API is functional${NC}"
else
  echo -e "${RED}❌ API test failed${NC}"
  echo "Response: ${API_RESPONSE}"
fi
echo ""

# Test 13: Check image sizes
echo "📝 Test 13: Check Docker image sizes"
echo ""
docker images | grep expense-tracker || echo "No expense-tracker images found"
echo ""

# Test 14: Check volumes
echo "📝 Test 14: Check data persistence"
VOLUMES=$(docker volume ls | grep expense-tracker)
if [ -n "${VOLUMES}" ]; then
  echo -e "${GREEN}✅ Volumes exist${NC}"
  echo "${VOLUMES}"
else
  echo -e "${YELLOW}⚠️  No volumes found${NC}"
fi
echo ""

echo "================================================"
echo -e "${GREEN}🎉 Production tests complete!${NC}"
echo "================================================"
echo ""

echo "Production services running at:"
echo "  • Frontend: http://localhost:80"
echo "  • Backend:  http://localhost:8000"
echo "  • API Docs: http://localhost:8000/docs"
echo ""

echo "To stop production services:"
echo "  docker-compose -f docker-compose.prod.yml down"
echo ""

echo "To view production logs:"
echo "  docker-compose -f docker-compose.prod.yml logs -f"
echo ""

read -p "Stop production services now? (yes/no): " stop_services

if [ "$stop_services" = "yes" ]; then
  echo ""
  echo "Stopping production services..."
  docker-compose -f docker-compose.prod.yml down
  echo -e "${GREEN}✅ Production services stopped${NC}"
  
  echo ""
  echo "Restarting development services..."
  docker-compose up -d
  echo -e "${GREEN}✅ Development services started${NC}"
fi

echo ""

