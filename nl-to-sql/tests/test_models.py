"""Tests for Pydantic models."""

import pytest
from datetime import datetime
from pydantic import ValidationError

from src.models import (
    QueryRequest, 
    QueryResponse, 
    FeedbackRequest, 
    ClarificationRequest,
    FeedbackEntry,
    HealthResponse,
    ErrorResponse
)


class TestQueryRequest:
    """Test QueryRequest model."""
    
    def test_valid_query_request(self):
        """Test valid query request creation."""
        request = QueryRequest(
            question="How many customers do we have?",
            session_id="test-session-123"
        )
        assert request.question == "How many customers do we have?"
        assert request.session_id == "test-session-123"
    
    def test_query_request_without_session(self):
        """Test query request without session ID."""
        request = QueryRequest(question="How many customers do we have?")
        assert request.question == "How many customers do we have?"
        assert request.session_id is None
    
    def test_empty_question_validation(self):
        """Test validation fails for empty question."""
        with pytest.raises(ValidationError):
            QueryRequest(question="")
    
    def test_long_question_validation(self):
        """Test validation fails for overly long question."""
        long_question = "x" * 1001
        with pytest.raises(ValidationError):
            QueryRequest(question=long_question)


class TestQueryResponse:
    """Test QueryResponse model."""
    
    def test_valid_query_response(self):
        """Test valid query response creation."""
        response = QueryResponse(
            query_id="test-query-123",
            sql_query="SELECT COUNT(*) FROM cea_db.customer_dim",
            explanation="Counts all customers",
            confidence=0.95,
            clarification_needed=False,
            clarification_questions=[]
        )
        assert response.query_id == "test-query-123"
        assert response.confidence == 0.95
        assert not response.clarification_needed
    
    def test_clarification_needed_response(self):
        """Test response requiring clarification."""
        response = QueryResponse(
            query_id="test-query-123",
            sql_query=None,
            explanation="Need clarification",
            confidence=0.0,
            clarification_needed=True,
            clarification_questions=["Which time period?", "Current records only?"]
        )
        assert response.sql_query is None
        assert response.clarification_needed
        assert len(response.clarification_questions) == 2
    
    def test_confidence_validation(self):
        """Test confidence score validation."""
        with pytest.raises(ValidationError):
            QueryResponse(
                query_id="test",
                explanation="test",
                confidence=1.5,  # Invalid: > 1.0
                clarification_needed=False
            )


class TestFeedbackRequest:
    """Test FeedbackRequest model."""
    
    def test_valid_feedback_request(self):
        """Test valid feedback request creation."""
        request = FeedbackRequest(
            query_id="test-query-123",
            validation="Y",
            comments="Query was correct"
        )
        assert request.query_id == "test-query-123"
        assert request.validation == "Y"
        assert request.comments == "Query was correct"
    
    def test_validation_regex(self):
        """Test validation field regex."""
        # Valid values
        FeedbackRequest(query_id="test", validation="Y")
        FeedbackRequest(query_id="test", validation="N")
        
        # Invalid values
        with pytest.raises(ValidationError):
            FeedbackRequest(query_id="test", validation="yes")
        
        with pytest.raises(ValidationError):
            FeedbackRequest(query_id="test", validation="X")


class TestFeedbackEntry:
    """Test FeedbackEntry model."""
    
    def test_valid_feedback_entry(self):
        """Test valid feedback entry creation."""
        entry = FeedbackEntry(
            query_id="test-query-123",
            timestamp=datetime.utcnow(),
            natural_language_input="How many customers?",
            generated_sql="SELECT COUNT(*) FROM cea_db.customer_dim",
            user_validation="Y",
            confidence_score=0.95,
            execution_time_ms=150
        )
        assert entry.query_id == "test-query-123"
        assert entry.user_validation == "Y"
        assert entry.confidence_score == 0.95


class TestHealthResponse:
    """Test HealthResponse model."""
    
    def test_health_response_defaults(self):
        """Test health response with defaults."""
        response = HealthResponse(status="healthy")
        assert response.status == "healthy"
        assert response.version == "1.0.0"
        assert isinstance(response.timestamp, datetime)


def test_smoke_test():
    """Basic smoke test to verify imports work."""
    assert QueryRequest is not None
    assert QueryResponse is not None
    assert FeedbackRequest is not None
