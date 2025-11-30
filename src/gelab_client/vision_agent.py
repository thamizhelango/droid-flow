"""
GELab-Zero Vision Agent

AI-powered vision agent that understands Android screens and executes actions.
Uses Qwen2-VL vision-language model to analyze UI and generate automation steps.
"""

import asyncio
import base64
import re
import io
import os
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional, Callable
from pathlib import Path

import torch
from PIL import Image

from .device import Device, DeviceStatus
from .tasks import Task, TaskResult, TaskStep


@dataclass
class UIElement:
    """Represents a UI element detected on screen."""
    text: str
    bounds: tuple[int, int, int, int]  # left, top, right, bottom
    element_type: str  # button, text, input, etc.
    clickable: bool = False
    
    @property
    def center(self) -> tuple[int, int]:
        """Get center coordinates of the element."""
        left, top, right, bottom = self.bounds
        return ((left + right) // 2, (top + bottom) // 2)


class GELabZeroAgent:
    """
    GELab-Zero Vision Agent for Android Automation.
    
    This agent uses Qwen2-VL vision-language model to:
    1. Understand Android screen content visually
    2. Identify UI elements and their purposes
    3. Generate and execute automation steps
    4. Verify action results
    
    Example:
        >>> agent = GELabZeroAgent(device)
        >>> await agent.initialize()
        >>> result = await agent.execute_task("Open Settings and turn on Wi-Fi")
    """
    
    def __init__(
        self,
        device: Device,
        model_name: str = "Qwen/Qwen2-VL-2B-Instruct",
        max_steps: int = 15,
        step_delay: float = 1.0,
        use_4bit: bool = False
    ):
        """
        Initialize the GELab-Zero agent.
        
        Args:
            device: Connected Android device
            model_name: Vision model to use (Qwen2-VL recommended)
            max_steps: Maximum steps per task
            step_delay: Delay between steps in seconds
            use_4bit: Use 4-bit quantization to save VRAM
        """
        self.device = device
        self.model_name = model_name
        self.max_steps = max_steps
        self.step_delay = step_delay
        self.use_4bit = use_4bit
        
        self._model = None
        self._processor = None
        self._initialized = False
        self._on_step: Optional[Callable[[TaskStep], None]] = None
        
    async def initialize(self):
        """Initialize and load the vision model onto GPU."""
        if self._initialized:
            return
            
        print(f"🧠 Loading GELab-Zero Vision Model: {self.model_name}")
        print(f"   GPU: {torch.cuda.get_device_name(0)}")
        print(f"   VRAM: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
        
        try:
            from transformers import AutoModelForVision2Seq, AutoProcessor, AutoConfig
            from transformers import BitsAndBytesConfig
            
            # Check model type
            config = AutoConfig.from_pretrained(self.model_name, trust_remote_code=True)
            model_type = getattr(config, 'model_type', 'unknown')
            print(f"   Model type: {model_type}")
            
            # Configure quantization if needed
            if self.use_4bit:
                print("   Using 4-bit quantization...")
                quantization_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_use_double_quant=True,
                    bnb_4bit_quant_type="nf4"
                )
            else:
                quantization_config = None
            
            print("   Loading model weights (this may take a few minutes)...")
            
            # Use Auto classes for flexibility
            # Use SDPA (Scaled Dot Product Attention) - built into PyTorch
            self._model = AutoModelForVision2Seq.from_pretrained(
                self.model_name,
                torch_dtype=torch.bfloat16,
                device_map="auto",
                quantization_config=quantization_config,
                trust_remote_code=True,
                low_cpu_mem_usage=True,
                attn_implementation="sdpa"  # Use PyTorch's native SDPA
            )
            
            print("   Loading processor...")
            self._processor = AutoProcessor.from_pretrained(
                self.model_name,
                trust_remote_code=True
            )
            
            self._initialized = True
            
            # Show GPU memory usage
            allocated = torch.cuda.memory_allocated() / 1024**3
            print(f"✅ Model loaded! GPU Memory: {allocated:.2f} GB")
            
        except Exception as e:
            print(f"❌ Failed to load model: {e}")
            print("   Falling back to rule-based mode")
            self._model = None
            self._initialized = True
            
    def on_step(self, callback: Callable[[TaskStep], None]):
        """Register callback for step updates."""
        self._on_step = callback
        
    async def execute_task(self, task: Task) -> TaskResult:
        """
        Execute an automation task using vision-based understanding.
        
        Args:
            task: Task to execute
            
        Returns:
            TaskResult with execution details
        """
        if not self._initialized:
            await self.initialize()
            
        if self.device.status != DeviceStatus.CONNECTED:
            return TaskResult(
                success=False,
                error=f"Device {self.device.id} is not connected"
            )
        
        task.start()
        steps: list[TaskStep] = []
        start_time = datetime.now()
        
        try:
            # Main execution loop
            for iteration in range(self.max_steps):
                # Capture current screen
                screenshot_path = await self.device.screenshot(
                    f"/tmp/gelab_{task.id}_step_{iteration}.png"
                )
                
                step = TaskStep(
                    action="screenshot",
                    description=f"Captured screen (step {iteration + 1})",
                    screenshot=screenshot_path,
                    timestamp=datetime.now()
                )
                steps.append(step)
                self._emit_step(step)
                
                # Analyze screen and decide next action
                if self._model is not None:
                    action = await self._analyze_with_vision(
                        task.description, 
                        screenshot_path,
                        steps
                    )
                else:
                    action = self._analyze_with_rules(task.description, screenshot_path)
                
                # Check if task is complete
                if action.get("action") == "complete":
                    step = TaskStep(
                        action="complete",
                        description="Task completed successfully",
                        timestamp=datetime.now(),
                        success=True
                    )
                    steps.append(step)
                    self._emit_step(step)
                    break
                
                # Execute the action
                action_step = await self._execute_action(action)
                action_step.screenshot = screenshot_path
                steps.append(action_step)
                self._emit_step(action_step)
                
                if not action_step.success:
                    break
                    
                await asyncio.sleep(self.step_delay)
            
            # Final screenshot
            final_screenshot = await self.device.screenshot(
                f"/tmp/gelab_{task.id}_final.png"
            )
            
            duration = (datetime.now() - start_time).total_seconds()
            
            result = TaskResult(
                success=True,
                steps=steps,
                final_screenshot=final_screenshot,
                duration_seconds=duration
            )
            
            task.complete(result)
            return result
            
        except Exception as e:
            result = TaskResult(
                success=False,
                steps=steps,
                error=str(e),
                duration_seconds=(datetime.now() - start_time).total_seconds()
            )
            task.complete(result)
            return result
    
    async def _analyze_with_vision(
        self, 
        task_description: str, 
        screenshot_path: str,
        previous_steps: list[TaskStep]
    ) -> dict[str, Any]:
        """
        Use vision model to analyze screen and decide next action.
        """
        # Load image
        image = Image.open(screenshot_path)
        
        # Build context from previous steps
        history = "\n".join([
            f"- {s.action}: {s.description}" 
            for s in previous_steps[-5:]  # Last 5 steps
        ])
        
        # Create prompt for the vision model
        prompt = f"""You are an Android automation agent. Analyze this screenshot and determine the next action.

TASK: {task_description}

PREVIOUS ACTIONS:
{history}

Based on the current screen, respond with ONE of these actions in JSON format:
- {{"action": "tap", "x": <int>, "y": <int>, "description": "<what you're tapping>"}}
- {{"action": "type", "text": "<text to type>", "description": "<what you're typing>"}}
- {{"action": "scroll", "direction": "up|down|left|right", "description": "<why scrolling>"}}
- {{"action": "press", "key": "back|home|enter", "description": "<why pressing>"}}
- {{"action": "complete", "description": "Task is complete"}}

Look at the screen carefully. Identify buttons, text fields, and interactive elements.
If you see the target (e.g., Settings app icon), tap on it.
If the task seems complete based on what you see, respond with "complete".

Respond with ONLY the JSON, no other text."""

        # Process with vision model
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image", "image": image},
                    {"type": "text", "text": prompt}
                ]
            }
        ]
        
        # Prepare inputs
        text = self._processor.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        
        inputs = self._processor(
            text=[text],
            images=[image],
            return_tensors="pt",
            padding=True
        )
        inputs = inputs.to(self._model.device)
        
        # Generate response
        with torch.no_grad():
            generated_ids = self._model.generate(
                **inputs,
                max_new_tokens=256,
                do_sample=False
            )
        
        # Decode response
        generated_ids_trimmed = [
            out_ids[len(in_ids):] 
            for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
        ]
        response = self._processor.batch_decode(
            generated_ids_trimmed,
            skip_special_tokens=True,
            clean_up_tokenization_spaces=False
        )[0]
        
        print(f"   🧠 Vision model response: {response[:100]}...")
        
        # Parse JSON response
        try:
            # Extract JSON from response
            json_match = re.search(r'\{[^}]+\}', response)
            if json_match:
                import json
                action = json.loads(json_match.group())
                return action
        except:
            pass
        
        # Fallback to rule-based if parsing fails
        return self._analyze_with_rules(task_description, screenshot_path)
    
    def _analyze_with_rules(
        self, 
        task_description: str, 
        screenshot_path: str
    ) -> dict[str, Any]:
        """
        Rule-based fallback analysis.
        """
        task_lower = task_description.lower()
        
        # Simple pattern matching
        if "open" in task_lower and "settings" in task_lower:
            return {
                "action": "open_app",
                "app_name": "settings",
                "description": "Opening Settings app"
            }
        elif "scroll" in task_lower:
            direction = "down" if "down" in task_lower else "up"
            return {
                "action": "scroll",
                "direction": direction,
                "description": f"Scrolling {direction}"
            }
        elif "back" in task_lower:
            return {
                "action": "press",
                "key": "back",
                "description": "Pressing back"
            }
        elif "home" in task_lower:
            return {
                "action": "press",
                "key": "home",
                "description": "Pressing home"
            }
        elif "screenshot" in task_lower:
            return {
                "action": "complete",
                "description": "Screenshot taken"
            }
        else:
            return {
                "action": "complete",
                "description": "Task completed"
            }
    
    async def _execute_action(self, action: dict[str, Any]) -> TaskStep:
        """Execute a single action on the device."""
        action_type = action.get("action", "unknown")
        description = action.get("description", action_type)
        
        try:
            if action_type == "tap":
                x = action.get("x", 540)
                y = action.get("y", 960)
                await self.device.tap(x, y)
                return TaskStep(
                    action="tap",
                    description=description,
                    coordinates=(x, y),
                    timestamp=datetime.now(),
                    success=True
                )
                
            elif action_type == "type":
                text = action.get("text", "")
                await self.device.input_text(text)
                return TaskStep(
                    action="type",
                    description=description,
                    value=text,
                    timestamp=datetime.now(),
                    success=True
                )
                
            elif action_type == "scroll":
                direction = action.get("direction", "down")
                if direction == "down":
                    await self.device.swipe(540, 1500, 540, 500, 500)
                elif direction == "up":
                    await self.device.swipe(540, 500, 540, 1500, 500)
                elif direction == "left":
                    await self.device.swipe(900, 960, 100, 960, 500)
                elif direction == "right":
                    await self.device.swipe(100, 960, 900, 960, 500)
                return TaskStep(
                    action="scroll",
                    description=description,
                    timestamp=datetime.now(),
                    success=True
                )
                
            elif action_type == "press":
                key = action.get("key", "home")
                keycode = {
                    "back": "KEYCODE_BACK",
                    "home": "KEYCODE_HOME",
                    "enter": "KEYCODE_ENTER",
                    "menu": "KEYCODE_MENU"
                }.get(key, "KEYCODE_HOME")
                await self.device.press_key(keycode)
                return TaskStep(
                    action="press",
                    description=description,
                    value=key,
                    timestamp=datetime.now(),
                    success=True
                )
                
            elif action_type == "open_app":
                app_name = action.get("app_name", "")
                await self._open_app(app_name)
                return TaskStep(
                    action="open_app",
                    description=description,
                    value=app_name,
                    timestamp=datetime.now(),
                    success=True
                )
                
            elif action_type == "complete":
                return TaskStep(
                    action="complete",
                    description=description,
                    timestamp=datetime.now(),
                    success=True
                )
                
            else:
                return TaskStep(
                    action=action_type,
                    description=description,
                    timestamp=datetime.now(),
                    success=True
                )
                
        except Exception as e:
            return TaskStep(
                action=action_type,
                description=description,
                timestamp=datetime.now(),
                success=False,
                error=str(e)
            )
    
    async def _open_app(self, app_name: str):
        """Open an app by name using ADB."""
        app_packages = {
            "settings": "com.android.settings",
            "chrome": "com.android.chrome",
            "camera": "com.android.camera2",
            "phone": "com.android.dialer",
            "messages": "com.android.messaging",
            "contacts": "com.android.contacts",
            "calendar": "com.android.calendar",
            "clock": "com.android.deskclock",
            "calculator": "com.android.calculator2",
            "files": "com.android.documentsui",
            "gallery": "com.android.gallery3d",
            "photos": "com.google.android.apps.photos",
            "youtube": "com.google.android.youtube",
            "maps": "com.google.android.apps.maps",
            "gmail": "com.google.android.gm",
            "play store": "com.android.vending",
        }
        
        package = app_packages.get(app_name.lower().strip())
        
        if package:
            await self.device._run_adb_command([
                "-s", self.device.id, "shell",
                "monkey", "-p", package,
                "-c", "android.intent.category.LAUNCHER", "1"
            ])
        else:
            # Try generic launch
            await self.device._run_adb_command([
                "-s", self.device.id, "shell",
                "am", "start", "-a", "android.intent.action.MAIN",
                "-c", "android.intent.category.LAUNCHER"
            ])
    
    def _emit_step(self, step: TaskStep):
        """Emit step to callback if registered."""
        if self._on_step:
            self._on_step(step)


# Convenience function
async def create_agent(device_id: str, **kwargs) -> GELabZeroAgent:
    """Create and initialize a GELab-Zero agent for a device."""
    from .device import DeviceManager
    
    manager = DeviceManager()
    device = await manager.connect_device(device_id)
    
    agent = GELabZeroAgent(device, **kwargs)
    await agent.initialize()
    
    return agent
