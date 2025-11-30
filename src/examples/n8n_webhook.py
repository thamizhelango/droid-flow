#!/usr/bin/env python3
"""
n8n Webhook Integration Example

Demonstrates integration with n8n workflow automation:
- HTTP API client usage
- Webhook callbacks
- Task status polling
- Error handling

Usage:
    # First start the GELab-Zero API server:
    python -m src.api.server
    
    # Then run this example:
    python -m src.examples.n8n_webhook
"""

import asyncio
import json
import sys
sys.path.insert(0, '.')

import httpx
from fastapi import FastAPI
import uvicorn


# Configuration
GELAB_API_URL = "http://localhost:8080"
WEBHOOK_PORT = 9090


# Simple webhook server to receive callbacks
webhook_app = FastAPI()
received_webhooks = []


@webhook_app.post("/webhook/gelab-callback")
async def webhook_callback(request):
    """Receive task completion webhook from GELab-Zero."""
    body = await request.json()
    received_webhooks.append(body)
    print(f"\n📥 Received webhook callback:")
    print(f"   Task ID: {body.get('id')}")
    print(f"   Status: {body.get('status')}")
    return {"received": True}


async def start_webhook_server():
    """Start the webhook server in background."""
    config = uvicorn.Config(
        webhook_app,
        host="0.0.0.0",
        port=WEBHOOK_PORT,
        log_level="warning"
    )
    server = uvicorn.Server(config)
    asyncio.create_task(server.serve())
    await asyncio.sleep(1)  # Wait for server to start


async def check_api_health():
    """Check if GELab-Zero API is running."""
    print("🔍 Checking GELab-Zero API health...")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{GELAB_API_URL}/health", timeout=5)
            if response.status_code == 200:
                print("✅ API is healthy")
                return True
        except httpx.ConnectError:
            pass
    
    print("❌ API is not running!")
    print(f"\n   Please start the API server first:")
    print(f"   python -m src.api.server")
    return False


async def list_devices_via_api():
    """List devices using the REST API."""
    print("\n📱 Listing devices via API...")
    
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{GELAB_API_URL}/api/v1/devices")
        data = response.json()
        
        print(f"   Found {data['count']} device(s):")
        for device in data['devices']:
            print(f"   - {device['id']}: {device['status']}")
        
        return data['devices']


async def create_task_via_api(description: str, device_id: str, webhook_url: str = None):
    """Create a task using the REST API."""
    print(f"\n📋 Creating task: {description}")
    
    payload = {
        "description": description,
        "device_id": device_id,
        "timeout": 60,
        "priority": 2
    }
    
    if webhook_url:
        payload["webhook_url"] = webhook_url
        print(f"   Webhook URL: {webhook_url}")
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{GELAB_API_URL}/api/v1/tasks",
            json=payload
        )
        data = response.json()
        
        task_id = data['task']['id']
        print(f"   Task ID: {task_id}")
        print(f"   Status: {data['task']['status']}")
        
        return task_id


async def poll_task_status(task_id: str, timeout: int = 60):
    """Poll task status until completion."""
    print(f"\n⏳ Polling task status...")
    
    async with httpx.AsyncClient() as client:
        start_time = asyncio.get_event_loop().time()
        
        while True:
            response = await client.get(f"{GELAB_API_URL}/api/v1/tasks/{task_id}")
            data = response.json()
            task = data['task']
            
            status = task['status']
            print(f"   Status: {status}")
            
            if status in ['completed', 'failed', 'cancelled', 'timeout']:
                return task
            
            elapsed = asyncio.get_event_loop().time() - start_time
            if elapsed > timeout:
                print("   ⚠️ Polling timeout")
                return task
            
            await asyncio.sleep(2)


async def quick_execute_api(task_description: str):
    """Use the quick execute endpoint (n8n compatible)."""
    print(f"\n⚡ Quick execute: {task_description}")
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{GELAB_API_URL}/api/v1/execute",
            json={"task": task_description}
        )
        data = response.json()
        
        print(f"   Task ID: {data['task']['id']}")
        return data['task']['id']


