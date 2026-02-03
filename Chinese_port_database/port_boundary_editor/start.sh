#!/bin/bash

# Port Boundary Editor - Startup Script

echo "🚢 Port Boundary Editor - Starting..."
echo ""

# Check if we're in the correct directory
if [ ! -f "backend/app.py" ]; then
    echo "❌ Error: Please run this script from the port_boundary_editor directory"
    exit 1
fi

# Check if venv exists, if not create it
if [ ! -d "backend/venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv backend/venv
fi

# Activate venv
echo "Activating virtual environment..."
source backend/venv/bin/activate

# Install dependencies
echo "📦 Checking dependencies..."
pip install -r backend/requirements.txt

# Start the backend server
echo ""
echo "🚀 Starting FastAPI backend on http://localhost:8000"
echo "   Press Ctrl+C to stop"
echo ""

python backend/app.py
