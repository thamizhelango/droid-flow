"""
DroidFlow AI - Agentic AI Platform for Android Automation

This module provides convenient aliases for the DroidFlow AI client library.

Usage:
    from droidflow import DroidFlowClient, Task
    
    client = DroidFlowClient(local_mode=True)
    result = await client.execute(Task(description="Open Settings"))
"""

# Re-export from gelab_client for convenience
from ..gelab_client import (
    DroidFlowClient,
    GELabClient,  # Backward compatibility
    Device,
    DeviceStatus,
    Task,
    TaskResult,
    TaskStatus,
)

# LangChain tools (if available)
try:
    from ..gelab_client.langchain import (
        create_gelab_tools as create_droidflow_tools,
        GELabTool as DroidFlowTool,
        LANGCHAIN_AVAILABLE,
    )
except ImportError:
    LANGCHAIN_AVAILABLE = False
    create_droidflow_tools = None
    DroidFlowTool = None

__version__ = "1.0.0"
__all__ = [
    # Main client
    "DroidFlowClient",
    "GELabClient",
    # Device management
    "Device",
    "DeviceStatus",
    # Task management
    "Task",
    "TaskResult", 
    "TaskStatus",
    # LangChain integration
    "create_droidflow_tools",
    "DroidFlowTool",
    "LANGCHAIN_AVAILABLE",
]

