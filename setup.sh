#!/bin/bash

# RAG User Stories - Quick Start Script
# This script helps you get started quickly

set -e

echo "🚀 RAG User Stories - Quick Start"
echo "================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found!"
    echo "📝 Copying .env.example to .env..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env with your actual credentials!"
    echo "Required variables:"
    echo "  - MONGODB_URI"
    echo "  - TESTLEAF_USER_EMAIL"
    echo "  - TESTLEAF_AUTH_TOKEN"
    echo ""
    read -p "Press Enter after you've updated .env..."
fi

echo ""
echo "Step 1: Setting up Backend"
echo "=========================="
cd backend

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing Python dependencies..."
pip install -r requirements.txt -q

cd ..

echo ""
echo "Step 2: Setting up Frontend"
echo "=========================="
cd frontend

if [ ! -d "node_modules" ]; then
    echo "Installing Node dependencies..."
    npm install
fi

cd ..

echo ""
echo "✅ Setup Complete!"
echo ""
echo "📋 Next Steps:"
echo "============="
echo ""
echo "1. Make sure MongoDB Atlas is configured:"
echo "   - Database: rag_userstories"
echo "   - Collection: stories"
echo "   - Vector Search Index: user_stories_vector_index"
echo ""
echo "2. Start the backend (in a new terminal):"
echo "   cd backend"
echo "   source venv/bin/activate"
echo "   python main.py"
echo ""
echo "3. Ingest sample data (in another terminal):"
echo "   cd backend"
echo "   source venv/bin/activate"
echo "   python ingest_data.py"
echo ""
echo "4. Start the frontend (in another terminal):"
echo "   cd frontend"
echo "   npm start"
echo ""
echo "5. Open http://localhost:3000 in your browser"
echo ""
echo "🎉 Happy RAG-ing!"
