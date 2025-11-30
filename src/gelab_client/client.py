"""
GELab-Zero Client

Main client class for interacting with the GELab-Zero API and managing Android automation.
"""

from typing import Any, Callable, Optional
import asyncio
import httpx
from datetime import datetime

from .device import Device, DeviceManager, DeviceStatus
from .tasks import Task, TaskResult, TaskStatus, TaskStep


class GELabClient:
    """
    Client for interacting with GELab-Zero Android automation framework.
    
    Can operate in two modes:
    1. API Mode: Connects to a running GELab-Zero server
    2. Local Mode: Directly controls devices via ADB
    
    Example:
        >>> client = GELabClient(host="localhost", port=8080)
        >>> device = await client.connect_device("emulator-5554")
        >>> result = await client.execute(Task(description="Open Settings"))
    """
    
    def __init__(
        self,
        host: str = "localhost",
        port: int = 8080,
        api_key: Optional[str] = None,
        adb_path: str = "adb",
        local_mode: bool = False,
        timeout: int = 30
    ):
        """
        Initialize the GELab-Zero client.
        
        Args:
            host: API server host
            port: API server port
            api_key: Optional API key for authentication
            adb_path: Path to ADB executable (for local mode)
            local_mode: If True, bypass API and control devices directly
            timeout: Default HTTP timeout in seconds
        """
        self.host = host
        self.port = port
        self.api_key = api_key
        self.local_mode = local_mode
        self.timeout = timeout
        
        self._base_url = f"http://{host}:{port}"
        self._device_manager = DeviceManager(adb_path=adb_path)
        self._http_client: Optional[httpx.AsyncClient] = None
        self._current_device: Optional[Device] = None
        
        # Callbacks
        self._on_task_progress: Optional[Callable[[Task, TaskStep], None]] = None
        self._on_task_complete: Optional[Callable[[Task, TaskResult], None]] = None
    
    async def __aenter__(self) -> "GELabClient":
        """Async context manager entry."""
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Async context manager exit."""
        await self.close()
    
    async def connect(self) -> None:
        """Initialize the client connection."""
        if not self.local_mode:
            headers = {}
            if self.api_key:
                headers["X-API-Key"] = self.api_key
            
            self._http_client = httpx.AsyncClient(
                base_url=self._base_url,
                headers=headers,
                timeout=self.timeout
            )
    
    async def close(self) -> None:
        """Close the client connection."""
        if self._http_client:
            await self._http_client.aclose()
            self._http_client = None
    
    # ==================
    # Device Operations
    # ==================
    
    async def list_devices(self) -> list[Device]:
        """
        List all available Android devices.
        
        Returns:
            List of discovered devices.
        """
        if self.local_mode:
            return await self._device_manager.discover_devices()
        
        response = await self._request("GET", "/api/v1/devices")
        devices = []
        for device_data in response.get("devices", []):
            device = Device(
                id=device_data["id"],
                status=DeviceStatus(device_data["status"])
            )
            devices.append(device)
        return devices
    
    async def connect_device(self, device_id: str) -> Device:
        """
        Connect to a specific Android device.
        
        Args:
            device_id: Device identifier (e.g., 'emulator-5554')
            
        Returns:
            Connected device instance.
        """
        if self.local_mode:
            device = await self._device_manager.connect_device(device_id)
            self._current_device = device
            return device
        
        response = await self._request(
            "POST", 
            "/api/v1/devices/connect",
            json={"device_id": device_id}
        )
        
        device = Device(
            id=response["device"]["id"],
            status=DeviceStatus(response["device"]["status"])
        )
        self._current_device = device
        return device
    
    async def get_device(self, device_id: str) -> Optional[Device]:
        """
        Get device information.
        
        Args:
            device_id: Device identifier
            
        Returns:
            Device instance or None if not found.
        """
        if self.local_mode:
            return await self._device_manager.get_device(device_id)
        
        response = await self._request("GET", f"/api/v1/devices/{device_id}")
        if response.get("device"):
            return Device(
                id=response["device"]["id"],
                status=DeviceStatus(response["device"]["status"])
            )
        return None
    
    # ==================
    # Task Operations
    # ==================
    
    async def execute(self, task: Task) -> TaskResult:
        """
        Execute an automation task.
        
        Args:
            task: Task to execute
            
        Returns:
            Task result with execution details.
        """
        if task.device_id is None and self._current_device:
            task.device_id = self._current_device.id
        
        if task.device_id is None:
            raise ValueError("No device specified for task execution")
        
        if self.local_mode:
            return await self._execute_local(task)
        
        return await self._execute_remote(task)
    
    async def _execute_local(self, task: Task) -> TaskResult:
        """Execute task locally using direct ADB control."""
        device = await self._device_manager.get_device(task.device_id)
        if not device or device.status != DeviceStatus.CONNECTED:
            return TaskResult(
                success=False,
                error=f"Device {task.device_id} is not connected"
            )
        
        task.start()
        steps: list[TaskStep] = []
        start_time = datetime.now()
        
        try:
            # This is a simplified execution - in real implementation,
            # this would use the AI model to understand the task and
            # generate appropriate steps
            
            # For demo purposes, we'll execute a simple task
            step = TaskStep(
                action="analyze",
                description="Analyzing task description",
                timestamp=datetime.now()
            )
            steps.append(step)
            
            if self._on_task_progress:
                self._on_task_progress(task, step)
            
            # Take initial screenshot
            screenshot_path = await device.screenshot(f"/tmp/gelab_{task.id}_initial.png")
            step = TaskStep(
                action="screenshot",
                description="Captured initial screen state",
                screenshot=screenshot_path,
                timestamp=datetime.now()
            )
            steps.append(step)
            
            if self._on_task_progress:
                self._on_task_progress(task, step)
            
            # Get UI hierarchy
            ui_hierarchy = await device.get_ui_hierarchy()
            step = TaskStep(
                action="ui_analysis",
                description="Extracted UI hierarchy",
                timestamp=datetime.now()
            )
            steps.append(step)
            
            # Execute completion
            final_screenshot = await device.screenshot(f"/tmp/gelab_{task.id}_final.png")
            
            duration = (datetime.now() - start_time).total_seconds()
            
            result = TaskResult(
                success=True,
                steps=steps,
                final_screenshot=final_screenshot,
                duration_seconds=duration
            )
            
            task.complete(result)
            
            if self._on_task_complete:
                self._on_task_complete(task, result)
            
            return result
            
        except asyncio.TimeoutError:
            task.timeout_task()
            return TaskResult(
                success=False,
                steps=steps,
                error=f"Task timed out after {task.timeout} seconds",
                duration_seconds=(datetime.now() - start_time).total_seconds()
            )
        except Exception as e:
            result = TaskResult(
                success=False,
                steps=steps,
                error=str(e),
                duration_seconds=(datetime.now() - start_time).total_seconds()
            )
            task.complete(result)
            return result
    
    async def _execute_remote(self, task: Task) -> TaskResult:
        """Execute task via remote API."""
        response = await self._request(
            "POST",
            "/api/v1/tasks",
            json={
                "description": task.description,
                "device_id": task.device_id,
                "timeout": task.timeout,
                "priority": task.priority.value,
                "webhook_url": task.webhook_url,
                "metadata": task.metadata
            }
        )
        
        task.id = response["task"]["id"]
        
        # Poll for completion
        while True:
            status_response = await self._request("GET", f"/api/v1/tasks/{task.id}")
            task_data = status_response["task"]
            task.status = TaskStatus(task_data["status"])
            
            if task.is_finished:
                break
            
            await asyncio.sleep(1)
        
        # Get final result
        result_data = task_data.get("result", {})
        return TaskResult(
            success=result_data.get("success", False),
            steps=[TaskStep(**s) for s in result_data.get("steps", [])],
            final_screenshot=result_data.get("final_screenshot"),
            extracted_data=result_data.get("extracted_data"),
            error=result_data.get("error"),
            duration_seconds=result_data.get("duration_seconds", 0)
        )
    
    async def create_task(self, task: Task) -> str:
        """
        Create a task without waiting for completion.
        
        Args:
            task: Task to create
            
        Returns:
            Task ID for status tracking.
        """
        if task.device_id is None and self._current_device:
            task.device_id = self._current_device.id
        
        response = await self._request(
            "POST",
            "/api/v1/tasks",
            json=task.to_dict()
        )
        
        return response["task"]["id"]
    
    async def get_task_status(self, task_id: str) -> Task:
        """
        Get the current status of a task.
        
        Args:
            task_id: Task identifier
            
        Returns:
            Task with current status.
        """
        response = await self._request("GET", f"/api/v1/tasks/{task_id}")
        return Task.from_dict(response["task"])
    
    async def cancel_task(self, task_id: str) -> bool:
        """
        Cancel a pending or running task.
        
        Args:
            task_id: Task identifier
            
        Returns:
            True if task was cancelled.
        """
        response = await self._request("DELETE", f"/api/v1/tasks/{task_id}")
        return response.get("cancelled", False)
    
    async def get_screenshot(self, task_id: str) -> bytes:
        """
        Get the latest screenshot from a task.
        
        Args:
            task_id: Task identifier
            
        Returns:
            Screenshot image bytes.
        """
        response = await self._http_client.get(f"/api/v1/tasks/{task_id}/screenshot")
        response.raise_for_status()
        return response.content
    
    # ==================
    # Callback Registration
    # ==================
    
    def on_progress(self, callback: Callable[[Task, TaskStep], None]) -> None:
        """Register a callback for task progress updates."""
        self._on_task_progress = callback
    
    def on_complete(self, callback: Callable[[Task, TaskResult], None]) -> None:
        """Register a callback for task completion."""
        self._on_task_complete = callback
    
    # ==================
    # Helper Methods
    # ==================
    
    async def _request(
        self,
        method: str,
        path: str,
        **kwargs
    ) -> dict[str, Any]:
        """Make an HTTP request to the API."""
        if not self._http_client:
            await self.connect()
        
        response = await self._http_client.request(method, path, **kwargs)
        response.raise_for_status()
        return response.json()
    
    # ==================
    # Convenience Methods
    # ==================
    
    async def tap(self, x: int, y: int, device_id: Optional[str] = None) -> None:
        """
        Tap at coordinates on a device.
        
        Args:
            x: X coordinate
            y: Y coordinate
            device_id: Optional device ID (uses current device if not specified)
        """
        device_id = device_id or (self._current_device.id if self._current_device else None)
        if not device_id:
            raise ValueError("No device specified")
        
        if self.local_mode:
            device = await self._device_manager.get_device(device_id)
            await device.tap(x, y)
        else:
            await self._request(
                "POST",
                f"/api/v1/devices/{device_id}/tap",
                json={"x": x, "y": y}
            )
    
    async def swipe(
        self,
        start_x: int,
        start_y: int,
        end_x: int,
        end_y: int,
        duration_ms: int = 300,
        device_id: Optional[str] = None
    ) -> None:
        """Perform a swipe gesture."""
        device_id = device_id or (self._current_device.id if self._current_device else None)
        if not device_id:
            raise ValueError("No device specified")
        
        if self.local_mode:
            device = await self._device_manager.get_device(device_id)
            await device.swipe(start_x, start_y, end_x, end_y, duration_ms)
        else:
            await self._request(
                "POST",
                f"/api/v1/devices/{device_id}/swipe",
                json={
                    "start_x": start_x,
                    "start_y": start_y,
                    "end_x": end_x,
                    "end_y": end_y,
                    "duration_ms": duration_ms
                }
            )
    
    async def input_text(self, text: str, device_id: Optional[str] = None) -> None:
        """Input text on a device."""
        device_id = device_id or (self._current_device.id if self._current_device else None)
        if not device_id:
            raise ValueError("No device specified")
        
        if self.local_mode:
            device = await self._device_manager.get_device(device_id)
            await device.input_text(text)
        else:
            await self._request(
                "POST",
                f"/api/v1/devices/{device_id}/input",
                json={"text": text}
            )
    
    async def screenshot(self, device_id: Optional[str] = None) -> bytes:
        """Capture a screenshot from a device."""
        device_id = device_id or (self._current_device.id if self._current_device else None)
        if not device_id:
            raise ValueError("No device specified")
        
        if self.local_mode:
            device = await self._device_manager.get_device(device_id)
            path = await device.screenshot(f"/tmp/gelab_screenshot_{device_id}.png")
            with open(path, "rb") as f:
                return f.read()
        else:
            response = await self._http_client.get(f"/api/v1/devices/{device_id}/screenshot")
            response.raise_for_status()
            return response.content


# Synchronous wrapper for convenience
class GELabClientSync:
    """Synchronous wrapper for GELabClient."""
    
    def __init__(self, *args, **kwargs):
        self._async_client = GELabClient(*args, **kwargs)
        self._loop = asyncio.new_event_loop()
    
    def __enter__(self):
        self._loop.run_until_complete(self._async_client.connect())
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self._loop.run_until_complete(self._async_client.close())
        self._loop.close()
    
    def _run(self, coro):
        return self._loop.run_until_complete(coro)
    
    def list_devices(self):
        return self._run(self._async_client.list_devices())
    
    def connect_device(self, device_id: str):
        return self._run(self._async_client.connect_device(device_id))
    
    def execute(self, task: Task):
        return self._run(self._async_client.execute(task))

