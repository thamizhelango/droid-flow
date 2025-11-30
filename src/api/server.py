"""
DroidFlow AI API Server

FastAPI application for Android automation control and n8n integration.
Combines GELab-Zero vision agent, n8n orchestration, and agentic AI.
"""

import os
import asyncio
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from .routes import router
from ..gelab_client import GELabClient
from ..gelab_client.device import DeviceManager
from ..gelab_client.tasks import TaskQueue


# Global instances
device_manager: Optional[DeviceManager] = None
task_queue: Optional[TaskQueue] = None
gelab_client: Optional[GELabClient] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    global device_manager, task_queue, gelab_client
    
    # Startup
    print("🚀 Starting DroidFlow AI Server...")
    
    adb_path = os.getenv("ADB_PATH", "adb")
    device_manager = DeviceManager(adb_path=adb_path)
    task_queue = TaskQueue()
    gelab_client = GELabClient(local_mode=True, adb_path=adb_path)
    
    # Discover devices on startup
    try:
        devices = await device_manager.discover_devices()
        print(f"📱 Found {len(devices)} device(s)")
        for device in devices:
            print(f"   - {device.id}: {device.status.value}")
    except Exception as e:
        print(f"⚠️  Device discovery failed: {e}")
    
    # Store in app state
    app.state.device_manager = device_manager
    app.state.task_queue = task_queue
    app.state.gelab_client = gelab_client
    
    print("✅ DroidFlow AI Server ready!")
    
    yield
    
    # Shutdown
    print("👋 Shutting down DroidFlow AI Server...")
    await gelab_client.close()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    
    app = FastAPI(
        title="DroidFlow AI",
        description="""
        Agentic AI Platform for Android Automation
        
        Combines GELab-Zero vision agent, n8n orchestration, and AI agents
        for intelligent mobile automation workflows.
        
        ## Features
        
        - 🤖 GELab-Zero vision agent for UI understanding
        - 🧠 Agentic AI task planning and execution
        - 📱 Multi-device management and control
        - 🔗 n8n workflow integration
        - 🔄 Webhook callbacks for event-driven automation
        - 📸 Screenshot capture and analysis
        
        ## Quick Start
        
        1. Connect a device: `POST /api/v1/devices/connect`
        2. Create a task: `POST /api/v1/tasks`
        3. Check status: `GET /api/v1/tasks/{task_id}`
        """,
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan
    )
    
    # CORS middleware
    cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5678")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins.split(","),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include routes
    app.include_router(router, prefix="/api/v1")
    
    # Root endpoint
    @app.get("/")
    async def root():
        return {
            "name": "DroidFlow AI",
            "version": "1.0.0",
            "status": "running",
            "description": "Agentic AI Platform for Android Automation",
            "components": ["GELab-Zero", "n8n", "LangChain"],
            "docs": "/docs"
        }
    
    # Health check
    @app.get("/health")
    async def health():
        return {"status": "healthy"}
    
    # Exception handlers
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal server error",
                "detail": str(exc)
            }
        )
    
    return app


# Create default app instance
app = create_app()


def run_server(
    host: str = "0.0.0.0",
    port: int = 8080,
    reload: bool = False,
    workers: int = 1
):
    """Run the API server."""
    uvicorn.run(
        "src.api.server:app",
        host=host,
        port=port,
        reload=reload,
        workers=workers
    )


if __name__ == "__main__":
    host = os.getenv("GELAB_HOST", "0.0.0.0")
    port = int(os.getenv("GELAB_PORT", "8080"))
    debug = os.getenv("GELAB_DEBUG", "false").lower() == "true"
    
    run_server(host=host, port=port, reload=debug)

