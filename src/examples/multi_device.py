#!/usr/bin/env python3
"""
Multi-Device Automation Example

Demonstrates parallel control of multiple Android devices:
- Concurrent device discovery
- Parallel task execution
- Synchronized operations
- Load distribution

Usage:
    python -m src.examples.multi_device
"""

import asyncio
import sys
sys.path.insert(0, '.')

from src.gelab_client import GELabClient, Task


async def parallel_screenshots(client: GELabClient, device_ids: list[str]):
    """Capture screenshots from multiple devices in parallel."""
    print("\n📸 Capturing screenshots in parallel...")
    
    async def capture_one(device_id: str):
        screenshot = await client.screenshot(device_id=device_id)
        path = f"/tmp/screenshot_{device_id}.png"
        with open(path, "wb") as f:
            f.write(screenshot)
        return device_id, path
    
    results = await asyncio.gather(
        *[capture_one(did) for did in device_ids],
        return_exceptions=True
    )
    
    for result in results:
        if isinstance(result, Exception):
            print(f"   ❌ Error: {result}")
        else:
            device_id, path = result
            print(f"   ✅ {device_id} → {path}")


async def parallel_tasks(client: GELabClient, device_ids: list[str]):
    """Execute tasks on multiple devices in parallel."""
    print("\n🤖 Executing tasks in parallel...")
    
    tasks = [
        Task(
            description=f"Open Settings on device {i+1}",
            device_id=device_id,
            timeout=60
        )
        for i, device_id in enumerate(device_ids)
    ]
    
    async def execute_one(task: Task):
        result = await client.execute(task)
        return task.device_id, result
    
    results = await asyncio.gather(
        *[execute_one(task) for task in tasks],
        return_exceptions=True
    )
    
    for result in results:
        if isinstance(result, Exception):
            print(f"   ❌ Error: {result}")
        else:
            device_id, task_result = result
            status = "✅" if task_result.success else "❌"
            print(f"   {status} {device_id}: {task_result.duration_seconds:.2f}s")


async def synchronized_interaction(client: GELabClient, device_ids: list[str]):
    """Perform synchronized interactions across devices."""
    print("\n🔄 Synchronized tap on all devices...")
    
    # Tap at the same coordinates on all devices
    x, y = 540, 960
    
    await asyncio.gather(
        *[client.tap(x, y, device_id=did) for did in device_ids]
    )
    
    print(f"   ✅ Tapped at ({x}, {y}) on {len(device_ids)} devices")
    
    await asyncio.sleep(1)
    
    print("\n🔄 Synchronized swipe on all devices...")
    
    await asyncio.gather(
        *[client.swipe(540, 1500, 540, 500, 500, device_id=did) for did in device_ids]
    )
    
    print(f"   ✅ Swiped on {len(device_ids)} devices")


async def round_robin_tasks(client: GELabClient, device_ids: list[str]):
    """Distribute tasks across devices in round-robin fashion."""
    print("\n🎯 Round-robin task distribution...")
    
    task_descriptions = [
        "Check current time",
        "Open notification panel",
        "Take a screenshot",
        "Scroll down the screen",
        "Press home button",
        "Check battery level"
    ]
    
    # Distribute tasks
    device_tasks = {did: [] for did in device_ids}
    for i, desc in enumerate(task_descriptions):
        device_id = device_ids[i % len(device_ids)]
        device_tasks[device_id].append(desc)
    
    print("\n   Task distribution:")
    for device_id, tasks in device_tasks.items():
        print(f"   {device_id}:")
        for task in tasks:
            print(f"      - {task}")
    
    # Execute all tasks
    async def execute_device_tasks(device_id: str, task_descriptions: list[str]):
        results = []
        for desc in task_descriptions:
            task = Task(description=desc, device_id=device_id, timeout=30)
            result = await client.execute(task)
            results.append((desc, result))
        return device_id, results
    
    print("\n   Executing...")
    all_results = await asyncio.gather(
        *[execute_device_tasks(did, tasks) for did, tasks in device_tasks.items()],
        return_exceptions=True
    )
    
    print("\n   Results:")
    for result in all_results:
        if isinstance(result, Exception):
            print(f"   ❌ Error: {result}")
        else:
            device_id, task_results = result
            success_count = sum(1 for _, r in task_results if r.success)
            print(f"   {device_id}: {success_count}/{len(task_results)} tasks succeeded")


async def main():
    """Run multi-device examples."""
    print("""
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║   🚀 GELab-Zero Multi-Device Examples                     ║
║                                                           ║
║   Demonstrates parallel control of multiple devices       ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
""")
    
    client = GELabClient(local_mode=True)
    
    print("📱 Discovering devices...")
    devices = await client.list_devices()
    
    if len(devices) < 2:
        print(f"\n⚠️  Found only {len(devices)} device(s).")
        print("   Multi-device examples work best with 2+ devices.")
        print("\n   Tips for getting multiple devices:")
        print("   - Start multiple Android emulators")
        print("   - Use Genymotion for easy multi-instance")
        print("   - Connect multiple physical devices")
        
        if not devices:
            return
    
    device_ids = [d.id for d in devices]
    print(f"\n✅ Working with {len(device_ids)} device(s):")
    for did in device_ids:
        print(f"   - {did}")
    
    try:
        await parallel_screenshots(client, device_ids)
        await synchronized_interaction(client, device_ids)
        await parallel_tasks(client, device_ids)
        
        if len(device_ids) >= 2:
            await round_robin_tasks(client, device_ids)
        
        print("\n" + "=" * 60)
        print("🎉 Multi-device examples completed!")
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())

