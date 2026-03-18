#!/bin/bash

echo "🚀 Starting Messaging Application (Backend + Frontend)"
echo "=================================================="

# Function to cleanup background processes
cleanup() {
    echo ""
    echo "🛑 Shutting down servers..."
    
    # Kill Django server
    if [ ! -z "$DJANGO_PID" ]; then
        kill $DJANGO_PID 2>/dev/null
        echo "✅ Django server stopped"
    fi
    
    # Kill Node.js server
    if [ ! -z "$NODE_PID" ]; then
        kill $NODE_PID 2>/dev/null
        echo "✅ Frontend server stopped"
    fi
    
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run setup first."
    exit 1
fi

# Start Django backend
echo "🔧 Starting Django backend server..."
source venv/bin/activate
python manage.py runserver 0.0.0.0:8000 &
DJANGO_PID=$!

# Wait a moment for Django to start
sleep 3

# Check if Django started successfully
if ! kill -0 $DJANGO_PID 2>/dev/null; then
    echo "❌ Failed to start Django server"
    exit 1
fi

echo "✅ Django backend running on http://localhost:8000"

# Check if frontend dependencies are installed
if [ ! -d "frontend/node_modules" ]; then
    echo "📦 Installing frontend dependencies..."
    cd frontend
    npm install
    cd ..
fi

# Start React frontend
echo "🌐 Starting React frontend server..."
cd frontend
npm start &
NODE_PID=$!
cd ..

# Wait a moment for Node to start
sleep 5

# Check if Node started successfully
if ! kill -0 $NODE_PID 2>/dev/null; then
    echo "❌ Failed to start frontend server"
    kill $DJANGO_PID 2>/dev/null
    exit 1
fi

echo "✅ React frontend running on http://localhost:3000"
echo ""
echo "🎉 Application is ready!"
echo "=========================="
echo "Frontend: http://localhost:3000"
echo "Backend API: http://localhost:8000/api"
echo "Admin Panel: http://localhost:8000/admin"
echo "API Docs: http://localhost:8000/api/docs"
echo ""
echo "Demo Accounts:"
echo "- Admin: admin / admin123"
echo "- Users: alice / alice123, bob / bob123"
echo ""
echo "Press Ctrl+C to stop both servers"
echo "=========================="

# Wait for either process to finish
wait
