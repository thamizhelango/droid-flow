#!/usr/bin/env python3
"""
GELab-Zero Vision Agent Demo

Demonstrates the AI-powered vision agent controlling an Android emulator.

Usage:
    python -m src.examples.gelab_zero_demo
"""

import asyncio
import sys
sys.path.insert(0, '.')

from src.gelab_client.device import DeviceManager
from src.gelab_client.vision_agent import GELabZeroAgent
from src.gelab_client.tasks import Task


async def demo_basic_automation():
    """Demonstrate basic GELab-Zero automation."""
    print("""
╔══════════════════════════════════════════════════════════════════╗
║         🤖 GELab-Zero Vision Agent Demo                          ║
║                                                                   ║
║    AI-powered Android automation with screen understanding       ║
╚══════════════════════════════════════════════════════════════════╝
""")
    
    # Discover and connect to device
    print("📱 Discovering devices...")
    manager = DeviceManager()
    devices = await manager.discover_devices()
    
    if not devices:
        print("❌ No devices found!")
        print("   Make sure your Android emulator is running and ADB is connected.")
        print("   Run: adb devices")
        return
    
    device = devices[0]
    print(f"✅ Found device: {device.id}")
    
    # Connect to device
    await device.connect()
    print(f"✅ Connected to {device.id}")
    
    # Create GELab-Zero agent
    print("\n🧠 Initializing GELab-Zero Vision Agent...")
    agent = GELabZeroAgent(
        device=device,
        max_steps=10,
        step_delay=1.5
    )
    
    # Register step callback
    def on_step(step):
        status = "✅" if step.success else "❌"
        print(f"   {status} {step.action}: {step.description}")
    
    agent.on_step(on_step)
    
    # Demo tasks
    demo_tasks = [
        "Take a screenshot of the home screen",
        "Open the Settings app",
        "Scroll down the screen",
        "Press the back button",
        "Press the home button",
    ]
    
    print("\n" + "="*60)
    print("🎯 Running Demo Tasks")
    print("="*60)
    
    for i, task_desc in enumerate(demo_tasks, 1):
        print(f"\n📋 Task {i}: {task_desc}")
        print("-" * 50)
        
        task = Task(
            description=task_desc,
            device_id=device.id,
            timeout=60
        )
        
        result = await agent.execute_task(task)
        
        print(f"\n   Result: {'✅ Success' if result.success else '❌ Failed'}")
        print(f"   Duration: {result.duration_seconds:.2f}s")
        print(f"   Steps: {len(result.steps)}")
        
        if result.final_screenshot:
            print(f"   Screenshot: {result.final_screenshot}")
        
        if result.error:
            print(f"   Error: {result.error}")
        
        # Wait between tasks
        await asyncio.sleep(2)
    
    print("\n" + "="*60)
    print("🎉 Demo Complete!")
    print("="*60)


async def demo_interactive():
    """Interactive mode - enter tasks manually."""
    print("""
╔══════════════════════════════════════════════════════════════════╗
║         🤖 GELab-Zero Interactive Mode                           ║
║                                                                   ║
║    Enter natural language commands to control your Android       ║
║    Type 'quit' to exit                                           ║
╚══════════════════════════════════════════════════════════════════╝
""")
    
    # Setup
    manager = DeviceManager()
    devices = await manager.discover_devices()
    
    if not devices:
        print("❌ No devices found!")
        return
    
    device = devices[0]
    await device.connect()
    print(f"✅ Connected to {device.id}")
    
    agent = GELabZeroAgent(device=device, max_steps=10, step_delay=1.0)
    
    def on_step(step):
        status = "✅" if step.success else "❌"
        print(f"   {status} {step.action}: {step.description}")
    
    agent.on_step(on_step)
    
    print("\n📝 Example commands:")
    print("   - Open Settings")
    print("   - Take a screenshot")
    print("   - Scroll down")
    print("   - Press home button")
    print("   - Open Chrome and search for weather")
    print("")
    
    while True:
        try:
            command = input("\n🎯 Enter task (or 'quit'): ").strip()
            
            if command.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
            
            if not command:
                continue
            
            print(f"\n⏳ Executing: {command}")
            print("-" * 40)
            
            task = Task(description=command, device_id=device.id, timeout=60)
            result = await agent.execute_task(task)
            
            print(f"\n{'✅ Success' if result.success else '❌ Failed'} ({result.duration_seconds:.2f}s)")
            
            if result.error:
                print(f"   Error: {result.error}")
                
        except KeyboardInterrupt:
            print("\n\n👋 Interrupted. Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


async def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="GELab-Zero Vision Agent Demo")
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive mode"
    )
    
    args = parser.parse_args()
    
    if args.interactive:
        await demo_interactive()
    else:
        await demo_basic_automation()


if __name__ == "__main__":
    asyncio.run(main())

