#!/bin/bash

# Start LifeOS Backend Server
# This script activates the virtual environment and starts the FastAPI server

cd "$(dirname "$0")"

echo "🚀 Starting LifeOS Backend Server..."
echo ""

# Activate virtual environment
source repo_src/backend/venv/bin/activate

# Start the backend
echo "📡 Backend starting at http://localhost:8000"
echo "📊 API Documentation: http://localhost:8000/docs"
echo ""

python -m repo_src.backend.main
