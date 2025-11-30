"""
Device management for GELab-Zero.

Handles Android device connections, status monitoring, and ADB operations.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional
import subprocess
import asyncio


class DeviceStatus(Enum):
    """Status of an Android device."""
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    UNAUTHORIZED = "unauthorized"
    OFFLINE = "offline"
    BUSY = "busy"


@dataclass
class DeviceInfo:
    """Information about an Android device."""
    model: str = ""
    manufacturer: str = ""
    android_version: str = ""
    sdk_version: int = 0
    screen_resolution: str = ""
    screen_density: int = 0


@dataclass
class Device:
    """
    Represents an Android device connected via ADB.
    
    Attributes:
        id: Unique device identifier (e.g., 'emulator-5554')
        status: Current connection status
        info: Device hardware/software information
        connected_at: Timestamp when device was connected
    """
    id: str
    status: DeviceStatus = DeviceStatus.DISCONNECTED
    info: Optional[DeviceInfo] = None
    connected_at: Optional[datetime] = None
    last_activity: Optional[datetime] = None
    _adb_path: str = field(default="adb", repr=False)
    
    def __post_init__(self):
        """Initialize device after creation."""
        if self.connected_at is None:
            self.connected_at = datetime.now()
        self.last_activity = self.connected_at
    
    async def connect(self) -> bool:
        """
        Establish connection to the device.
        
        Returns:
            True if connection successful, False otherwise.
        """
        try:
            # Check if device is available
            result = await self._run_adb_command(["devices"])
            if self.id in result:
                self.status = DeviceStatus.CONNECTED
                await self._fetch_device_info()
                return True
            return False
        except Exception as e:
            self.status = DeviceStatus.DISCONNECTED
            raise ConnectionError(f"Failed to connect to device {self.id}: {e}")
    
    async def disconnect(self) -> None:
        """Disconnect from the device."""
        self.status = DeviceStatus.DISCONNECTED
        self.last_activity = datetime.now()
    
    async def screenshot(self, output_path: str = "/tmp/screenshot.png") -> str:
        """
        Capture a screenshot from the device.
        
        Args:
            output_path: Local path to save the screenshot.
            
        Returns:
            Path to the saved screenshot.
        """
        self._ensure_connected()
        
        # Capture screenshot on device
        await self._run_adb_command([
            "-s", self.id, "shell", "screencap", "-p", "/sdcard/screenshot.png"
        ])
        
        # Pull screenshot to local machine
        await self._run_adb_command([
            "-s", self.id, "pull", "/sdcard/screenshot.png", output_path
        ])
        
        self.last_activity = datetime.now()
        return output_path
    
    async def tap(self, x: int, y: int) -> None:
        """
        Tap at specified coordinates.
        
        Args:
            x: X coordinate
            y: Y coordinate
        """
        self._ensure_connected()
        await self._run_adb_command([
            "-s", self.id, "shell", "input", "tap", str(x), str(y)
        ])
        self.last_activity = datetime.now()
    
    async def swipe(
        self, 
        start_x: int, 
        start_y: int, 
        end_x: int, 
        end_y: int, 
        duration_ms: int = 300
    ) -> None:
        """
        Perform a swipe gesture.
        
        Args:
            start_x: Starting X coordinate
            start_y: Starting Y coordinate
            end_x: Ending X coordinate
            end_y: Ending Y coordinate
            duration_ms: Duration of swipe in milliseconds
        """
        self._ensure_connected()
        await self._run_adb_command([
            "-s", self.id, "shell", "input", "swipe",
            str(start_x), str(start_y), str(end_x), str(end_y), str(duration_ms)
        ])
        self.last_activity = datetime.now()
    
    async def input_text(self, text: str) -> None:
        """
        Input text on the device.
        
        Args:
            text: Text to input (spaces will be replaced with %s)
        """
        self._ensure_connected()
        # Escape special characters and replace spaces
        escaped_text = text.replace(" ", "%s").replace("'", "\\'")
        await self._run_adb_command([
            "-s", self.id, "shell", "input", "text", escaped_text
        ])
        self.last_activity = datetime.now()
    
    async def press_key(self, keycode: str) -> None:
        """
        Press a key on the device.
        
        Args:
            keycode: Android keycode (e.g., 'KEYCODE_HOME', 'KEYCODE_BACK')
        """
        self._ensure_connected()
        await self._run_adb_command([
            "-s", self.id, "shell", "input", "keyevent", keycode
        ])
        self.last_activity = datetime.now()
    
    async def launch_app(self, package_name: str, activity: Optional[str] = None) -> None:
        """
        Launch an application.
        
        Args:
            package_name: Package name of the app
            activity: Optional specific activity to launch
        """
        self._ensure_connected()
        
        if activity:
            component = f"{package_name}/{activity}"
        else:
            component = package_name
            
        await self._run_adb_command([
            "-s", self.id, "shell", "am", "start", "-n" if activity else "-a",
            component if activity else "android.intent.action.MAIN",
            "-c", "android.intent.category.LAUNCHER",
            "-p" if not activity else "", package_name if not activity else ""
        ])
        self.last_activity = datetime.now()
    
    async def get_ui_hierarchy(self) -> str:
        """
        Get the UI hierarchy XML from the device.
        
        Returns:
            UI hierarchy as XML string.
        """
        self._ensure_connected()
        
        # Dump UI hierarchy
        await self._run_adb_command([
            "-s", self.id, "shell", "uiautomator", "dump", "/sdcard/ui_dump.xml"
        ])
        
        # Read the dump
        result = await self._run_adb_command([
            "-s", self.id, "shell", "cat", "/sdcard/ui_dump.xml"
        ])
        
        self.last_activity = datetime.now()
        return result
    
    async def _fetch_device_info(self) -> None:
        """Fetch device information from ADB."""
        try:
            model = await self._run_adb_command([
                "-s", self.id, "shell", "getprop", "ro.product.model"
            ])
            manufacturer = await self._run_adb_command([
                "-s", self.id, "shell", "getprop", "ro.product.manufacturer"
            ])
            android_version = await self._run_adb_command([
                "-s", self.id, "shell", "getprop", "ro.build.version.release"
            ])
            sdk_version = await self._run_adb_command([
                "-s", self.id, "shell", "getprop", "ro.build.version.sdk"
            ])
            
            # Get screen info
            wm_size = await self._run_adb_command([
                "-s", self.id, "shell", "wm", "size"
            ])
            wm_density = await self._run_adb_command([
                "-s", self.id, "shell", "wm", "density"
            ])
            
            self.info = DeviceInfo(
                model=model.strip(),
                manufacturer=manufacturer.strip(),
                android_version=android_version.strip(),
                sdk_version=int(sdk_version.strip()) if sdk_version.strip().isdigit() else 0,
                screen_resolution=wm_size.replace("Physical size:", "").strip(),
                screen_density=int(wm_density.replace("Physical density:", "").strip()) 
                    if "density" in wm_density.lower() else 0
            )
        except Exception:
            # Device info fetch failed, continue without it
            self.info = DeviceInfo()
    
    async def _run_adb_command(self, args: list[str]) -> str:
        """
        Run an ADB command asynchronously.
        
        Args:
            args: Command arguments
            
        Returns:
            Command output as string.
        """
        cmd = [self._adb_path] + args
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await process.communicate()
        
        if process.returncode != 0:
            raise RuntimeError(f"ADB command failed: {stderr.decode()}")
        
        return stdout.decode()
    
    def _ensure_connected(self) -> None:
        """Ensure device is connected before operations."""
        if self.status != DeviceStatus.CONNECTED:
            raise ConnectionError(f"Device {self.id} is not connected")


class DeviceManager:
    """
    Manages multiple Android devices.
    
    Provides methods for discovering, connecting, and managing multiple devices.
    """
    
    def __init__(self, adb_path: str = "adb"):
        """
        Initialize the device manager.
        
        Args:
            adb_path: Path to ADB executable
        """
        self._adb_path = adb_path
        self._devices: dict[str, Device] = {}
    
    async def discover_devices(self) -> list[Device]:
        """
        Discover all connected Android devices.
        
        Returns:
            List of discovered devices.
        """
        process = await asyncio.create_subprocess_exec(
            self._adb_path, "devices",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, _ = await process.communicate()
        
        devices = []
        lines = stdout.decode().strip().split("\n")[1:]  # Skip header
        
        for line in lines:
            if not line.strip():
                continue
            parts = line.split("\t")
            if len(parts) >= 2:
                device_id = parts[0]
                status_str = parts[1]
                
                status = DeviceStatus.DISCONNECTED
                if status_str == "device":
                    status = DeviceStatus.CONNECTED
                elif status_str == "unauthorized":
                    status = DeviceStatus.UNAUTHORIZED
                elif status_str == "offline":
                    status = DeviceStatus.OFFLINE
                
                device = Device(id=device_id, status=status, _adb_path=self._adb_path)
                devices.append(device)
                self._devices[device_id] = device
        
        return devices
    
    async def get_device(self, device_id: str) -> Optional[Device]:
        """
        Get a device by ID.
        
        Args:
            device_id: Device identifier
            
        Returns:
            Device instance or None if not found.
        """
        if device_id not in self._devices:
            await self.discover_devices()
        return self._devices.get(device_id)
    
    async def connect_device(self, device_id: str) -> Device:
        """
        Connect to a specific device.
        
        Args:
            device_id: Device identifier
            
        Returns:
            Connected device instance.
        """
        device = await self.get_device(device_id)
        if device is None:
            device = Device(id=device_id, _adb_path=self._adb_path)
            self._devices[device_id] = device
        
        await device.connect()
        return device
    
    @property
    def devices(self) -> list[Device]:
        """Get all known devices."""
        return list(self._devices.values())
    
    @property
    def connected_devices(self) -> list[Device]:
        """Get all connected devices."""
        return [d for d in self._devices.values() if d.status == DeviceStatus.CONNECTED]

