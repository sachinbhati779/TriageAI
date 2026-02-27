#!/bin/bash

# Triage AI - Unified Startup Script
echo "🌟 Starting Triage AI Enterprise Engine..."

# Kill any existing node/python servers on these ports
echo "Cleaning up old processes..."
lsof -ti:3000 | xargs kill -9 2>/dev/null
lsof -ti:8000 | xargs kill -9 2>/dev/null

# Start Backend in background
echo "🚀 Starting Backend API on port 8000..."
cd backend
source venv/bin/activate
uvicorn app.main:app --port 8000 --reload > /dev/null 2>&1 &
BACKEND_PID=$!
cd ..

# Start Frontend
echo "💻 Starting Frontend UI on port 3000..."
cd frontend
npm run dev > /dev/null 2>&1 &
FRONTEND_PID=$!
cd ..

echo ""
echo "========================================================"
echo "✅ TRIAGE AI IS RUNNING!"
echo "========================================================"
echo ""
echo "🔗 MAIN WORKING LINK: http://localhost:3000"
echo ""
echo "(Press Ctrl+C to stop both servers)"

# Wait for user interrupt to kill both
trap "echo 'Stopping servers...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" SIGINT SIGTERM

wait
