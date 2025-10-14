#!/bin/bash

# 🚀 Quick Start Script
# Sets up and starts the Expense Tracker application

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m'

echo ""
echo -e "${MAGENTA}╔══════════════════════════════════════════════╗${NC}"
echo -e "${MAGENTA}║                                              ║${NC}"
echo -e "${MAGENTA}║        💰 Expense Tracker Quick Start       ║${NC}"
echo -e "${MAGENTA}║                                              ║${NC}"
echo -e "${MAGENTA}╚══════════════════════════════════════════════╝${NC}"
echo ""

# Check Docker
echo "📋 Pre-flight checks..."
echo ""

echo "1️⃣  Checking Docker..."
if docker info > /dev/null 2>&1; then
  echo -e "   ${GREEN}✅ Docker is running${NC}"
else
  echo -e "   ${RED}❌ Docker is not running${NC}"
  echo "   Please start Docker Desktop and try again"
  exit 1
fi
echo ""

# Check .env file
echo "2️⃣  Checking environment file..."
if [ ! -f ".env" ]; then
  echo -e "   ${YELLOW}⚠️  .env file not found. Creating from env.example...${NC}"
  
  if [ -f "env.example" ]; then
    cp env.example .env
    
    # Generate SECRET_KEY
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))" 2>/dev/null || openssl rand -base64 32)
    
    # Update SECRET_KEY in .env
    if [[ "$OSTYPE" == "darwin"* ]]; then
      # macOS
      sed -i '' "s/SECRET_KEY=your-super-secret-key-change-this-in-production/SECRET_KEY=${SECRET_KEY}/" .env
    else
      # Linux
      sed -i "s/SECRET_KEY=your-super-secret-key-change-this-in-production/SECRET_KEY=${SECRET_KEY}/" .env
    fi
    
    echo -e "   ${GREEN}✅ .env file created with random SECRET_KEY${NC}"
  else
    echo -e "   ${RED}❌ env.example not found${NC}"
    exit 1
  fi
else
  echo -e "   ${GREEN}✅ .env file exists${NC}"
  
  # Check if SECRET_KEY is default
  if grep -q "SECRET_KEY=your-super-secret-key" .env; then
    echo -e "   ${YELLOW}⚠️  Warning: SECRET_KEY appears to be default${NC}"
    echo -e "   ${YELLOW}   Consider generating a new one with:${NC}"
    echo -e "   ${CYAN}   python3 -c 'import secrets; print(secrets.token_urlsafe(32))'${NC}"
  fi
fi
echo ""

# Check ports
echo "3️⃣  Checking required ports..."
PORTS_OK=true

check_port() {
  local port=$1
  local service=$2
  
  if lsof -Pi :${port} -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo -e "   ${YELLOW}⚠️  Port ${port} (${service}) is already in use${NC}"
    PORTS_OK=false
  else
    echo -e "   ${GREEN}✅ Port ${port} (${service}) is available${NC}"
  fi
}

check_port 5432 "PostgreSQL"
check_port 6379 "Redis"
check_port 8000 "Backend API"
check_port 5173 "Frontend"

if [ "$PORTS_OK" = false ]; then
  echo ""
  echo -e "   ${YELLOW}You can free ports with:${NC}"
  echo -e "   ${CYAN}   lsof -ti:PORT | xargs kill -9${NC}"
  echo ""
  read -p "Continue anyway? (yes/no): " continue_choice
  if [ "$continue_choice" != "yes" ]; then
    exit 1
  fi
fi
echo ""

# Start services
echo "4️⃣  Starting Docker services..."
echo -e "   ${BLUE}This may take a few minutes on first run...${NC}"
echo ""

docker-compose up -d

if [ $? -ne 0 ]; then
  echo -e "   ${RED}❌ Failed to start services${NC}"
  exit 1
fi

echo -e "   ${GREEN}✅ Services started${NC}"
echo ""

# Wait for services
echo "5️⃣  Waiting for services to be ready..."
echo ""

# Wait for backend
MAX_WAIT=60
WAIT_COUNT=0
echo -n "   Waiting for backend API..."

while [ $WAIT_COUNT -lt $MAX_WAIT ]; do
  if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo -e " ${GREEN}✅${NC}"
    break
  fi
  
  echo -n "."
  sleep 2
  WAIT_COUNT=$((WAIT_COUNT + 1))
done

if [ $WAIT_COUNT -ge $MAX_WAIT ]; then
  echo -e " ${RED}❌ Timeout${NC}"
  echo ""
  echo "Backend logs:"
  docker-compose logs backend | tail -20
  exit 1
fi

# Wait for frontend
echo -n "   Waiting for frontend..."
WAIT_COUNT=0

while [ $WAIT_COUNT -lt $MAX_WAIT ]; do
  if curl -s http://localhost:5173 > /dev/null 2>&1; then
    echo -e " ${GREEN}✅${NC}"
    break
  fi
  
  echo -n "."
  sleep 2
  WAIT_COUNT=$((WAIT_COUNT + 1))
done

if [ $WAIT_COUNT -ge $MAX_WAIT ]; then
  echo -e " ${RED}❌ Timeout${NC}"
fi

echo ""

# Success message
echo ""
echo -e "${MAGENTA}╔══════════════════════════════════════════════╗${NC}"
echo -e "${MAGENTA}║                                              ║${NC}"
echo -e "${MAGENTA}║          ${GREEN}✨ All systems ready! ✨${MAGENTA}           ║${NC}"
echo -e "${MAGENTA}║                                              ║${NC}"
echo -e "${MAGENTA}╚══════════════════════════════════════════════╝${NC}"
echo ""

echo -e "${CYAN}📱 Application URLs:${NC}"
echo -e "   ${GREEN}Frontend:${NC}       http://localhost:5173"
echo -e "   ${GREEN}API Docs:${NC}       http://localhost:8000/docs"
echo -e "   ${GREEN}Health Check:${NC}   http://localhost:8000/health"
echo ""

echo -e "${CYAN}🗄️  Database Access:${NC}"
echo -e "   ${GREEN}PostgreSQL:${NC}     docker-compose exec db psql -U postgres -d expense_tracker"
echo -e "   ${GREEN}Redis:${NC}          docker-compose exec redis redis-cli -a redis_password"
echo ""

echo -e "${CYAN}🛠️  Useful Commands:${NC}"
echo -e "   ${GREEN}View logs:${NC}      docker-compose logs -f"
echo -e "   ${GREEN}Stop services:${NC}  docker-compose down"
echo -e "   ${GREEN}Restart:${NC}        docker-compose restart"
echo -e "   ${GREEN}Run tests:${NC}      ./scripts/run_all_tests.sh"
echo ""

echo -e "${CYAN}🧪 Next Steps:${NC}"
echo -e "   1. Open your browser: ${GREEN}http://localhost:5173${NC}"
echo -e "   2. Create an account and start tracking expenses!"
echo -e "   3. Run E2E tests: ${GREEN}./scripts/run_all_tests.sh${NC}"
echo ""

# Optional: open browser
if [[ "$OSTYPE" == "darwin"* ]]; then
  read -p "Open browser automatically? (yes/no): " open_browser
  if [ "$open_browser" = "yes" ]; then
    open http://localhost:5173
    open http://localhost:8000/docs
  fi
fi

echo ""
echo -e "${GREEN}Happy expense tracking! 💰${NC}"
echo ""

