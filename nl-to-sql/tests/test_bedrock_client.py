"""Tests for Bedrock client."""

import json
import pytest
from unittest.mock import Mock, patch, MagicMock
from botocore.exceptions import ClientError

from src.bedrock_client import BedrockClient


class TestBedrockClient:
    """Test BedrockClient class."""
    
    @pytest.fixture
    def bedrock_client(self):
        """Create BedrockClient instance for testing."""
        return BedrockClient()
    
    @pytest.fixture
    def mock_response(self):
        """Mock successful Bedrock response."""
        return {
            'body': MagicMock(),
            'ResponseMetadata': {'HTTPStatusCode': 200}
        }
    
    @pytest.fixture
    def claude_response_body(self):
        """Mock Claude response body."""
        return {
            'content': [
                {
                    'text': '{"sql_query": "SELECT COUNT(*) FROM cea_db.customer_dim", "confidence": 0.95}'
                }
            ],
            'usage': {'input_tokens': 100, 'output_tokens': 50}
        }
    
    @pytest.mark.asyncio
    @patch('boto3.client')
    async def test_invoke_model_success(self, mock_boto_client, bedrock_client, mock_response, claude_response_body):
        """Test successful model invocation."""
        # Setup mocks
        mock_client = Mock()
        mock_boto_client.return_value = mock_client
        
        mock_response['body'].read.return_value = json.dumps(claude_response_body).encode()
        mock_client.invoke_model.return_value = mock_response
        
        # Reinitialize client with mocked boto3
        bedrock_client.client = mock_client
        
        # Test
        result = await bedrock_client.invoke_model("Test prompt")
        
        # Assertions
        assert result == claude_response_body
        mock_client.invoke_model.assert_called_once()
        call_args = mock_client.invoke_model.call_args
        assert call_args[1]['modelId'] == bedrock_client.model_id
        assert 'body' in call_args[1]
        assert 'contentType' in call_args[1]
    
    @pytest.mark.asyncio
    @patch('boto3.client')
    async def test_invoke_model_client_error(self, mock_boto_client, bedrock_client):
        """Test ClientError handling."""
        mock_client = Mock()
        mock_boto_client.return_value = mock_client
        bedrock_client.client = mock_client
        
        # Setup error
        error_response = {
            'Error': {
                'Code': 'ValidationException',
                'Message': 'Invalid model ID'
            }
        }
        mock_client.invoke_model.side_effect = ClientError(error_response, 'InvokeModel')
        
        # Test
        with pytest.raises(Exception) as exc_info:
            await bedrock_client.invoke_model("Test prompt")
        
        assert "Bedrock API error" in str(exc_info.value)
        assert "Invalid model ID" in str(exc_info.value)
    
    def test_parse_claude_response_success(self, bedrock_client, claude_response_body):
        """Test successful response parsing."""
        result = bedrock_client.parse_claude_response(claude_response_body)
        expected = '{"sql_query": "SELECT COUNT(*) FROM cea_db.customer_dim", "confidence": 0.95}'
        assert result == expected
    
    def test_parse_claude_response_empty(self, bedrock_client):
        """Test parsing empty response."""
        empty_response = {'content': []}
        result = bedrock_client.parse_claude_response(empty_response)
        assert result == ""
    
    def test_parse_claude_response_malformed(self, bedrock_client):
        """Test parsing malformed response."""
        malformed_response = {'invalid': 'structure'}
        result = bedrock_client.parse_claude_response(malformed_response)
        assert result == ""
