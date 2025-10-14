#!/bin/bash

# 🧪 Test Script: Docker Setup Verification
# Verifies all Docker services are running correctly

set -e

echo "================================================"
echo "🐳 Testing Docker Setup"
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
  echo "Please start Docker Desktop and try again"
  exit 1
fi
echo ""

# Test 2: Check if docker-compose file exists
echo "📝 Test 2: Check docker-compose.yml"
if [ -f "docker-compose.yml" ]; then
  echo -e "${GREEN}✅ docker-compose.yml found${NC}"
else
  echo -e "${RED}❌ docker-compose.yml not found${NC}"
  exit 1
fi
echo ""

# Test 3: Check if .env file exists
echo "📝 Test 3: Check .env file"
if [ -f ".env" ]; then
  echo -e "${GREEN}✅ .env file found${NC}"
  
  # Check for SECRET_KEY
  if grep -q "SECRET_KEY=your-super-secret-key" .env; then
    echo -e "${YELLOW}⚠️  Warning: SECRET_KEY is not changed from default${NC}"
    echo "   Run: python3 -c 'import secrets; print(secrets.token_urlsafe(32))'"
  fi
else
  echo -e "${YELLOW}⚠️  .env file not found (will use defaults)${NC}"
fi
echo ""

# Test 4: Start services
echo "📝 Test 4: Start Docker Compose services"
echo "This may take a few minutes on first run..."
docker-compose up -d
echo -e "${GREEN}✅ Services started${NC}"
echo ""

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

# Test 5: Check service status
echo "📝 Test 5: Check service status"
SERVICE_STATUS=$(docker-compose ps)
echo "${SERVICE_STATUS}"
echo ""

EXPECTED_SERVICES=("db" "redis" "backend" "frontend")
ALL_RUNNING=true

for service in "${EXPECTED_SERVICES[@]}"; do
  if echo "${SERVICE_STATUS}" | grep -q "${service}.*Up"; then
    echo -e "${GREEN}✅ ${service} is running${NC}"
  else
    echo -e "${RED}❌ ${service} is not running${NC}"
    ALL_RUNNING=false
  fi
done
echo ""

if [ "$ALL_RUNNING" = false ]; then
  echo -e "${RED}Some services failed to start. Check logs:${NC}"
  echo "  docker-compose logs"
  exit 1
fi

# Test 6: Check PostgreSQL health
echo "📝 Test 6: Check PostgreSQL connection"
if docker-compose exec -T db pg_isready -U postgres > /dev/null 2>&1; then
  echo -e "${GREEN}✅ PostgreSQL is ready${NC}"
else
  echo -e "${RED}❌ PostgreSQL is not ready${NC}"
  exit 1
fi
echo ""

# Test 7: Check Redis health
echo "📝 Test 7: Check Redis connection"
if docker-compose exec -T redis redis-cli -a redis_password ping 2>/dev/null | grep -q "PONG"; then
  echo -e "${GREEN}✅ Redis is ready${NC}"
else
  echo -e "${RED}❌ Redis is not ready${NC}"
  exit 1
fi
echo ""

# Test 8: Check backend health endpoint
echo "📝 Test 8: Check backend health endpoint"
MAX_RETRIES=30
RETRY_COUNT=0

while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
  HEALTH_RESPONSE=$(curl -s http://localhost:8000/health || echo "failed")
  
  if echo "${HEALTH_RESPONSE}" | grep -q "healthy"; then
    echo -e "${GREEN}✅ Backend is healthy${NC}"
    echo "Response: ${HEALTH_RESPONSE}"
    break
  else
    RETRY_COUNT=$((RETRY_COUNT + 1))
    if [ $RETRY_COUNT -lt $MAX_RETRIES ]; then
      echo "Waiting for backend... (${RETRY_COUNT}/${MAX_RETRIES})"
      sleep 2
    else
      echo -e "${RED}❌ Backend health check failed after ${MAX_RETRIES} retries${NC}"
      echo "Last response: ${HEALTH_RESPONSE}"
      echo ""
      echo "Check backend logs:"
      docker-compose logs backend | tail -20
      exit 1
    fi
  fi
done
echo ""

# Test 9: Check frontend accessibility
echo "📝 Test 9: Check frontend accessibility"
FRONTEND_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:5173)

if [ "${FRONTEND_RESPONSE}" = "200" ]; then
  echo -e "${GREEN}✅ Frontend is accessible${NC}"
  echo "URL: http://localhost:5173"
else
  echo -e "${RED}❌ Frontend is not accessible (HTTP ${FRONTEND_RESPONSE})${NC}"
  exit 1
fi
echo ""

# Test 10: Check API documentation
echo "📝 Test 10: Check API documentation"
DOCS_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/docs)

if [ "${DOCS_RESPONSE}" = "200" ]; then
  echo -e "${GREEN}✅ API documentation is accessible${NC}"
  echo "URL: http://localhost:8000/docs"
