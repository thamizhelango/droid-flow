"""
LangChain Integration for GELab-Zero.

Provides tools and utilities for using GELab-Zero with LangChain agents.
"""

from typing import Any, Optional, Type
from pydantic import BaseModel, Field

try:
    from langchain_core.tools import BaseTool
    from langchain_core.callbacks import CallbackManagerForToolRun
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    BaseTool = object
    CallbackManagerForToolRun = None

from .client import GELabClient
from .tasks import Task


class AndroidAutomationInput(BaseModel):
    """Input schema for Android automation tool."""
    
    task_description: str = Field(
        description="Natural language description of the task to perform on the Android device"
    )
    device_id: Optional[str] = Field(
        default=None,
        description="Optional device ID. If not provided, uses the default connected device"
    )
    timeout: int = Field(
        default=120,
        description="Maximum time in seconds to wait for task completion"
    )


if LANGCHAIN_AVAILABLE:
    class GELabTool(BaseTool):
        """
        LangChain tool for Android automation using GELab-Zero.
        
        This tool allows LangChain agents to interact with Android devices
        through natural language commands.
        
        Example:
            >>> from gelab_client import GELabClient
            >>> from gelab_client.langchain import GELabTool
            >>> 
            >>> client = GELabClient(local_mode=True)
            >>> tool = GELabTool(client=client, device_id="emulator-5554")
            >>> 
            >>> # Use in a LangChain agent
            >>> agent = create_agent(llm=llm, tools=[tool])
        """
        
        name: str = "android_automation"
        description: str = """
        Automate tasks on Android devices. Use this tool to:
        - Open and interact with Android apps
        - Fill forms and input text
        - Navigate through app screens
        - Capture screenshots
        - Perform multi-step workflows
        
        Provide a clear description of what you want to do on the Android device.
        """
        args_schema: Type[BaseModel] = AndroidAutomationInput
        
        client: GELabClient = Field(exclude=True)
        device_id: Optional[str] = None
        
        class Config:
            arbitrary_types_allowed = True
        
        def _run(
            self,
            task_description: str,
            device_id: Optional[str] = None,
            timeout: int = 120,
            run_manager: Optional[CallbackManagerForToolRun] = None
        ) -> str:
            """Execute the Android automation task synchronously."""
            import asyncio
            
            loop = asyncio.new_event_loop()
            try:
                result = loop.run_until_complete(
                    self._arun(task_description, device_id, timeout, run_manager)
                )
                return result
            finally:
                loop.close()
        
        async def _arun(
            self,
            task_description: str,
            device_id: Optional[str] = None,
            timeout: int = 120,
            run_manager: Optional[CallbackManagerForToolRun] = None
        ) -> str:
            """Execute the Android automation task asynchronously."""
            target_device = device_id or self.device_id
            
            if not target_device:
                # Try to get the first available device
                devices = await self.client.list_devices()
                if devices:
                    target_device = devices[0].id
                else:
                    return "Error: No Android device available. Please connect a device first."
            
            task = Task(
                description=task_description,
                device_id=target_device,
                timeout=timeout
            )
            
            try:
                result = await self.client.execute(task)
                
                if result.success:
                    steps_summary = "\n".join([
                        f"  - {step.action}: {step.description}"
                        for step in result.steps
                    ])
                    return f"""Task completed successfully!

    Steps executed:
    {steps_summary}

    Duration: {result.duration_seconds:.2f} seconds
    Final screenshot: {result.final_screenshot or 'Not captured'}
    """
                else:
                    return f"Task failed: {result.error}"
                    
            except Exception as e:
                return f"Error executing task: {str(e)}"


    class AndroidScreenshotTool(BaseTool):
        """Tool for capturing Android device screenshots."""
        
        name: str = "android_screenshot"
        description: str = "Capture a screenshot from the Android device. Returns the path to the saved screenshot."
        
        client: GELabClient = Field(exclude=True)
        device_id: Optional[str] = None
        
        class Config:
            arbitrary_types_allowed = True
        
        def _run(self, run_manager: Optional[CallbackManagerForToolRun] = None) -> str:
            """Capture screenshot synchronously."""
            import asyncio
            
            loop = asyncio.new_event_loop()
            try:
                return loop.run_until_complete(self._arun(run_manager))
            finally:
                loop.close()
        
        async def _arun(self, run_manager: Optional[CallbackManagerForToolRun] = None) -> str:
            """Capture screenshot asynchronously."""
            try:
                target_device = self.device_id
                if not target_device:
                    devices = await self.client.list_devices()
                    if devices:
                        target_device = devices[0].id
                    else:
                        return "Error: No Android device available."
                
                screenshot_bytes = await self.client.screenshot(device_id=target_device)
                
                # Save to temp file
                import tempfile
                with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
                    f.write(screenshot_bytes)
                    return f"Screenshot saved to: {f.name}"
                    
            except Exception as e:
                return f"Error capturing screenshot: {str(e)}"


    class AndroidDeviceListTool(BaseTool):
        """Tool for listing available Android devices."""
        
        name: str = "list_android_devices"
        description: str = "List all available Android devices that can be controlled."
        
        client: GELabClient = Field(exclude=True)
        
        class Config:
            arbitrary_types_allowed = True
        
        def _run(self, run_manager: Optional[CallbackManagerForToolRun] = None) -> str:
            """List devices synchronously."""
            import asyncio
            
            loop = asyncio.new_event_loop()
            try:
                return loop.run_until_complete(self._arun(run_manager))
            finally:
                loop.close()
        
        async def _arun(self, run_manager: Optional[CallbackManagerForToolRun] = None) -> str:
            """List devices asynchronously."""
            try:
                devices = await self.client.list_devices()
                
                if not devices:
                    return "No Android devices found. Please connect a device or start an emulator."
                
                device_list = []
                for device in devices:
                    info = ""
                    if device.info:
                        info = f" ({device.info.model} - Android {device.info.android_version})"
                    device_list.append(f"  - {device.id}: {device.status.value}{info}")
                
                return f"Available devices:\n" + "\n".join(device_list)
                
            except Exception as e:
                return f"Error listing devices: {str(e)}"


def create_gelab_tools(
    client: GELabClient,
    device_id: Optional[str] = None
) -> list:
    """
    Create a set of LangChain tools for Android automation.
    
    Args:
        client: GELabClient instance
        device_id: Optional default device ID
        
    Returns:
        List of LangChain tools
    """
    if not LANGCHAIN_AVAILABLE:
        raise ImportError(
            "LangChain is not installed. "
            "Install it with: pip install langchain langchain-core"
        )
    
    return [
        GELabTool(client=client, device_id=device_id),
        AndroidScreenshotTool(client=client, device_id=device_id),
        AndroidDeviceListTool(client=client)
    ]

