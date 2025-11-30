"""
API Routes for DroidFlow AI.

Defines all REST API endpoints for device management, task execution,
and integration with GELab-Zero vision agent and n8n orchestration.
"""

import asyncio
from datetime import datetime
from typing import Any, Optional
import httpx

from fastapi import APIRouter, HTTPException, Request, BackgroundTasks
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel, Field

from ..gelab_client.device import DeviceStatus
from ..gelab_client.tasks import Task, TaskStatus, TaskPriority, TaskResult


router = APIRouter(tags=["DroidFlow AI"])


# ===================
# Request/Response Models
# ===================

class DeviceConnectRequest(BaseModel):
    """Request to connect to a device."""
    device_id: str = Field(..., description="Device identifier (e.g., 'emulator-5554')")


class DeviceResponse(BaseModel):
    """Device information response."""
    id: str
    status: str
    model: Optional[str] = None
    android_version: Optional[str] = None
    screen_resolution: Optional[str] = None


class TaskCreateRequest(BaseModel):
    """Request to create a new task."""
    description: str = Field(..., description="Natural language task description")
    device_id: Optional[str] = Field(None, description="Target device ID")
    timeout: int = Field(120, description="Task timeout in seconds")
    priority: int = Field(2, description="Task priority (1=low, 4=urgent)")
    webhook_url: Optional[str] = Field(None, description="Webhook URL for completion notification")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class TaskResponse(BaseModel):
    """Task information response."""
    id: str
    description: str
    device_id: Optional[str]
    status: str
    priority: int
    created_at: str
    started_at: Optional[str]
    completed_at: Optional[str]
    duration: Optional[float]
    result: Optional[dict[str, Any]]


class TapRequest(BaseModel):
    """Request to tap on screen."""
    x: int = Field(..., description="X coordinate")
    y: int = Field(..., description="Y coordinate")


class SwipeRequest(BaseModel):
    """Request to perform swipe gesture."""
    start_x: int
    start_y: int
    end_x: int
    end_y: int
    duration_ms: int = Field(300, description="Swipe duration in milliseconds")


class InputTextRequest(BaseModel):
    """Request to input text."""
    text: str = Field(..., description="Text to input")


class KeyEventRequest(BaseModel):
    """Request to send key event."""
    keycode: str = Field(..., description="Android keycode (e.g., 'KEYCODE_HOME')")


# ===================
# Device Endpoints
# ===================

@router.get("/devices", summary="List all devices")
async def list_devices(request: Request) -> dict[str, Any]:
    """
    List all available Android devices.
    
    Returns a list of all discovered devices with their connection status.
    """
    device_manager = request.app.state.device_manager
    devices = await device_manager.discover_devices()
    
    return {
        "devices": [
            {
                "id": d.id,
                "status": d.status.value,
                "model": d.info.model if d.info else None,
                "android_version": d.info.android_version if d.info else None,
                "screen_resolution": d.info.screen_resolution if d.info else None
            }
            for d in devices
        ],
        "count": len(devices)
    }


