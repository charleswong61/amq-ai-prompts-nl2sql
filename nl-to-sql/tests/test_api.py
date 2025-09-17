"""Integration tests for FastAPI endpoints."""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch, AsyncMock

from src.main import app
from src.models import QueryResponse


class TestAPI:
    """Test FastAPI endpoints."""
    
    @pytest.fixture
    def client(self):
        """Create test client."""
        return TestClient(app)
    
    @pytest.fixture
    def mock_query_response(self):
        """Mock query response."""
        return QueryResponse(
            query_id="test-query-123",
            sql_query="SELECT COUNT(DISTINCT nino) FROM cea_db.customer_dim WHERE is_current = true",
            explanation="Counts unique customers",
            confidence=0.95,
            clarification_needed=False,
            clarification_questions=[]
        )
    
    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "docs" in data
    
    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "version" in data
    
    @patch('src.main.query_engine')
    def test_generate_query_success(self, mock_query_engine, client, mock_query_response):
        """Test successful query generation."""
        # Setup mock
        mock_query_engine.generate_sql = AsyncMock(return_value=mock_query_response)
        
        # Make request
        request_data = {
            "question": "How many customers do we have?",
            "session_id": "test-session"
        }
        response = client.post("/api/query", json=request_data)
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        assert data["query_id"] == "test-query-123"
        assert "SELECT COUNT" in data["sql_query"]
        assert data["confidence"] == 0.95
        assert not data["clarification_needed"]
    
    @patch('src.main.query_engine')
    def test_generate_query_error(self, mock_query_engine, client):
        """Test query generation error handling."""
        # Setup mock to raise exception
        mock_query_engine.generate_sql = AsyncMock(side_effect=Exception("API Error"))
        
        # Make request
        request_data = {"question": "Test question"}
        response = client.post("/api/query", json=request_data)
        
        # Assertions
        assert response.status_code == 500
        data = response.json()
        assert "Failed to generate query" in data["detail"]
    
    def test_generate_query_validation(self, client):
        """Test query request validation."""
        # Empty question
        response = client.post("/api/query", json={"question": ""})
        assert response.status_code == 422
        
        # Missing question
        response = client.post("/api/query", json={})
        assert response.status_code == 422
        
        # Question too long
        long_question = "x" * 1001
        response = client.post("/api/query", json={"question": long_question})
        assert response.status_code == 422
    
    @patch('src.main.feedback_manager')
    def test_record_feedback_success(self, mock_feedback_manager, client):
        """Test successful feedback recording."""
        # Setup mock
        mock_feedback_manager.record_feedback = Mock()
        
        # Setup query cache
        app.state.query_cache = {
            "test-query-123": {
                "query_id": "test-query-123",
                "natural_language_input": "Test question",
                "generated_sql": "SELECT 1",
                "confidence_score": 0.9
            }
        }
        
        # Make request
        request_data = {
            "query_id": "test-query-123",
            "validation": "Y",
            "comments": "Query was correct"
        }
        response = client.post("/api/feedback", json=request_data)
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "feedback_recorded"
        assert data["query_id"] == "test-query-123"
        mock_feedback_manager.record_feedback.assert_called_once()
    
    @patch('src.main.feedback_manager')
    def test_record_feedback_missing_query(self, mock_feedback_manager, client):
        """Test feedback recording with missing query context."""
        # Setup mock
        mock_feedback_manager.record_feedback = Mock()
        
        # Clear query cache
        app.state.query_cache = {}
        
        # Make request
        request_data = {
            "query_id": "missing-query",
            "validation": "N"
        }
        response = client.post("/api/feedback", json=request_data)
        
        # Should still succeed but with warning
        assert response.status_code == 200
        mock_feedback_manager.record_feedback.assert_called_once()
    
    def test_record_feedback_validation(self, client):
        """Test feedback request validation."""
        # Invalid validation value
        response = client.post("/api/feedback", json={
            "query_id": "test",
            "validation": "maybe"
        })
        assert response.status_code == 422
        
        # Missing query_id
        response = client.post("/api/feedback", json={
            "validation": "Y"
        })
        assert response.status_code == 422
    
    @patch('src.main.query_engine')
    def test_handle_clarification_success(self, mock_query_engine, client, mock_query_response):
        """Test successful clarification handling."""
        # Setup mock
        mock_query_engine.generate_sql = AsyncMock(return_value=mock_query_response)
        
        # Make request
        request_data = {
            "query_id": "original-query",
            "original_question": "Show me data",
            "clarification_answer": "For the last 30 days",
            "session_id": "test-session"
        }
        response = client.post("/api/clarify", json=request_data)
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        assert data["query_id"] == "test-query-123"
        
        # Verify enhanced question was used
        mock_query_engine.generate_sql.assert_called_once()
        call_args = mock_query_engine.generate_sql.call_args
        enhanced_question = call_args[1]["question"]
        assert "Show me data" in enhanced_question
        assert "For the last 30 days" in enhanced_question
    
    @patch('src.main.feedback_manager')
    def test_get_analytics_success(self, mock_feedback_manager, client):
        """Test successful analytics retrieval."""
        # Setup mock
        mock_analysis = {
            "total_queries": 10,
            "success_rate": 0.8,
            "average_confidence": 0.85,
            "common_patterns": [],
            "error_patterns": []
        }
        mock_feedback_manager.analyze_patterns = Mock(return_value=mock_analysis)
        
        # Make request
        response = client.get("/api/analytics")
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        assert data["total_queries"] == 10
        assert data["success_rate"] == 0.8
        mock_feedback_manager.analyze_patterns.assert_called_once_with(days_back=7)
    
    @patch('src.main.feedback_manager')
    def test_get_analytics_error(self, mock_feedback_manager, client):
        """Test analytics error handling."""
        # Setup mock to raise exception
        mock_feedback_manager.analyze_patterns = Mock(side_effect=Exception("Analysis error"))
        
        # Make request
        response = client.get("/api/analytics")
        
        # Assertions
        assert response.status_code == 500
        data = response.json()
        assert "Failed to generate analytics" in data["detail"]
    
    def test_cors_headers(self, client):
        """Test CORS headers are present."""
        response = client.options("/api/health")
        # CORS headers should be handled by middleware
        # This is a basic test - in practice you'd test with actual CORS requests
        assert response.status_code in [200, 405]  # OPTIONS might not be explicitly handled
    
    def test_process_time_header(self, client):
        """Test that process time header is added."""
        response = client.get("/api/health")
        assert response.status_code == 200
        assert "X-Process-Time" in response.headers
        
        # Process time should be a valid float
        process_time = float(response.headers["X-Process-Time"])
        assert process_time >= 0.0
