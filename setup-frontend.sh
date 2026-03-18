#!/bin/bash

echo "🚀 Setting up Messaging App Frontend..."
echo "======================================"

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js first."
    echo "Visit: https://nodejs.org/"
    exit 1
fi

# Check Node.js version
NODE_VERSION=$(node -v | cut -d'v' -f2)
REQUIRED_VERSION="14.0.0"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$NODE_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "❌ Node.js version $NODE_VERSION is too old. Please install Node.js 14 or higher."
    exit 1
fi

echo "✅ Node.js version $NODE_VERSION detected"

# Navigate to frontend directory
cd "$(dirname "$0")/frontend"

# Check if package.json exists
if [ ! -f "package.json" ]; then
    echo "❌ package.json not found in frontend directory"
    exit 1
fi

echo "📦 Installing dependencies..."
npm install

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully!"
    echo ""
    echo "🌐 Starting the development server..."
    echo "The frontend will be available at: http://localhost:3000"
    echo "Make sure the Django backend is running at: http://localhost:8000"
    echo ""
    echo "Press Ctrl+C to stop the server"
    echo "======================================"
    
    npm start
else
    echo "❌ Failed to install dependencies"
    exit 1
fi
