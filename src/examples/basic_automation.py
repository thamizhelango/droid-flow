#!/usr/bin/env python3
"""
Basic Android Automation Example

Demonstrates fundamental operations with GELab-Zero:
- Device discovery and connection
- Simple tap and swipe operations
- Screenshot capture
- Text input
- Task execution

Usage:
    python -m src.examples.basic_automation
"""

import asyncio
import sys
sys.path.insert(0, '.')

from src.gelab_client import GELabClient, Task, Device


async def basic_device_operations():
    """Demonstrate basic device operations."""
    print("=" * 60)
    print("🔧 Basic Device Operations")
    print("=" * 60)
    
    # Create client in local mode (direct ADB control)
    client = GELabClient(local_mode=True)
    
    # List available devices
    print("\n📱 Discovering devices...")
    devices = await client.list_devices()
    
    if not devices:
        print("❌ No devices found! Please connect an Android device or start an emulator.")
        print("\nTips:")
        print("  - Run 'adb devices' to check ADB connectivity")
        print("  - Start Android Studio Emulator or Genymotion")
        print("  - Enable USB debugging on physical devices")
        return
    
    print(f"✅ Found {len(devices)} device(s):")
    for device in devices:
        print(f"   - {device.id}: {device.status.value}")
    
    # Connect to first device
    device = devices[0]
    print(f"\n🔗 Connecting to {device.id}...")
    
    await client.connect_device(device.id)
    print(f"✅ Connected! Device info:")
    
    if device.info:
        print(f"   Model: {device.info.model}")
        print(f"   Manufacturer: {device.info.manufacturer}")
        print(f"   Android Version: {device.info.android_version}")
        print(f"   Screen: {device.info.screen_resolution}")


async def screenshot_example():
    """Demonstrate screenshot capture."""
    print("\n" + "=" * 60)
    print("📸 Screenshot Capture")
    print("=" * 60)
    
    client = GELabClient(local_mode=True)
    devices = await client.list_devices()
    
    if not devices:
        print("❌ No devices available")
        return
    
    device = await client.connect_device(devices[0].id)
    
    print("\n📸 Capturing screenshot...")
    screenshot_bytes = await client.screenshot()
    
    # Save to file
    output_path = "/tmp/gelab_screenshot.png"
    with open(output_path, "wb") as f:
        f.write(screenshot_bytes)
    
    print(f"✅ Screenshot saved to: {output_path}")
    print(f"   Size: {len(screenshot_bytes)} bytes")


async def interaction_example():
    """Demonstrate touch interactions."""
    print("\n" + "=" * 60)
    print("👆 Touch Interactions")
    print("=" * 60)
    
    client = GELabClient(local_mode=True)
    devices = await client.list_devices()
    
    if not devices:
        print("❌ No devices available")
        return
    
    device = await client.connect_device(devices[0].id)
    
    print("\n📱 Performing interactions...")
    
    # Tap at center of screen (assuming 1080x1920)
    print("   - Tapping at (540, 960)...")
    await client.tap(540, 960)
    await asyncio.sleep(0.5)
    
    # Swipe up (scroll down)
    print("   - Swiping up...")
    await client.swipe(540, 1500, 540, 500, duration_ms=500)
    await asyncio.sleep(0.5)
    
    # Swipe down (scroll up)
    print("   - Swiping down...")
    await client.swipe(540, 500, 540, 1500, duration_ms=500)
    
    print("✅ Interactions completed!")


async def task_execution_example():
    """Demonstrate AI task execution."""
    print("\n" + "=" * 60)
    print("🤖 AI Task Execution")
    print("=" * 60)
    
    client = GELabClient(local_mode=True)
    devices = await client.list_devices()
    
    if not devices:
        print("❌ No devices available")
        return
    
    device = await client.connect_device(devices[0].id)
    
    # Create a task
    task = Task(
        description="Open the Settings app",
        device_id=device.id,
        timeout=60
    )
    
    print(f"\n📋 Task: {task.description}")
    print(f"   ID: {task.id}")
    print(f"   Device: {task.device_id}")
    print(f"   Timeout: {task.timeout}s")
    
    # Register progress callback
    def on_progress(task, step):
        print(f"   → {step.action}: {step.description}")
    
    client.on_progress(on_progress)
    
    print("\n⏳ Executing task...")
    result = await client.execute(task)
    
    print(f"\n{'✅' if result.success else '❌'} Task {'completed' if result.success else 'failed'}!")
    print(f"   Duration: {result.duration_seconds:.2f}s")
    print(f"   Steps: {len(result.steps)}")
    
    if result.error:
        print(f"   Error: {result.error}")
    
    if result.final_screenshot:
        print(f"   Screenshot: {result.final_screenshot}")


async def main():
    """Run all examples."""
    print("""
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║   🚀 GELab-Zero Basic Automation Examples                 ║
║                                                           ║
║   This script demonstrates fundamental operations         ║
║   for Android automation using GELab-Zero.                ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
""")
    
    try:
        await basic_device_operations()
        await screenshot_example()
        await interaction_example()
        await task_execution_example()
        
        print("\n" + "=" * 60)
        print("🎉 All examples completed!")
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())

