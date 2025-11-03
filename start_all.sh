#!/bin/bash

# Start Both LifeOS Backend and Frontend Servers
# This script starts both servers in separate terminal windows (macOS only)

cd "$(dirname "$0")"

echo "🚀 Starting LifeOS Complete Stack..."
echo ""

# Check if running on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "⚠️  This script is designed for macOS."
    echo "Please run start_backend.sh and start_frontend.sh manually in separate terminals."
    exit 1
fi

# Start backend in new terminal
echo "🔧 Starting backend server..."
osascript -e 'tell application "Terminal"
    do script "cd \"'"$(pwd)"'\" && ./start_backend.sh"
    activate
end tell'

sleep 2

# Start frontend in new terminal
echo "🎨 Starting frontend server..."
osascript -e 'tell application "Terminal"
    do script "cd \"'"$(pwd)"'\" && ./start_frontend.sh"
    activate
end tell'

echo ""
echo "✅ Both servers are starting!"
echo ""
echo "📡 Backend:  http://localhost:8000"
echo "🌐 Frontend: http://localhost:5173"
echo "📖 API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C in each terminal window to stop the servers."
