#!/bin/bash
# DroidFlow AI - Complete Setup Script
# Run with: bash scripts/setup.sh

set -e

echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║         🤖 DroidFlow AI - Complete Setup                         ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Step 1: System Dependencies
echo -e "${YELLOW}📦 Step 1: Installing system dependencies...${NC}"
sudo apt update
sudo apt install -y android-tools-adb python3-venv python3-pip curl

# Step 2: Add user to plugdev group
echo -e "${YELLOW}👤 Step 2: Adding user to plugdev group...${NC}"
sudo usermod -aG plugdev $USER

# Step 3: Python Virtual Environment
echo -e "${YELLOW}🐍 Step 3: Setting up Python environment...${NC}"
cd "$(dirname "$0")/.."
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Step 4: Create directories
echo -e "${YELLOW}📁 Step 4: Creating directories...${NC}"
mkdir -p logs screenshots data models

# Step 5: Start ADB server
echo -e "${YELLOW}📱 Step 5: Starting ADB server...${NC}"
adb start-server

# Step 6: Copy environment file
if [ ! -f .env ]; then
    cp env.example .env 2>/dev/null || true
    echo -e "${GREEN}✅ Created .env file${NC}"
fi

echo ""
echo -e "${GREEN}╔══════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║         ✅ Setup Complete!                                        ║${NC}"
echo -e "${GREEN}╚══════════════════════════════════════════════════════════════════╝${NC}"
echo ""
echo "To start DroidFlow AI:"
echo "  cd $(pwd)"
echo "  source venv/bin/activate"
echo "  python -m src.api.server"
echo ""
echo "Or use the start script:"
echo "  bash scripts/start.sh"
echo ""
echo "API will be available at: http://localhost:8080"
echo "Swagger docs at: http://localhost:8080/docs"
echo ""
echo "⚠️  Note: You may need to log out and back in for group changes to take effect."

