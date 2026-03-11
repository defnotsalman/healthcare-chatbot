#!/bin/bash
echo "╔══════════════════════════════════════════════════╗"
echo "║     🏥 MediCare AI Assistant - Startup Script    ║"
echo "╚══════════════════════════════════════════════════╝"
echo ""

# Start backend
echo "📦 Installing backend dependencies..."
cd backend
pip install flask flask-cors --break-system-packages -q
echo "✅ Backend dependencies installed"

echo ""
echo "🚀 Starting Flask backend on port 5000..."
python app.py &
BACKEND_PID=$!
echo "✅ Backend running (PID: $BACKEND_PID)"

cd ..

# Start frontend
echo ""
echo "📦 Installing frontend dependencies..."
cd frontend
npm install --silent
echo "✅ Frontend dependencies installed"

echo ""
echo "⚡ Starting Vite frontend on port 3000..."
npm run dev &
FRONTEND_PID=$!

echo ""
echo "╔══════════════════════════════════════════════════╗"
echo "║           ✅ ALL SYSTEMS RUNNING!                ║"
echo "║                                                  ║"
echo "║  🌐 Frontend:  http://localhost:3000             ║"
echo "║  🔧 Backend:   http://localhost:5000             ║"
echo "║  📊 Analytics: http://localhost:5000/api/analytics║"
echo "╚══════════════════════════════════════════════════╝"
echo ""
echo "Press Ctrl+C to stop all services"

wait
