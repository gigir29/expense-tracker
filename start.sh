#!/bin/bash

# 🚀 Expense Tracker - Script de Inicio Unificado
# ===============================================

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
echo -e "${MAGENTA}║        💰 Expense Tracker - Inicio          ║${NC}"
echo -e "${MAGENTA}║                                              ║${NC}"
echo -e "${MAGENTA}╚══════════════════════════════════════════════╝${NC}"
echo ""

# Función para mostrar opciones
show_options() {
    echo -e "${CYAN}Selecciona el modo de inicio:${NC}"
    echo ""
    echo -e "  ${GREEN}1)${NC} 🐳 Docker (Recomendado - Producción/Desarrollo)"
    echo -e "     - PostgreSQL + Redis + Backend + Frontend"
    echo -e "     - Configuración completa y automática"
    echo ""
    echo -e "  ${GREEN}2)${NC} 💻 Desarrollo Local (SQLite)"
    echo -e "     - Solo Backend + Frontend"
    echo -e "     - Base de datos SQLite"
    echo -e "     - Requiere configuración manual"
    echo ""
    echo -e "  ${GREEN}3)${NC} 🧪 Solo Testing"
    echo -e "     - Ejecutar tests completos"
    echo ""
    echo -e "  ${GREEN}4)${NC} ❌ Salir"
    echo ""
}

# Función para desarrollo local
start_local_dev() {
    echo -e "${BLUE}🚀 Iniciando desarrollo local...${NC}"
    echo ""
    
    # Detener procesos existentes
    echo "🛑 Deteniendo procesos existentes..."
    pkill -f "uvicorn\|vite\|node.*dev" 2>/dev/null || true
    sleep 2
    
    # Limpiar variables problemáticas
    unset DEBUG
    unset LOG_LEVEL
    
    # Configurar variables
    export DATABASE_URL="sqlite+aiosqlite:///./expense_tracker.db"
    export SECRET_KEY="local-dev-key-12345"
    export REDIS_URL="redis://localhost:6379/0"
    export ENVIRONMENT="development"
    export DEBUG="true"
    export SMTP_ENABLED="false"
    export CORS_ORIGINS='["http://localhost:5173"]'
    export JWT_SECRET_KEY="local-jwt-key-12345"
    export JWT_ALGORITHM="HS256"
    export JWT_ACCESS_TOKEN_EXPIRE_MINUTES="30"
    
    echo "✅ Variables configuradas"
    
    # Verificar puertos
    echo "🔍 Verificando puertos..."
    if lsof -i :8000 > /dev/null 2>&1; then
        echo "❌ Puerto 8000 ocupado - liberando..."
        lsof -ti:8000 | xargs kill -9 2>/dev/null || true
        sleep 2
    fi
    
    if lsof -i :5173 > /dev/null 2>&1; then
        echo "❌ Puerto 5173 ocupado - liberando..."
        lsof -ti:5173 | xargs kill -9 2>/dev/null || true
        sleep 2
    fi
    
    echo "✅ Puertos liberados"
    
    echo ""
    echo -e "${CYAN}📋 INSTRUCCIONES PASO A PASO:${NC}"
    echo "============================="
    echo ""
    echo -e "${GREEN}1️⃣  BACKEND (Ejecuta en Terminal 1):${NC}"
    echo "   cd backend"
    echo "   source venv/bin/activate"
    echo "   unset DEBUG"
    echo "   export DATABASE_URL='sqlite+aiosqlite:///./expense_tracker.db'"
    echo "   export SECRET_KEY='local-dev-key-12345'"
    echo "   export DEBUG='true'"
    echo "   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
    echo ""
    echo -e "${GREEN}2️⃣  FRONTEND (Ejecuta en Terminal 2):${NC}"
    echo "   cd frontend"
    echo "   rm -rf node_modules/.vite"
    echo "   VITE_API_BASE_URL=http://localhost:8000/api npm run dev"
    echo ""
    echo -e "${GREEN}3️⃣  VERIFICAR:${NC}"
    echo "   - Backend: http://localhost:8000/docs"
    echo "   - Frontend: http://localhost:5173"
    echo ""
    echo -e "${YELLOW}💡 Si hay errores:${NC}"
    echo "   - Revisa los logs en cada terminal"
    echo "   - Asegúrate de que no haya variables DEBUG='WARN'"
    echo "   - Limpia el cache del frontend si es necesario"
    echo ""
}

# Función para Docker
start_docker() {
    echo -e "${BLUE}🐳 Iniciando con Docker...${NC}"
    echo ""
    
    # Verificar Docker
    if ! docker info > /dev/null 2>&1; then
        echo -e "${RED}❌ Docker no está ejecutándose${NC}"
        echo "Por favor inicia Docker Desktop y vuelve a intentar"
        exit 1
    fi
    
    # Ejecutar quick_start.sh
    if [ -f "scripts/quick_start.sh" ]; then
        chmod +x scripts/quick_start.sh
        ./scripts/quick_start.sh
    else
        echo -e "${RED}❌ scripts/quick_start.sh no encontrado${NC}"
        exit 1
    fi
}

# Función para testing
run_tests() {
    echo -e "${BLUE}🧪 Ejecutando tests...${NC}"
    echo ""
    
    if [ -f "scripts/run_all_tests.sh" ]; then
        chmod +x scripts/run_all_tests.sh
        ./scripts/run_all_tests.sh
    else
        echo -e "${RED}❌ scripts/run_all_tests.sh no encontrado${NC}"
        exit 1
    fi
}

# Menú principal
while true; do
    show_options
    read -p "Selecciona una opción (1-4): " choice
    
    case $choice in
        1)
            start_docker
            break
            ;;
        2)
            start_local_dev
            break
            ;;
        3)
            run_tests
            break
            ;;
        4)
            echo -e "${YELLOW}👋 ¡Hasta luego!${NC}"
            exit 0
            ;;
        *)
            echo -e "${RED}❌ Opción inválida. Por favor selecciona 1-4.${NC}"
            echo ""
            ;;
    esac
done

echo ""
echo -e "${GREEN}🎉 ¡Proceso completado!${NC}"
echo ""
