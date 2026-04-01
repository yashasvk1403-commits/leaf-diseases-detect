#!/bin/bash
# Smart Agriculture & Leaf Disease Detection System - Startup Script

echo "=========================================="
echo "🌿 Smart Agriculture & Leaf Disease"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Navigate to project directory
cd "$(dirname "$0")" || exit

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Virtual environment not found. Creating one...${NC}"
    python3 -m venv venv
fi

# Activate virtual environment
echo -e "${BLUE}Activating virtual environment...${NC}"
source venv/bin/activate

# Install/update requirements
echo -e "${BLUE}Checking dependencies...${NC}"
pip install -q -r requirements.txt

# Clear any previous server instances
echo -e "${BLUE}Clearing previous server instances...${NC}"
pkill -f "uvicorn app_unified" 2>/dev/null || true
sleep 1

# Start the application
echo ""
echo -e "${GREEN}Starting application...${NC}"
echo -e "${GREEN}To access the app, open your browser to:${NC}"
echo -e "${BLUE}http://localhost:8001${NC}"
echo ""
echo -e "${YELLOW}API Documentation:${NC}"
echo -e "${BLUE}http://localhost:8001/docs${NC}"
echo ""
echo -e "${YELLOW}Press CTRL+C to stop the server${NC}"
echo ""

uvicorn app_unified:app --reload --host 0.0.0.0 --port 8001
