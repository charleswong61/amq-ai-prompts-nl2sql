"""Pydantic models for API requests and responses."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    """Request model for natural language query generation."""
    question: str = Field(..., min_length=1, max_length=1000, description="Natural language question")
    session_id: Optional[str] = Field(None, description="Session identifier for tracking")


class QueryResponse(BaseModel):
    """Response model for generated SQL query."""
    query_id: str = Field(..., description="Unique identifier for this query")
    sql_query: Optional[str] = Field(None, description="Generated SparkSQL query")
    explanation: str = Field(..., description="Explanation of the generated query")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score (0-1)")
    clarification_needed: bool = Field(..., description="Whether clarification is needed")
    clarification_questions: List[str] = Field(default_factory=list, description="Questions for clarification")


class FeedbackRequest(BaseModel):
    """Request model for user feedback on generated queries."""
    query_id: str = Field(..., description="Query identifier to provide feedback for")
    validation: str = Field(..., pattern="^[YN]$", description="User validation: Y (correct) or N (incorrect)")
    comments: Optional[str] = Field(None, max_length=500, description="Optional user comments")


class ClarificationRequest(BaseModel):
    """Request model for handling clarification responses."""
    query_id: str = Field(..., description="Original query identifier")
    original_question: str = Field(..., description="Original natural language question")
    clarification_answer: str = Field(..., min_length=1, max_length=500, description="User's clarification response")
    session_id: Optional[str] = Field(None, description="Session identifier")


class FeedbackEntry(BaseModel):
    """Model for storing feedback data."""
    query_id: str
    timestamp: datetime
    natural_language_input: str
    generated_sql: Optional[str]
    user_validation: str  # "Y" or "N"
    confidence_score: float
    clarification_questions: List[str] = Field(default_factory=list)
    error_details: Optional[str] = None
    execution_time_ms: Optional[int] = None
    session_id: Optional[str] = None
    user_comments: Optional[str] = None


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""
    status: str = Field(..., description="Service status")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Current timestamp")
    version: str = Field(default="1.0.0", description="API version")


class ErrorResponse(BaseModel):
    """Response model for API errors."""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    query_id: Optional[str] = Field(None, description="Query ID if applicable")
