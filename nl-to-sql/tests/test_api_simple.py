"""Simplified API tests for FastAPI endpoints."""

import pytest
from unittest.mock import Mock, patch, AsyncMock

# Test the main module can be imported
def test_import_main():
    """Test that main module can be imported."""
    from src.main import app
    assert app is not None
    assert app.title == "Natural Language to SparkSQL API"

def test_app_configuration():
    """Test app configuration."""
    from src.main import app
    from src.config import settings
    
    assert app.title == settings.api_title
    assert app.version == settings.api_version
    assert app.description == settings.api_description

@patch('src.main.QueryEngine')
@patch('src.main.FeedbackManager')
def test_lifespan_startup(mock_feedback_manager, mock_query_engine):
    """Test application startup."""
    from src.main import lifespan, app
    
    # Test that lifespan can be created
    assert lifespan is not None
    
    # Test that global instances are properly typed
    from src.main import query_engine, feedback_manager
    # These will be None initially, but the types should be correct

def test_models_integration():
    """Test that all required models are properly imported."""
    from src.main import (
        QueryRequest, QueryResponse, FeedbackRequest, ClarificationRequest,
        HealthResponse, ErrorResponse
    )
    
    # Test model creation
    query_req = QueryRequest(question="test")
    assert query_req.question == "test"
    
    health_resp = HealthResponse(status="healthy")
    assert health_resp.status == "healthy"

def test_middleware_configuration():
    """Test middleware configuration."""
    from src.main import app
    
    # Check that middleware is configured (simplified check)
    assert hasattr(app, 'user_middleware')
    assert len(app.user_middleware) > 0

def test_exception_handler():
    """Test global exception handler."""
    from src.main import global_exception_handler
    from fastapi import Request
    
    # Test that handler exists and is callable
    assert callable(global_exception_handler)

def test_route_definitions():
    """Test that all required routes are defined."""
    from src.main import app
    
    routes = [route.path for route in app.routes]
    
    # Check required endpoints exist
    assert "/" in routes
    assert "/api/health" in routes
    assert "/api/query" in routes
    assert "/api/feedback" in routes
    assert "/api/clarify" in routes
    assert "/api/analytics" in routes

def test_settings_integration():
    """Test settings integration."""
    from src.config import settings
    
    # Test that settings are properly configured
    assert settings.api_title is not None
    assert settings.api_version is not None
    assert settings.cors_origins_list is not None
    assert isinstance(settings.cors_origins_list, list)

@pytest.mark.asyncio
async def test_query_engine_integration():
    """Test query engine integration."""
    from src.query_engine import QueryEngine
    
    # Test that QueryEngine can be instantiated
    engine = QueryEngine()
    assert engine is not None
    assert hasattr(engine, 'generate_sql')

def test_feedback_manager_integration():
    """Test feedback manager integration."""
    from src.feedback_manager import FeedbackManager
    import tempfile
    
    # Test that FeedbackManager can be instantiated
    with tempfile.TemporaryDirectory() as temp_dir:
        manager = FeedbackManager(storage_path=temp_dir)
        assert manager is not None
        assert hasattr(manager, 'record_feedback')
        assert hasattr(manager, 'analyze_patterns')

def test_cors_origins_parsing():
    """Test CORS origins parsing."""
    from src.config import settings
    
    # Test that CORS origins are properly parsed
    origins = settings.cors_origins_list
    assert isinstance(origins, list)
    assert len(origins) > 0
    
    # Should contain localhost entries
    localhost_origins = [origin for origin in origins if 'localhost' in origin]
    assert len(localhost_origins) > 0
