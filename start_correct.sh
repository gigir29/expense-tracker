#!/bin/bash

echo "🚀 Expense Tracker - Inicio Correcto"
echo "===================================="

# Detener procesos existentes
echo "🛑 Deteniendo procesos..."
pkill -f "uvicorn\|vite\|node.*dev" 2>/dev/null || true
sleep 3

# Limpiar variables de entorno problemáticas
unset DEBUG
unset LOG_LEVEL

# Configurar variables correctamente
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

echo "✅ Variables configuradas correctamente"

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
echo "📋 INSTRUCCIONES PASO A PASO:"
echo "============================="
echo ""
echo "1️⃣  BACKEND (Ejecuta en Terminal 1):"
echo "   cd backend"
echo "   source venv/bin/activate"
echo "   unset DEBUG"
echo "   export DATABASE_URL='sqlite+aiosqlite:///./expense_tracker.db'"
echo "   export SECRET_KEY='local-dev-key-12345'"
echo "   export DEBUG='true'"
echo "   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo "2️⃣  FRONTEND (Ejecuta en Terminal 2):"
echo "   cd frontend"
echo "   rm -rf node_modules/.vite"
echo "   VITE_API_BASE_URL=http://localhost:8000/api npm run dev"
echo ""
echo "3️⃣  VERIFICAR:"
echo "   - Backend: http://localhost:8000/docs"
echo "   - Frontend: http://localhost:5173"
echo ""
echo "💡 Si hay errores:"
echo "   - Revisa los logs en cada terminal"
echo "   - Asegúrate de que no haya variables DEBUG='WARN'"
echo "   - Limpia el cache del frontend si es necesario"
echo ""
