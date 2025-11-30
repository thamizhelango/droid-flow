#!/bin/bash
# DroidFlow AI - Start Server Script
# Run with: bash scripts/start.sh

cd "$(dirname "$0")/.."

echo "🤖 Starting DroidFlow AI..."
echo ""

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "❌ Virtual environment not found. Run setup.sh first:"
    echo "   bash scripts/setup.sh"
    exit 1
fi

# Check ADB
if command -v adb &> /dev/null; then
    echo "📱 ADB Status:"
    adb devices
    echo ""
else
    echo "⚠️  ADB not found. Device operations will fail."
    echo "   Install with: sudo apt install android-tools-adb"
    echo ""
fi

# Start server
echo "🚀 Starting API server on http://localhost:8080"
echo "📚 Swagger docs: http://localhost:8080/docs"
echo ""
echo "Press Ctrl+C to stop"
echo ""

python -m src.api.server

