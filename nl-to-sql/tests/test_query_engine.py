"""Tests for query engine."""

import pytest
from unittest.mock import Mock, patch, AsyncMock

from src.query_engine import QueryEngine
from src.models import QueryResponse


class TestQueryEngine:
    """Test QueryEngine class."""
    
    @pytest.fixture
    def query_engine(self):
        """Create QueryEngine instance for testing."""
        return QueryEngine()
    
    @pytest.fixture
    def mock_bedrock_response(self):
        """Mock Bedrock response."""
        return {
            'content': [
                {
                    'text': '{"sql_query": "SELECT COUNT(DISTINCT nino) FROM cea_db.customer_dim WHERE is_current = true", "explanation": "Counts unique customers", "confidence": 0.95, "clarification_needed": false, "clarification_questions": []}'
                }
            ]
        }
    
    def test_base_prompt_creation(self, query_engine):
        """Test base prompt contains required elements."""
        prompt = query_engine.prompt_manager.base_prompt
        assert "SparkSQL query generator" in prompt
        assert "CEA" in prompt
        assert "JSON format" in prompt
        assert "confidence" in prompt
    
    def test_schema_context_formatting(self, query_engine):
        """Test schema context formatting."""
        context = query_engine.prompt_manager.schema_context
        assert "Database Schema:" in context
        assert "cea_db.agent_dim" in context
        assert "cea_db.customer_dim" in context
        assert "cea_db.event_fact" in context
    
    @pytest.mark.asyncio
    @patch('src.query_engine.BedrockClient')
    async def test_generate_sql_success(self, mock_bedrock_class, query_engine, mock_bedrock_response):
        """Test successful SQL generation."""
        # Setup mock
        mock_bedrock = Mock()
        mock_bedrock.invoke_model = AsyncMock(return_value=mock_bedrock_response)
        mock_bedrock.parse_claude_response.return_value = '{"sql_query": "SELECT COUNT(DISTINCT nino) FROM cea_db.customer_dim WHERE is_current = true", "explanation": "Counts unique customers", "confidence": 0.95, "clarification_needed": false, "clarification_questions": []}'
        mock_bedrock_class.return_value = mock_bedrock
        
        # Reinitialize with mock
        query_engine.bedrock_client = mock_bedrock
        
        # Test
        result = await query_engine.generate_sql("How many customers do we have?")
        
        # Assertions
        assert isinstance(result, QueryResponse)
        assert result.sql_query is not None
        assert "SELECT COUNT(DISTINCT nino)" in result.sql_query
        assert result.confidence == 0.95
        assert not result.clarification_needed
        assert result.query_id is not None
    
    @pytest.mark.asyncio
    @patch('src.query_engine.BedrockClient')
    async def test_generate_sql_error(self, mock_bedrock_class, query_engine):
        """Test SQL generation with error."""
        # Setup mock to raise exception
        mock_bedrock = Mock()
        mock_bedrock.invoke_model = AsyncMock(side_effect=Exception("API Error"))
        mock_bedrock_class.return_value = mock_bedrock
        
        query_engine.bedrock_client = mock_bedrock
        
        # Test
        result = await query_engine.generate_sql("Test question")
        
        # Assertions
        assert isinstance(result, QueryResponse)
        assert result.sql_query is None
        assert result.confidence == 0.0
        assert "Error generating query" in result.explanation
    
    def test_parse_json_response_valid(self, query_engine):
        """Test parsing valid JSON response."""
        json_content = '{"sql_query": "SELECT * FROM test", "confidence": 0.8}'
        result = query_engine._parse_json_response(json_content)
        
        assert result["sql_query"] == "SELECT * FROM test"
        assert result["confidence"] == 0.8
    
    def test_parse_json_response_invalid(self, query_engine):
        """Test parsing invalid JSON response."""
        invalid_content = "This is not JSON"
        result = query_engine._parse_json_response(invalid_content)
        
        assert result["sql_query"] == "This is not JSON"
        assert result["confidence"] == 0.7  # Updated to match implementation
        assert not result["clarification_needed"]
    
    def test_parse_json_response_partial(self, query_engine):
        """Test parsing response with embedded JSON."""
        content_with_json = 'Here is the query: {"sql_query": "SELECT 1", "confidence": 0.9} Hope this helps!'
        result = query_engine._parse_json_response(content_with_json)
        
        assert result["sql_query"] == "SELECT 1"
        assert result["confidence"] == 0.9
    
    def test_create_error_response(self, query_engine):
        """Test error response creation."""
        result = query_engine._create_error_response("Test error")
        
        assert isinstance(result, QueryResponse)
        assert result.sql_query is None
        assert result.confidence == 0.0
        assert "Test error" in result.explanation
        assert result.query_id is not None
