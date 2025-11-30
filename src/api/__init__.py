"""
DroidFlow AI REST API Server

FastAPI-based server for Android automation control.
Combines GELab-Zero vision agent, n8n orchestration, and agentic AI.
"""

from .server import app, create_app
from .routes import router

__all__ = ["app", "create_app", "router"]

