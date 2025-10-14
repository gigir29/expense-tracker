#!/bin/bash

echo "🚀 Starting Expense Tracker Application..."

# Kill any existing processes
echo "🧹 Cleaning up existing processes..."
pkill -f "uvicorn" 2>/dev/null || true
pkill -f "vite" 2>/dev/null || true
sleep 2

# Start Backend
echo "🔧 Starting Backend..."
cd backend
source venv/bin/activate
unset DEBUG
export DEBUG='true'
export DATABASE_URL='sqlite+aiosqlite:///./expense_tracker.db'
export SECRET_KEY='local-dev-key'
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
cd ..

# Wait for backend to start
echo "⏳ Waiting for backend to start..."
sleep 5

# Check if backend is running
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ Backend is running on http://localhost:8000"
else
    echo "❌ Backend failed to start"
    kill $BACKEND_PID 2>/dev/null || true
    exit 1
fi

# Start Frontend
echo "🎨 Starting Frontend..."
cd frontend
export VITE_API_BASE_URL='http://localhost:8000/api'
npm run dev &
FRONTEND_PID=$!
cd ..

# Wait for frontend to start
echo "⏳ Waiting for frontend to start..."
sleep 5

# Check if frontend is running
if curl -s http://localhost:5173 > /dev/null; then
    echo "✅ Frontend is running on http://localhost:5173"
    echo ""
    echo "🎉 Application is ready!"
    echo "📱 Frontend: http://localhost:5173"
    echo "🔧 Backend API: http://localhost:8000/docs"
    echo "❤️  Health Check: http://localhost:8000/health"
    echo ""
    echo "Press Ctrl+C to stop both services"
    
    # Wait for user interrupt
    trap 'echo ""; echo "🛑 Stopping services..."; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true; exit 0' INT
    wait
else
    echo "❌ Frontend failed to start"
    kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true
    exit 1
fi
