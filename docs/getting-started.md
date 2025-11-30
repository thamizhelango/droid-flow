# Getting Started with DroidFlow AI

This guide will help you set up and run your first Android automation with DroidFlow AI - the agentic AI platform combining GELab-Zero, n8n, and intelligent agents.

## Prerequisites

Before you begin, ensure you have:

- **Python 3.10+** installed
- **Android SDK** with ADB (Android Debug Bridge)
- An Android device or emulator with USB debugging enabled

### Installing ADB

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install android-tools-adb
```

**macOS:**
```bash
brew install android-platform-tools
```

**Windows:**
Download from [Android SDK Platform Tools](https://developer.android.com/studio/releases/platform-tools)

## Installation

### Option 1: From Source

```bash
# Clone the repository
git clone https://github.com/yourusername/droidflow-ai.git
cd droidflow-ai

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Option 2: Using Docker

```bash
# Clone and start with Docker
git clone https://github.com/yourusername/droidflow-ai.git
cd droidflow-ai
docker-compose up -d
```

## Setting Up Your Android Device

### For Physical Devices

1. Enable **Developer Options**:
   - Go to Settings → About phone
   - Tap "Build number" 7 times

2. Enable **USB Debugging**:
   - Go to Settings → Developer options
   - Enable "USB debugging"

3. Connect your device via USB and authorize the connection

### For Emulators

**Android Studio Emulator:**
```bash
# List available AVDs
emulator -list-avds

# Start an emulator
emulator -avd Pixel_6_API_33
```

**Genymotion:**
- Download from [genymotion.com](https://www.genymotion.com/)
- Create and start a virtual device

### Verify ADB Connection

```bash
adb devices
# Should show your device:
# List of devices attached
# emulator-5554   device
```

## Running Your First Automation

### Using the Python Client

```python
import asyncio
from droidflow import DroidFlowClient, Task

async def main():
    # Create client in local mode
    client = DroidFlowClient(local_mode=True)
    
    # List available devices
    devices = await client.list_devices()
    print(f"Found {len(devices)} device(s)")
    
    # Connect to first device
    device = await client.connect_device(devices[0].id)
    print(f"Connected to {device.id}")
    
    # Execute a simple task
    task = Task(
        description="Open the Settings app",
        device_id=device.id,
        timeout=60
    )
    
    result = await client.execute(task)
    print(f"Task completed: {result.success}")

asyncio.run(main())
```

### Using the API Server

1. Start the server:
```bash
python -m src.api.server
```

2. Execute a task via HTTP:
```bash
curl -X POST http://localhost:8080/api/v1/execute \
  -H "Content-Type: application/json" \
  -d '{"task": "Open Settings app"}'
```

### Using the CLI Examples

```bash
# Run basic automation example
python -m src.examples.basic_automation

# Run multi-device example
python -m src.examples.multi_device
```

## Quick Reference

### Common Tasks

```python
# Take a screenshot
screenshot = await client.screenshot()

# Tap at coordinates
await client.tap(540, 960)

# Swipe gesture
await client.swipe(540, 1500, 540, 500, duration_ms=300)

# Input text
await client.input_text("Hello World")
```

### Task Priorities

| Priority | Value | Description |
|----------|-------|-------------|
| LOW | 1 | Background tasks |
| NORMAL | 2 | Standard tasks |
| HIGH | 3 | Important tasks |
| URGENT | 4 | Critical tasks |

## Next Steps

- [Emulator Setup Guide](emulator-setup.md)
- [n8n Integration](n8n-integration.md)
- [API Reference](api-reference.md)
- [Multi-Agent Workflows](multi-agent.md)

## Troubleshooting

### Device Not Found

```bash
# Restart ADB server
adb kill-server
adb start-server
adb devices
```

### Permission Denied

```bash
# Add user to plugdev group (Linux)
sudo usermod -aG plugdev $USER
# Log out and back in
```

### Slow Performance

- Enable GPU acceleration in emulator
- Use fixed resolution (1080x1920)
- Close unnecessary background apps

## Getting Help

- Check [Troubleshooting Guide](troubleshooting.md)
- Open an issue on GitHub
- Join our Discord community

