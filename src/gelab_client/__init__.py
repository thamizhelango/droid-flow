"""
DroidFlow AI Client Library

A Python client for Android automation powered by GELab-Zero vision agent,
with n8n orchestration and agentic AI capabilities.
"""

from .client import GELabClient as DroidFlowClient
from .client import GELabClient  # Backward compatibility
from .device import Device, DeviceStatus, DeviceManager
from .tasks import Task, TaskResult, TaskStatus
from .vision_agent import GELabZeroAgent, create_agent

__version__ = "1.0.0"
__all__ = [
    "DroidFlowClient",
    "GELabClient",  # Backward compatibility alias
    "Device",
    "DeviceStatus",
    "DeviceManager",
    "Task",
    "TaskResult",
    "TaskStatus",
    "GELabZeroAgent",
    "create_agent",
]
