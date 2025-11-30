"""
Tests for GELab-Zero Client
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
import asyncio

from src.gelab_client import GELabClient, Task, TaskResult, TaskStatus
from src.gelab_client.device import Device, DeviceStatus, DeviceManager


class TestDevice:
    """Tests for Device class."""
    
    def test_device_creation(self):
        """Test basic device creation."""
        device = Device(id="emulator-5554")
        
        assert device.id == "emulator-5554"
        assert device.status == DeviceStatus.DISCONNECTED
        assert device.info is None
        assert device.connected_at is not None
    
    def test_device_status_enum(self):
        """Test device status values."""
        assert DeviceStatus.CONNECTED.value == "connected"
        assert DeviceStatus.DISCONNECTED.value == "disconnected"
        assert DeviceStatus.UNAUTHORIZED.value == "unauthorized"
        assert DeviceStatus.OFFLINE.value == "offline"
        assert DeviceStatus.BUSY.value == "busy"
    
    @pytest.mark.asyncio
    async def test_device_connect_success(self):
        """Test successful device connection."""
        device = Device(id="emulator-5554")
        
        with patch.object(device, '_run_adb_command', new_callable=AsyncMock) as mock_adb:
            mock_adb.return_value = "emulator-5554\tdevice"
            
            result = await device.connect()
            
            assert result is True
            assert device.status == DeviceStatus.CONNECTED
    
    @pytest.mark.asyncio
    async def test_device_connect_failure(self):
        """Test device connection failure."""
        device = Device(id="nonexistent-device")
        
        with patch.object(device, '_run_adb_command', new_callable=AsyncMock) as mock_adb:
            mock_adb.return_value = ""
            
            result = await device.connect()
            
            assert result is False
            assert device.status == DeviceStatus.DISCONNECTED
    
    @pytest.mark.asyncio
    async def test_device_screenshot(self):
        """Test screenshot capture."""
        device = Device(id="emulator-5554")
        device.status = DeviceStatus.CONNECTED
        
        with patch.object(device, '_run_adb_command', new_callable=AsyncMock) as mock_adb:
            mock_adb.return_value = ""
            
            path = await device.screenshot("/tmp/test.png")
            
            assert path == "/tmp/test.png"
            assert mock_adb.call_count == 2  # screencap + pull
    
    @pytest.mark.asyncio
    async def test_device_tap(self):
        """Test tap operation."""
        device = Device(id="emulator-5554")
        device.status = DeviceStatus.CONNECTED
        
        with patch.object(device, '_run_adb_command', new_callable=AsyncMock) as mock_adb:
            mock_adb.return_value = ""
            
            await device.tap(100, 200)
            
            mock_adb.assert_called_once()
            args = mock_adb.call_args[0][0]
            assert "input" in args
            assert "tap" in args
            assert "100" in args
            assert "200" in args
    
    @pytest.mark.asyncio
    async def test_device_swipe(self):
        """Test swipe operation."""
        device = Device(id="emulator-5554")
        device.status = DeviceStatus.CONNECTED
        
        with patch.object(device, '_run_adb_command', new_callable=AsyncMock) as mock_adb:
            mock_adb.return_value = ""
            
            await device.swipe(100, 200, 300, 400, 500)
            
            mock_adb.assert_called_once()
            args = mock_adb.call_args[0][0]
            assert "swipe" in args
    
    @pytest.mark.asyncio
    async def test_device_input_text(self):
        """Test text input."""
        device = Device(id="emulator-5554")
        device.status = DeviceStatus.CONNECTED
        
        with patch.object(device, '_run_adb_command', new_callable=AsyncMock) as mock_adb:
            mock_adb.return_value = ""
            
            await device.input_text("Hello World")
            
            mock_adb.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_device_not_connected_error(self):
        """Test error when device not connected."""
        device = Device(id="emulator-5554")
        # Device is DISCONNECTED by default
        
        with pytest.raises(ConnectionError):
            await device.tap(100, 200)


class TestTask:
    """Tests for Task class."""
    
    def test_task_creation(self):
        """Test basic task creation."""
        task = Task(
            description="Open Settings",
            device_id="emulator-5554"
        )
        
        assert task.description == "Open Settings"
        assert task.device_id == "emulator-5554"
        assert task.status == TaskStatus.PENDING
        assert task.timeout == 120  # default
        assert task.id is not None
    
    def test_task_start(self):
        """Test starting a task."""
        task = Task(description="Test task")
        
        task.start()
        
        assert task.status == TaskStatus.RUNNING
        assert task.started_at is not None
    
    def test_task_complete_success(self):
        """Test completing a task successfully."""
        task = Task(description="Test task")
        task.start()
        
        result = TaskResult(success=True)
        task.complete(result)
        
        assert task.status == TaskStatus.COMPLETED
        assert task.completed_at is not None
        assert task.result == result
    
    def test_task_complete_failure(self):
        """Test completing a task with failure."""
        task = Task(description="Test task")
        task.start()
        
        result = TaskResult(success=False, error="Something went wrong")
        task.complete(result)
        
        assert task.status == TaskStatus.FAILED
        assert task.result.error == "Something went wrong"
    
    def test_task_cancel(self):
        """Test cancelling a task."""
        task = Task(description="Test task")
        
        task.cancel()
        
        assert task.status == TaskStatus.CANCELLED
    
    def test_task_timeout(self):
        """Test task timeout."""
        task = Task(description="Test task", timeout=30)
        
        task.timeout_task()
        
        assert task.status == TaskStatus.TIMEOUT
        assert "timed out" in task.result.error
    
    def test_task_is_finished(self):
        """Test checking if task is finished."""
        task = Task(description="Test task")
        
        assert task.is_finished is False
        
        task.status = TaskStatus.COMPLETED
        assert task.is_finished is True
        
        task.status = TaskStatus.FAILED
        assert task.is_finished is True
        
        task.status = TaskStatus.CANCELLED
        assert task.is_finished is True
    
    def test_task_to_dict(self):
        """Test task serialization."""
        task = Task(
            description="Test task",
            device_id="emulator-5554",
            timeout=60
        )
        
        data = task.to_dict()
        
        assert data["description"] == "Test task"
        assert data["device_id"] == "emulator-5554"
        assert data["timeout"] == 60
        assert "id" in data
        assert "created_at" in data
    
    def test_task_from_dict(self):
        """Test task deserialization."""
        data = {
            "description": "Test task",
            "device_id": "emulator-5554",
            "timeout": 60
        }
        
        task = Task.from_dict(data)
        
        assert task.description == "Test task"
        assert task.device_id == "emulator-5554"
        assert task.timeout == 60


class TestGELabClient:
    """Tests for GELabClient class."""
    
    def test_client_creation(self):
        """Test client creation."""
        client = GELabClient(host="localhost", port=8080)
        
        assert client.host == "localhost"
        assert client.port == 8080
        assert client.local_mode is False
    
    def test_client_local_mode(self):
        """Test client in local mode."""
        client = GELabClient(local_mode=True)
        
        assert client.local_mode is True
    
    @pytest.mark.asyncio
    async def test_client_list_devices(self):
        """Test listing devices."""
        client = GELabClient(local_mode=True)
        
        with patch.object(client._device_manager, 'discover_devices', new_callable=AsyncMock) as mock_discover:
            mock_discover.return_value = [
                Device(id="emulator-5554", status=DeviceStatus.CONNECTED)
            ]
            
            devices = await client.list_devices()
            
            assert len(devices) == 1
            assert devices[0].id == "emulator-5554"
    
    @pytest.mark.asyncio
    async def test_client_connect_device(self):
        """Test connecting to a device."""
        client = GELabClient(local_mode=True)
        
        with patch.object(client._device_manager, 'connect_device', new_callable=AsyncMock) as mock_connect:
            mock_device = Device(id="emulator-5554", status=DeviceStatus.CONNECTED)
            mock_connect.return_value = mock_device
            
            device = await client.connect_device("emulator-5554")
            
            assert device.id == "emulator-5554"
            assert device.status == DeviceStatus.CONNECTED
    
    @pytest.mark.asyncio
    async def test_client_execute_task_no_device(self):
        """Test task execution fails without device."""
        client = GELabClient(local_mode=True)
        task = Task(description="Test task")  # No device_id
        
        with pytest.raises(ValueError, match="No device specified"):
            await client.execute(task)


class TestDeviceManager:
    """Tests for DeviceManager class."""
    
    def test_manager_creation(self):
        """Test device manager creation."""
        manager = DeviceManager()
        
        assert manager._adb_path == "adb"
        assert len(manager.devices) == 0
    
    @pytest.mark.asyncio
    async def test_manager_discover_devices(self):
        """Test device discovery."""
        manager = DeviceManager()
        
        with patch('asyncio.create_subprocess_exec', new_callable=AsyncMock) as mock_exec:
            mock_process = MagicMock()
            mock_process.communicate = AsyncMock(return_value=(
                b"List of devices attached\nemulator-5554\tdevice\n",
                b""
            ))
            mock_exec.return_value = mock_process
            
            devices = await manager.discover_devices()
            
            assert len(devices) == 1
            assert devices[0].id == "emulator-5554"
            assert devices[0].status == DeviceStatus.CONNECTED
    
    @pytest.mark.asyncio
    async def test_manager_get_device(self):
        """Test getting a specific device."""
        manager = DeviceManager()
        manager._devices["emulator-5554"] = Device(id="emulator-5554")
        
        device = await manager.get_device("emulator-5554")
        
        assert device is not None
        assert device.id == "emulator-5554"
    
    def test_manager_connected_devices(self):
        """Test getting connected devices only."""
        manager = DeviceManager()
        manager._devices["device-1"] = Device(id="device-1", status=DeviceStatus.CONNECTED)
        manager._devices["device-2"] = Device(id="device-2", status=DeviceStatus.DISCONNECTED)
        manager._devices["device-3"] = Device(id="device-3", status=DeviceStatus.CONNECTED)
        
        connected = manager.connected_devices
        
        assert len(connected) == 2
        assert all(d.status == DeviceStatus.CONNECTED for d in connected)


class TestTaskResult:
    """Tests for TaskResult class."""
    
    def test_result_success(self):
        """Test successful result."""
        result = TaskResult(
            success=True,
            duration_seconds=5.5
        )
        
        assert result.success is True
        assert result.error is None
        assert result.duration_seconds == 5.5
    
    def test_result_failure(self):
        """Test failed result."""
        result = TaskResult(
            success=False,
            error="Task failed"
        )
        
        assert result.success is False
        assert result.error == "Task failed"
    
    def test_result_to_dict(self):
        """Test result serialization."""
        result = TaskResult(
            success=True,
            duration_seconds=3.14,
            final_screenshot="/tmp/screenshot.png"
        )
        
        data = result.to_dict()
        
        assert data["success"] is True
        assert data["duration_seconds"] == 3.14
        assert data["final_screenshot"] == "/tmp/screenshot.png"