@router.post("/devices/connect", summary="Connect to a device")
async def connect_device(
    request: Request,
    body: DeviceConnectRequest
) -> dict[str, Any]:
    """
    Connect to a specific Android device.
    
    Establishes connection and fetches device information.
    """
    device_manager = request.app.state.device_manager
    
    try:
        device = await device_manager.connect_device(body.device_id)
        return {
            "success": True,
            "device": {
                "id": device.id,
                "status": device.status.value,
                "model": device.info.model if device.info else None,
                "android_version": device.info.android_version if device.info else None,
                "screen_resolution": device.info.screen_resolution if device.info else None
            }
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/devices/{device_id}", summary="Get device info")
async def get_device(request: Request, device_id: str) -> dict[str, Any]:
    """Get information about a specific device."""
    device_manager = request.app.state.device_manager
    device = await device_manager.get_device(device_id)
    
    if not device:
        raise HTTPException(status_code=404, detail=f"Device {device_id} not found")
    
    return {
        "device": {
            "id": device.id,
            "status": device.status.value,
            "model": device.info.model if device.info else None,
            "android_version": device.info.android_version if device.info else None,
            "screen_resolution": device.info.screen_resolution if device.info else None,
            "connected_at": device.connected_at.isoformat() if device.connected_at else None,
            "last_activity": device.last_activity.isoformat() if device.last_activity else None
        }
    }


@router.get("/devices/{device_id}/screenshot", summary="Capture screenshot")
async def get_device_screenshot(request: Request, device_id: str) -> Response:
    """Capture and return a screenshot from the device."""
    device_manager = request.app.state.device_manager
    device = await device_manager.get_device(device_id)
    
    if not device:
        raise HTTPException(status_code=404, detail=f"Device {device_id} not found")
    
    if device.status != DeviceStatus.CONNECTED:
        raise HTTPException(status_code=400, detail=f"Device {device_id} is not connected")
    
    try:
        screenshot_path = await device.screenshot(f"/tmp/screenshot_{device_id}.png")
        with open(screenshot_path, "rb") as f:
            return Response(content=f.read(), media_type="image/png")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/devices/{device_id}/tap", summary="Tap on screen")
async def device_tap(
    request: Request,
    device_id: str,
    body: TapRequest
) -> dict[str, Any]:
    """Tap at specified coordinates on the device screen."""
    device_manager = request.app.state.device_manager
    device = await device_manager.get_device(device_id)
    
    if not device:
        raise HTTPException(status_code=404, detail=f"Device {device_id} not found")
    
    try:
        await device.tap(body.x, body.y)
        return {"success": True, "action": "tap", "x": body.x, "y": body.y}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/devices/{device_id}/swipe", summary="Swipe on screen")
async def device_swipe(
    request: Request,
    device_id: str,
    body: SwipeRequest
) -> dict[str, Any]:
    """Perform a swipe gesture on the device screen."""
    device_manager = request.app.state.device_manager
    device = await device_manager.get_device(device_id)
    
    if not device:
        raise HTTPException(status_code=404, detail=f"Device {device_id} not found")
    
    try:
        await device.swipe(
            body.start_x, body.start_y,
            body.end_x, body.end_y,
            body.duration_ms
        )
        return {"success": True, "action": "swipe"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/devices/{device_id}/input", summary="Input text")
async def device_input_text(
    request: Request,
    device_id: str,
    body: InputTextRequest
) -> dict[str, Any]:
    """Input text on the device."""
    device_manager = request.app.state.device_manager
    device = await device_manager.get_device(device_id)
    
    if not device:
        raise HTTPException(status_code=404, detail=f"Device {device_id} not found")
    
    try:
        await device.input_text(body.text)
        return {"success": True, "action": "input_text", "text": body.text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/devices/{device_id}/key", summary="Send key event")
async def device_key_event(
    request: Request,
    device_id: str,
    body: KeyEventRequest
) -> dict[str, Any]:
    """Send a key event to the device."""
    device_manager = request.app.state.device_manager
    device = await device_manager.get_device(device_id)
    
    if not device:
        raise HTTPException(status_code=404, detail=f"Device {device_id} not found")
    
    try:
        await device.press_key(body.keycode)
        return {"success": True, "action": "key_event", "keycode": body.keycode}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/devices/{device_id}/ui", summary="Get UI hierarchy")
async def get_ui_hierarchy(request: Request, device_id: str) -> dict[str, Any]:
    """Get the UI hierarchy XML from the device."""
    device_manager = request.app.state.device_manager
    device = await device_manager.get_device(device_id)
    
    if not device:
        raise HTTPException(status_code=404, detail=f"Device {device_id} not found")
    
    try:
        ui_xml = await device.get_ui_hierarchy()
        return {"success": True, "ui_hierarchy": ui_xml}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ===================
# Task Endpoints
# ===================

# Store tasks in memory (use database for production)
_tasks: dict[str, Task] = {}


async def send_webhook(webhook_url: str, task: Task):
    """Send task completion webhook."""
    try:
        async with httpx.AsyncClient() as client:
            await client.post(
                webhook_url,
                json=task.to_dict(),
                timeout=30
            )
    except Exception as e:
        print(f"Webhook failed: {e}")


async def execute_task_background(
    task: Task,
    gelab_client,
    webhook_url: Optional[str] = None
):
    """Execute task in background."""
    try:
        result = await gelab_client.execute(task)
        task.complete(result)
    except Exception as e:
        task.complete(TaskResult(success=False, error=str(e)))
    
    _tasks[task.id] = task
    
    if webhook_url:
        await send_webhook(webhook_url, task)


@router.post("/tasks", summary="Create and execute task")
async def create_task(
    request: Request,
    body: TaskCreateRequest,
    background_tasks: BackgroundTasks
) -> dict[str, Any]:
    """
    Create and execute an automation task.
    
    The task will be executed asynchronously. Use the returned task ID
    to check status via GET /tasks/{task_id}.
    """
    gelab_client = request.app.state.gelab_client
    
    # Get default device if not specified
    device_id = body.device_id
    if not device_id:
        device_manager = request.app.state.device_manager
        connected = device_manager.connected_devices
        if connected:
            device_id = connected[0].id
        else:
            raise HTTPException(
                status_code=400,
                detail="No device specified and no connected devices found"
            )
    
    task = Task(
        description=body.description,
        device_id=device_id,
        timeout=body.timeout,
        priority=TaskPriority(body.priority),
        webhook_url=body.webhook_url,
        metadata=body.metadata
    )
    
    _tasks[task.id] = task
    
    # Execute in background
    background_tasks.add_task(
        execute_task_background,
        task,
        gelab_client,
        body.webhook_url
    )
    
    return {
        "success": True,
        "task": {
            "id": task.id,
            "description": task.description,
            "device_id": task.device_id,
            "status": task.status.value,
            "created_at": task.created_at.isoformat()
        }
    }


@router.get("/tasks", summary="List all tasks")
async def list_tasks(
    request: Request,
    status: Optional[str] = None,
    limit: int = 50
) -> dict[str, Any]:
    """List all tasks, optionally filtered by status."""
    tasks = list(_tasks.values())
    
    if status:
        try:
            status_filter = TaskStatus(status)
            tasks = [t for t in tasks if t.status == status_filter]
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid status: {status}")
    
    # Sort by created_at descending
    tasks.sort(key=lambda t: t.created_at, reverse=True)
    tasks = tasks[:limit]
    
    return {
        "tasks": [t.to_dict() for t in tasks],
        "count": len(tasks)
    }


@router.get("/tasks/{task_id}", summary="Get task status")
async def get_task(request: Request, task_id: str) -> dict[str, Any]:
    """Get the current status and result of a task."""
    task = _tasks.get(task_id)
    
    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    
    return {"task": task.to_dict()}


@router.delete("/tasks/{task_id}", summary="Cancel task")
async def cancel_task(request: Request, task_id: str) -> dict[str, Any]:
    """Cancel a pending or running task."""
    task = _tasks.get(task_id)
    
    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    
    if task.is_finished:
        raise HTTPException(
            status_code=400,
            detail=f"Task {task_id} is already finished with status: {task.status.value}"
        )
    
    task.cancel()
    return {"cancelled": True, "task_id": task_id}


@router.get("/tasks/{task_id}/screenshot", summary="Get task screenshot")
async def get_task_screenshot(request: Request, task_id: str) -> Response:
    """Get the latest screenshot from a task."""
    task = _tasks.get(task_id)
    
    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    
    if not task.result or not task.result.final_screenshot:
        raise HTTPException(status_code=404, detail="No screenshot available for this task")
    
    try:
        with open(task.result.final_screenshot, "rb") as f:
            return Response(content=f.read(), media_type="image/png")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Screenshot file not found")


# ===================
# Utility Endpoints
# ===================

@router.post("/execute", summary="Quick task execution (n8n compatible)")
async def quick_execute(
    request: Request,
    background_tasks: BackgroundTasks
) -> dict[str, Any]:
    """
    Quick task execution endpoint for n8n integration.
    
    Accepts a simple JSON body with 'task' field.
    
    Example:
    ```json
    {"task": "Open Settings and navigate to Wi-Fi"}
    ```
    """
    body = await request.json()
    task_description = body.get("task")
    
    if not task_description:
        raise HTTPException(status_code=400, detail="'task' field is required")
    
    # Create task request
    task_request = TaskCreateRequest(
        description=task_description,
        device_id=body.get("device_id"),
        timeout=body.get("timeout", 120),
        webhook_url=body.get("webhook_url")
    )
    
    return await create_task(request, task_request, background_tasks)

