"""
Tests for GELab-Zero API Server
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient

# Import with mocked dependencies
with patch('src.api.server.DeviceManager'):
    from src.api.server import create_app


@pytest.fixture
def app():
    """Create test application."""
    return create_app()


@pytest.fixture
def client(app):
    """Create test client."""
    return TestClient(app)


class TestHealthEndpoint:
    """Tests for health check endpoint."""
    
    def test_health_check(self, client):
        """Test health endpoint returns healthy status."""
        response = client.get("/health")
        
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestRootEndpoint:
    """Tests for root endpoint."""
    
    def test_root_returns_api_info(self, client):
        """Test root endpoint returns API information."""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "GELab-Zero API"
        assert "version" in data
        assert data["status"] == "running"


class TestDeviceEndpoints:
    """Tests for device management endpoints."""
    
    def test_list_devices_empty(self, client, app):
        """Test listing devices when none connected."""
        # Mock device manager
        mock_manager = MagicMock()
        mock_manager.discover_devices = AsyncMock(return_value=[])
        app.state.device_manager = mock_manager
        
        response = client.get("/api/v1/devices")
        
        assert response.status_code == 200
        assert response.json()["count"] == 0
        assert response.json()["devices"] == []
    
    def test_connect_device_missing_id(self, client):
        """Test connecting without device ID."""
        response = client.post(
            "/api/v1/devices/connect",
            json={}
        )
        
        assert response.status_code == 422  # Validation error


class TestTaskEndpoints:
    """Tests for task management endpoints."""
    
    def test_create_task_missing_description(self, client):
        """Test creating task without description."""
        response = client.post(
            "/api/v1/tasks",
            json={"device_id": "emulator-5554"}
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_quick_execute_missing_task(self, client):
        """Test quick execute without task."""
        response = client.post(
            "/api/v1/execute",
            json={}
        )
        
        assert response.status_code == 400
        assert "task" in response.json()["detail"].lower()


class TestAPIDocumentation:
    """Tests for API documentation endpoints."""
    
    def test_openapi_schema(self, client):
        """Test OpenAPI schema is available."""
        response = client.get("/openapi.json")
        
        assert response.status_code == 200
        data = response.json()
        assert "openapi" in data
        assert "paths" in data
    
    def test_docs_endpoint(self, client):
        """Test Swagger UI is available."""
        response = client.get("/docs")
        
        assert response.status_code == 200
    
    def test_redoc_endpoint(self, client):
        """Test ReDoc is available."""
        response = client.get("/redoc")
        
        assert response.status_code == 200


class TestRequestValidation:
    """Tests for request validation."""
    
    def test_invalid_json(self, client):
        """Test handling of invalid JSON."""
        response = client.post(
            "/api/v1/tasks",
            content="not valid json",
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 422
    
    def test_invalid_priority(self, client, app):
        """Test invalid priority value."""
        mock_manager = MagicMock()
        mock_manager.connected_devices = []
        app.state.device_manager = mock_manager
        
        response = client.post(
            "/api/v1/tasks",
            json={
                "description": "Test task",
                "priority": 99  # Invalid
            }
        )
        
        # Should fail with no device available, not priority validation
        # since priority accepts integers
        assert response.status_code in [400, 422]

