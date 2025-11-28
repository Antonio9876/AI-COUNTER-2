#!/bin/bash

# EdgeSight Analytics - Development Startup Script
# This script starts both the backend and frontend servers

echo "🚀 Starting EdgeSight Analytics..."
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get the script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check requirements
echo -e "${YELLOW}Checking requirements...${NC}"

if ! command_exists python3; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

if ! command_exists npm; then
    echo "❌ Node.js/npm is required but not installed."
    exit 1
fi

echo -e "${GREEN}✓ All requirements met${NC}"
echo ""

# Setup backend
echo -e "${BLUE}Setting up backend...${NC}"
cd "$SCRIPT_DIR/backend"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt -q

echo -e "${GREEN}✓ Backend ready${NC}"
echo ""

# Setup frontend
echo -e "${BLUE}Setting up frontend...${NC}"
cd "$SCRIPT_DIR/frontend"

# Install npm dependencies if node_modules doesn't exist
if [ ! -d "node_modules" ]; then
    echo "Installing npm dependencies..."
    npm install
fi

echo -e "${GREEN}✓ Frontend ready${NC}"
echo ""

# Start servers
echo -e "${BLUE}Starting servers...${NC}"
echo ""

# Start backend in background
cd "$SCRIPT_DIR/backend"
source venv/bin/activate
echo -e "${GREEN}→ Backend starting on http://localhost:8000${NC}"
python3 main.py &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 2

# Start frontend
cd "$SCRIPT_DIR/frontend"
echo -e "${GREEN}→ Frontend starting on http://localhost:5173${NC}"
echo ""
echo -e "${YELLOW}═══════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}  EdgeSight Analytics is running!${NC}"
echo -e "${YELLOW}═══════════════════════════════════════════════════════════${NC}"
echo ""
echo -e "  📊 Dashboard:  ${BLUE}http://localhost:5173${NC}"
echo -e "  🔌 API:        ${BLUE}http://localhost:8000${NC}"
echo -e "  📚 API Docs:   ${BLUE}http://localhost:8000/docs${NC}"
echo ""
echo -e "  Press ${YELLOW}Ctrl+C${NC} to stop all servers"
echo ""

# Handle cleanup on exit
cleanup() {
    echo ""
    echo -e "${YELLOW}Shutting down servers...${NC}"
    kill $BACKEND_PID 2>/dev/null
    echo -e "${GREEN}✓ Servers stopped${NC}"
    exit 0
}

trap cleanup SIGINT SIGTERM

# Start frontend (this will block)
npm run dev

# Cleanup when frontend exits
cleanup
