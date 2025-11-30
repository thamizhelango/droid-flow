#!/bin/bash
# DroidFlow AI - Android Emulator Setup Script
# This script helps set up an Android emulator for testing

set -e

echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║         📱 Android Emulator Setup Options                        ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

echo "Choose an emulator option:"
echo ""
echo -e "${CYAN}1. Waydroid (Recommended for Linux - Fastest)${NC}"
echo "   - Runs Android in a container"
echo "   - Best performance on Linux"
echo "   - Install: curl https://repo.waydro.id | sudo bash && sudo apt install waydroid"
echo ""
echo -e "${CYAN}2. Android Studio Emulator (Official)${NC}"
echo "   - Full Android emulator"
echo "   - Download: https://developer.android.com/studio"
echo ""
echo -e "${CYAN}3. Genymotion (Best for Production)${NC}"
echo "   - High-quality Android emulator"
echo "   - Download: https://www.genymotion.com/download/"
echo ""
echo -e "${CYAN}4. Docker Android (For CI/CD)${NC}"
echo "   - Run Android in Docker"
echo "   - docker run -d -p 5554:5554 -p 5555:5555 budtmo/docker-android:emulator_13.0"
echo ""

read -p "Enter option (1-4) or 'q' to quit: " choice

case $choice in
    1)
        echo ""
        echo -e "${YELLOW}Installing Waydroid...${NC}"
        curl https://repo.waydro.id | sudo bash
        sudo apt install -y waydroid
        sudo waydroid init
        echo ""
        echo -e "${GREEN}✅ Waydroid installed!${NC}"
        echo "Start with: waydroid session start"
        echo "Connect ADB: adb connect 192.168.240.112:5555"
        ;;
    2)
        echo ""
        echo "Opening Android Studio download page..."
        xdg-open "https://developer.android.com/studio" 2>/dev/null || echo "Visit: https://developer.android.com/studio"
        ;;
    3)
        echo ""
        echo "Opening Genymotion download page..."
        xdg-open "https://www.genymotion.com/download/" 2>/dev/null || echo "Visit: https://www.genymotion.com/download/"
        ;;
    4)
        echo ""
        echo -e "${YELLOW}Starting Docker Android Emulator...${NC}"
        docker run -d --name android-emulator \
            -p 5554:5554 \
            -p 5555:5555 \
            -p 6080:6080 \
            -e EMULATOR_DEVICE="Samsung Galaxy S10" \
            budtmo/docker-android:emulator_13.0
        echo ""
        echo -e "${GREEN}✅ Docker Android started!${NC}"
        echo "Web VNC: http://localhost:6080"
        echo "Connect ADB: adb connect localhost:5555"
        ;;
    *)
        echo "Exiting..."
        exit 0
        ;;
esac

