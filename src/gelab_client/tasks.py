"""
Task definitions and management for GELab-Zero.

Handles task creation, execution tracking, and result management.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Optional
import uuid


class TaskStatus(Enum):
    """Status of an automation task."""
    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMEOUT = "timeout"


class TaskPriority(Enum):
    """Priority level for task execution."""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4


@dataclass
class TaskStep:
    """
    Represents a single step in a task execution.
    
    Attributes:
        action: Type of action (tap, swipe, input, etc.)
        description: Human-readable description
        coordinates: Screen coordinates if applicable
        value: Input value if applicable
        screenshot: Path to screenshot taken after step
        timestamp: When the step was executed
        success: Whether the step succeeded
    """
    action: str
    description: str
    coordinates: Optional[tuple[int, int]] = None
    value: Optional[str] = None
    screenshot: Optional[str] = None
    timestamp: Optional[datetime] = None
    success: bool = True
    error: Optional[str] = None
    
    def to_dict(self) -> dict[str, Any]:
        """Convert step to dictionary."""
        return {
            "action": self.action,
            "description": self.description,
            "coordinates": list(self.coordinates) if self.coordinates else None,
            "value": self.value,
            "screenshot": self.screenshot,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "success": self.success,
            "error": self.error
        }


@dataclass
class TaskResult:
    """
    Result of a completed task.
    
    Attributes:
        success: Whether the task completed successfully
        steps: List of executed steps
        final_screenshot: Path to final screenshot
        extracted_data: Any data extracted during execution
        error: Error message if failed
        duration_seconds: Total execution time
    """
    success: bool
    steps: list[TaskStep] = field(default_factory=list)
    final_screenshot: Optional[str] = None
    extracted_data: Optional[dict[str, Any]] = None
    error: Optional[str] = None
    duration_seconds: float = 0.0
    
    def to_dict(self) -> dict[str, Any]:
        """Convert result to dictionary."""
        return {
            "success": self.success,
            "steps": [step.to_dict() for step in self.steps],
            "final_screenshot": self.final_screenshot,
            "extracted_data": self.extracted_data,
            "error": self.error,
            "duration_seconds": self.duration_seconds
        }


@dataclass
class Task:
    """
    Represents an automation task to be executed on an Android device.
    
    Attributes:
        description: Natural language description of the task
        device_id: Target device identifier
        timeout: Maximum execution time in seconds
        priority: Task priority level
        webhook_url: URL to notify when task completes
        metadata: Additional task metadata
    """
    description: str
    device_id: Optional[str] = None
    timeout: int = 120
    priority: TaskPriority = TaskPriority.NORMAL
    webhook_url: Optional[str] = None
    metadata: dict[str, Any] = field(default_factory=dict)
    
    # Auto-generated fields
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    status: TaskStatus = TaskStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[TaskResult] = None
    
    def start(self) -> None:
        """Mark task as started."""
        self.status = TaskStatus.RUNNING
        self.started_at = datetime.now()
    
    def complete(self, result: TaskResult) -> None:
        """Mark task as completed with result."""
        self.status = TaskStatus.COMPLETED if result.success else TaskStatus.FAILED
        self.completed_at = datetime.now()
        self.result = result
    
    def cancel(self) -> None:
        """Cancel the task."""
        self.status = TaskStatus.CANCELLED
        self.completed_at = datetime.now()
    
    def timeout_task(self) -> None:
        """Mark task as timed out."""
        self.status = TaskStatus.TIMEOUT
        self.completed_at = datetime.now()
        self.result = TaskResult(
            success=False,
            error=f"Task timed out after {self.timeout} seconds"
        )
    
    @property
    def duration(self) -> Optional[float]:
        """Get task duration in seconds."""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        elif self.started_at:
            return (datetime.now() - self.started_at).total_seconds()
        return None
    
    @property
    def is_finished(self) -> bool:
        """Check if task is in a terminal state."""
        return self.status in [
            TaskStatus.COMPLETED,
            TaskStatus.FAILED,
            TaskStatus.CANCELLED,
            TaskStatus.TIMEOUT
        ]
    
    def to_dict(self) -> dict[str, Any]:
        """Convert task to dictionary."""
        return {
            "id": self.id,
            "description": self.description,
            "device_id": self.device_id,
            "status": self.status.value,
            "priority": self.priority.value,
            "timeout": self.timeout,
            "webhook_url": self.webhook_url,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "duration": self.duration,
            "result": self.result.to_dict() if self.result else None
        }
    
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Task":
        """Create task from dictionary."""
        task = cls(
            description=data["description"],
            device_id=data.get("device_id"),
            timeout=data.get("timeout", 120),
            priority=TaskPriority(data.get("priority", 2)),
            webhook_url=data.get("webhook_url"),
            metadata=data.get("metadata", {})
        )
        if "id" in data:
            task.id = data["id"]
        return task


class TaskQueue:
    """
    In-memory task queue for managing pending tasks.
    
    For production use, consider using Celery or a database-backed queue.
    """
    
    def __init__(self):
        """Initialize the task queue."""
        self._tasks: dict[str, Task] = {}
        self._pending: list[str] = []
    
    def enqueue(self, task: Task) -> str:
        """
        Add a task to the queue.
        
        Args:
            task: Task to enqueue
            
        Returns:
            Task ID
        """
        task.status = TaskStatus.QUEUED
        self._tasks[task.id] = task
        
        # Insert based on priority
        insert_pos = len(self._pending)
        for i, task_id in enumerate(self._pending):
            existing_task = self._tasks[task_id]
            if task.priority.value > existing_task.priority.value:
                insert_pos = i
                break
        
        self._pending.insert(insert_pos, task.id)
        return task.id
    
    def dequeue(self) -> Optional[Task]:
        """
        Get the next task from the queue.
        
        Returns:
            Next task or None if queue is empty.
        """
        if not self._pending:
            return None
        
        task_id = self._pending.pop(0)
        return self._tasks.get(task_id)
    
    def get_task(self, task_id: str) -> Optional[Task]:
        """
        Get a task by ID.
        
        Args:
            task_id: Task identifier
            
        Returns:
            Task instance or None if not found.
        """
        return self._tasks.get(task_id)
    
    def cancel_task(self, task_id: str) -> bool:
        """
        Cancel a pending task.
        
        Args:
            task_id: Task identifier
            
        Returns:
            True if task was cancelled, False if not found or already running.
        """
        task = self._tasks.get(task_id)
        if task and task.status == TaskStatus.QUEUED:
            task.cancel()
            if task_id in self._pending:
                self._pending.remove(task_id)
            return True
        return False
    
    def get_pending_tasks(self) -> list[Task]:
        """Get all pending tasks."""
        return [self._tasks[tid] for tid in self._pending if tid in self._tasks]
    
    def get_all_tasks(self) -> list[Task]:
        """Get all tasks."""
        return list(self._tasks.values())
    
    @property
    def size(self) -> int:
        """Get number of pending tasks."""
        return len(self._pending)
    
    @property
    def is_empty(self) -> bool:
        """Check if queue is empty."""
        return len(self._pending) == 0