async def demonstrate_n8n_workflow():
    """Demonstrate a typical n8n workflow pattern."""
    print("""
╔═══════════════════════════════════════════════════════════╗
║   n8n Workflow Simulation                                 ║
║                                                           ║
║   This simulates how n8n would call the GELab-Zero API:   ║
║                                                           ║
║   1. n8n Schedule Trigger fires                           ║
║   2. HTTP Request node calls GELab API                    ║
║   3. Wait for completion or webhook callback              ║
║   4. Process results in n8n                               ║
╚═══════════════════════════════════════════════════════════╝
""")
    
    # Start webhook server
    print("🌐 Starting webhook server on port", WEBHOOK_PORT)
    await start_webhook_server()
    
    # List devices
    devices = await list_devices_via_api()
    
    if not devices:
        print("\n❌ No devices available")
        return
    
    device_id = devices[0]['id']
    webhook_url = f"http://localhost:{WEBHOOK_PORT}/webhook/gelab-callback"
    
    # Create task with webhook
    task_id = await create_task_via_api(
        description="Open Settings app and take a screenshot",
        device_id=device_id,
        webhook_url=webhook_url
    )
    
    # Poll for completion (or wait for webhook)
    task = await poll_task_status(task_id)
    
    print(f"\n📊 Final Result:")
    print(f"   Status: {task['status']}")
    
    if task.get('result'):
        result = task['result']
        print(f"   Success: {result.get('success')}")
        print(f"   Duration: {result.get('duration_seconds', 0):.2f}s")
        print(f"   Steps: {len(result.get('steps', []))}")
    
    # Check if webhook was received
    await asyncio.sleep(2)
    if received_webhooks:
        print(f"\n📥 Webhook callbacks received: {len(received_webhooks)}")


async def generate_n8n_workflow_json():
    """Generate a sample n8n workflow JSON."""
    print("\n📄 Generating n8n workflow JSON...")
    
    workflow = {
        "name": "GELab-Zero Android Automation",
        "nodes": [
            {
                "parameters": {
                    "rule": {
                        "interval": [{"field": "hours", "hoursInterval": 1}]
                    }
                },
                "id": "schedule-trigger",
                "name": "Schedule Trigger",
                "type": "n8n-nodes-base.scheduleTrigger",
                "position": [250, 300]
            },
            {
                "parameters": {
                    "method": "POST",
                    "url": f"{GELAB_API_URL}/api/v1/execute",
                    "sendBody": True,
                    "bodyParameters": {
                        "parameters": [
                            {
                                "name": "task",
                                "value": "Open Settings and capture current screen"
                            }
                        ]
                    },
                    "options": {}
                },
                "id": "http-request",
                "name": "Execute GELab Task",
                "type": "n8n-nodes-base.httpRequest",
                "position": [450, 300]
            },
            {
                "parameters": {
                    "amount": 5,
                    "unit": "seconds"
                },
                "id": "wait",
                "name": "Wait for Task",
                "type": "n8n-nodes-base.wait",
                "position": [650, 300]
            },
            {
                "parameters": {
                    "method": "GET",
                    "url": f"={GELAB_API_URL}/api/v1/tasks/{{{{$json.task.id}}}}",
                    "options": {}
                },
                "id": "get-status",
                "name": "Get Task Status",
                "type": "n8n-nodes-base.httpRequest",
                "position": [850, 300]
            }
        ],
        "connections": {
            "Schedule Trigger": {
                "main": [[{"node": "Execute GELab Task", "type": "main", "index": 0}]]
            },
            "Execute GELab Task": {
                "main": [[{"node": "Wait for Task", "type": "main", "index": 0}]]
            },
            "Wait for Task": {
                "main": [[{"node": "Get Task Status", "type": "main", "index": 0}]]
            }
        }
    }
    
    # Save workflow
    output_path = "n8n-workflows/android-automation-example.json"
    
    import os
    os.makedirs("n8n-workflows", exist_ok=True)
    
    with open(output_path, "w") as f:
        json.dump(workflow, f, indent=2)
    
    print(f"   ✅ Saved to: {output_path}")
    print(f"\n   Import this workflow into n8n:")
    print(f"   1. Open n8n dashboard")
    print(f"   2. Click 'Import from file'")
    print(f"   3. Select {output_path}")


async def main():
    """Run n8n integration examples."""
    print("""
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║   🚀 GELab-Zero n8n Integration Examples                  ║
║                                                           ║
║   Demonstrates REST API usage for n8n workflows           ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
""")
    
    # Check if API is running
    if not await check_api_health():
        return
    
    try:
        # Generate n8n workflow
        await generate_n8n_workflow_json()
        
        # Demonstrate workflow
        await demonstrate_n8n_workflow()
        
        print("\n" + "=" * 60)
        print("🎉 n8n integration examples completed!")
        print("=" * 60)
        
        print("""
📝 n8n Integration Tips:

1. HTTP Request Node
   - Use POST to /api/v1/execute for quick tasks
   - Use POST to /api/v1/tasks for more control
   
2. Webhook Node
   - Set webhook_url in task to receive callbacks
   - Use n8n's Webhook Trigger for event-driven flows
   
3. Polling Pattern
   - GET /api/v1/tasks/{id} to check status
   - Use n8n's Loop node for polling
   
4. Error Handling
   - Check task.status for 'failed' or 'timeout'
   - Use n8n's Error Trigger for failures
""")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())

