#!/bin/bash
# DroidFlow AI - Docker Installation Script
# Run with: bash scripts/install-docker.sh

set -e

echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║         🐳 Installing Docker                                     ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check if Docker is already installed
if command -v docker &> /dev/null; then
    echo -e "${GREEN}✅ Docker is already installed:${NC}"
    docker --version
    echo ""
    read -p "Do you want to reinstall? (y/N): " reinstall
    if [[ ! "$reinstall" =~ ^[Yy]$ ]]; then
        echo "Skipping Docker installation."
        exit 0
    fi
fi

echo -e "${YELLOW}📦 Step 1: Removing old Docker versions...${NC}"
sudo apt-get remove -y docker docker-engine docker.io containerd runc 2>/dev/null || true

echo -e "${YELLOW}📦 Step 2: Installing prerequisites...${NC}"
sudo apt-get update
sudo apt-get install -y ca-certificates curl gnupg lsb-release

echo -e "${YELLOW}🔑 Step 3: Adding Docker's GPG key...${NC}"
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

echo -e "${YELLOW}📋 Step 4: Adding Docker repository...${NC}"
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

echo -e "${YELLOW}🐳 Step 5: Installing Docker...${NC}"
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

echo -e "${YELLOW}👤 Step 6: Adding user to docker group...${NC}"
sudo usermod -aG docker $USER

echo -e "${YELLOW}🚀 Step 7: Starting Docker service...${NC}"
sudo systemctl start docker
sudo systemctl enable docker

echo ""
echo -e "${GREEN}╔══════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║         ✅ Docker Installation Complete!                         ║${NC}"
echo -e "${GREEN}╚══════════════════════════════════════════════════════════════════╝${NC}"
echo ""
docker --version
docker compose version
echo ""
echo "⚠️  IMPORTANT: Log out and back in for group changes to take effect!"
echo ""
echo "Then test with:"
echo "  docker run hello-world"
echo ""
echo "To start Android emulator in Docker:"
echo "  docker run -d -p 5555:5555 -p 6080:6080 budtmo/docker-android:emulator_13.0"
echo "  adb connect localhost:5555"


