#!/bin/bash

# YouBGram - Quick Start Script
# This script helps you get started quickly

echo "================================================"
echo "   YouBGram - Quick Start"
echo "================================================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+"
    exit 1
fi

echo "✅ Python $(python3 --version) detected"

# Check if migrations are needed
if [ ! -f "db.sqlite3" ]; then
    echo ""
    echo "📦 Setting up database..."
    python3 manage.py migrate
    
    echo ""
    echo "👤 Create your admin account:"
    python3 manage.py createsuperuser
fi

# Check if frontend is built
if [ ! -d "frontend/build" ] || [ ! -f "frontend/build/index.html" ]; then
    echo ""
    echo "⚠️  Frontend not built yet."
    echo ""
    echo "To build the frontend, run:"
    echo "  cd frontend"
    echo "  npm install"
    echo "  npm run build"
    echo ""
    echo "For now, serving placeholder page..."
fi

echo ""
echo "================================================"
echo "   Starting YouBGram..."
echo "================================================"
echo ""
echo "🚀 Server will be available at:"
echo "   http://localhost:8000"
echo ""
echo "📱 Admin panel:"
echo "   http://localhost:8000/admin"
echo ""
echo "🔌 API endpoints:"
echo "   http://localhost:8000/api/"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the server
python3 manage.py runserver
