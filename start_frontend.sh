#!/bin/bash

# Start LifeOS Frontend Server
# This script starts the Vite development server

cd "$(dirname "$0")/repo_src/frontend"

echo "🎨 Starting LifeOS Frontend Server..."
echo ""

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    pnpm install
fi

echo "🌐 Frontend starting at http://localhost:5173"
echo ""

pnpm dev