else
  echo -e "${RED}❌ API documentation is not accessible${NC}"
  exit 1
fi
echo ""

# Test 11: Check database migrations
echo "📝 Test 11: Check database migrations"
MIGRATION_OUTPUT=$(docker-compose exec -T backend alembic current 2>&1)

if echo "${MIGRATION_OUTPUT}" | grep -q "head"; then
  echo -e "${GREEN}✅ Database migrations are up to date${NC}"
else
  echo -e "${YELLOW}⚠️  Migrations may not be current${NC}"
  echo "${MIGRATION_OUTPUT}"
fi
echo ""

# Test 12: Check database tables
echo "📝 Test 12: Check database tables"
TABLES=$(docker-compose exec -T db psql -U postgres -d expense_tracker -c "\dt" 2>&1)

EXPECTED_TABLES=("users" "categories" "expenses" "email_verification_tokens" "password_reset_tokens")
for table in "${EXPECTED_TABLES[@]}"; do
  if echo "${TABLES}" | grep -q "${table}"; then
    echo -e "${GREEN}✅ Table '${table}' exists${NC}"
  else
    echo -e "${RED}❌ Table '${table}' not found${NC}"
  fi
done
echo ""

# Test 13: Check Docker volumes
echo "📝 Test 13: Check Docker volumes"
VOLUMES=$(docker volume ls | grep expense-tracker)
echo "${VOLUMES}"

if echo "${VOLUMES}" | grep -q "postgres_data"; then
  echo -e "${GREEN}✅ PostgreSQL volume exists${NC}"
else
  echo -e "${YELLOW}⚠️  PostgreSQL volume not found${NC}"
fi

if echo "${VOLUMES}" | grep -q "redis_data"; then
  echo -e "${GREEN}✅ Redis volume exists${NC}"
else
  echo -e "${YELLOW}⚠️  Redis volume not found${NC}"
fi
echo ""

# Test 14: Check Docker network
echo "📝 Test 14: Check Docker network"
NETWORK=$(docker network ls | grep expense-tracker)

if [ -n "${NETWORK}" ]; then
  echo -e "${GREEN}✅ Docker network exists${NC}"
  echo "${NETWORK}"
else
  echo -e "${YELLOW}⚠️  Custom network not found (using default)${NC}"
fi
echo ""

# Test 15: Test data persistence
echo "📝 Test 15: Test data persistence"
echo "Creating test user to verify persistence..."

# Register a test user
TEST_EMAIL="persistence_test_$(date +%s)@example.com"
REGISTER_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"${TEST_EMAIL}\",
    \"name\": \"Persistence Test\",
    \"password\": \"TestPass123!\"
  }")

if echo "${REGISTER_RESPONSE}" | grep -q "access_token"; then
  echo -e "${GREEN}✅ Test user created: ${TEST_EMAIL}${NC}"
  
  # Verify user exists in database
  USER_COUNT=$(docker-compose exec -T db psql -U postgres -d expense_tracker \
    -t -c "SELECT COUNT(*) FROM users WHERE email = '${TEST_EMAIL}';")
  
  if [ "${USER_COUNT// /}" = "1" ]; then
    echo -e "${GREEN}✅ User persisted in database${NC}"
  else
    echo -e "${RED}❌ User not found in database${NC}"
  fi
else
  echo -e "${RED}❌ Failed to create test user${NC}"
fi
echo ""

echo "================================================"
echo -e "${GREEN}🎉 Docker setup verification complete!${NC}"
echo "================================================"
echo ""
echo "Summary:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "✅ Services Running:"
echo "   • PostgreSQL:  localhost:5432"
echo "   • Redis:       localhost:6379"
echo "   • Backend API: http://localhost:8000"
echo "   • Frontend:    http://localhost:5173"
echo ""
echo "📚 Available URLs:"
echo "   • Frontend App:        http://localhost:5173"
echo "   • API Documentation:   http://localhost:8000/docs"
echo "   • API Health:          http://localhost:8000/health"
echo "   • Alternative Docs:    http://localhost:8000/redoc"
echo ""
echo "🛠️  Useful Commands:"
echo "   • View logs:           docker-compose logs -f"
echo "   • Stop services:       docker-compose down"
echo "   • Restart service:     docker-compose restart <service>"
echo "   • View containers:     docker-compose ps"
echo "   • Access database:     docker-compose exec db psql -U postgres -d expense_tracker"
echo "   • Access Redis:        docker-compose exec redis redis-cli -a redis_password"
echo "   • Run migrations:      docker-compose exec backend alembic upgrade head"
echo ""
echo "🧪 Next Steps:"
echo "   1. Run auth flow tests:     ./scripts/test_auth_flow.sh"
echo "   2. Run expenses tests:      ./scripts/test_expenses_flow.sh"
echo "   3. Run reports tests:       ./scripts/test_reports_flow.sh"
echo "   4. Run all tests:           ./scripts/run_all_tests.sh"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

