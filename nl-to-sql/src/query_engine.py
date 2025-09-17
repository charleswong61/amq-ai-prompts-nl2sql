"""Core query engine for natural language to SQL conversion."""

import json
import uuid
import logging
from typing import Dict, Any, Optional

from .bedrock_client import BedrockClient
from .prompt_manager import PromptManager
from .models import QueryResponse

logger = logging.getLogger(__name__)


class QueryEngine:
    """Core engine for converting natural language to SparkSQL queries."""
    
    def __init__(self):
        """Initialize query engine."""
        self.bedrock_client = BedrockClient()
        self.prompt_manager = PromptManager()
    
    async def generate_sql(self, question: str, session_context: Optional[Dict] = None) -> QueryResponse:
        """
        Generate SparkSQL query from natural language question.
        
        Args:
            question: Natural language question
            session_context: Optional session context for personalization
            
        Returns:
            QueryResponse with generated SQL and metadata
        """
        try:
            # Build enhanced prompt with relevant examples
            full_prompt = self.prompt_manager.build_prompt(question, session_context)
            
            # Call Bedrock
            response = await self.bedrock_client.invoke_model(full_prompt)
            content = self.bedrock_client.parse_claude_response(response)
            
            # Parse JSON response
            parsed_response = self._parse_json_response(content)
            
            # Generate query ID
            query_id = str(uuid.uuid4())
            
            return QueryResponse(
                query_id=query_id,
                sql_query=parsed_response.get("sql_query"),
                explanation=parsed_response.get("explanation", "Generated SQL query"),
                confidence=float(parsed_response.get("confidence", 0.5)),
                clarification_needed=bool(parsed_response.get("clarification_needed", False)),
                clarification_questions=parsed_response.get("clarification_questions", [])
            )
            
        except Exception as e:
            logger.error(f"Error generating SQL: {str(e)}")
            return self._create_error_response(str(e))
    
    def _parse_json_response(self, content: str) -> Dict[str, Any]:
        """Parse JSON response from Claude."""
        try:
            # Try to find JSON in the response
            start_idx = content.find('{')
            end_idx = content.rfind('}') + 1
            
            if start_idx >= 0 and end_idx > start_idx:
                json_str = content[start_idx:end_idx]
                return json.loads(json_str)
            else:
                # Fallback: create response from plain text
                return {
                    "sql_query": content.strip(),
                    "explanation": "Generated SQL query",
                    "confidence": 0.7,
                    "clarification_needed": False,
                    "clarification_questions": []
                }
                
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse JSON response: {str(e)}")
            return {
                "sql_query": content.strip(),
                "explanation": "Generated SQL query (JSON parse failed)",
                "confidence": 0.5,
                "clarification_needed": False,
                "clarification_questions": []
            }
    
    def _create_error_response(self, error_message: str) -> QueryResponse:
        """Create error response for failed queries."""
        return QueryResponse(
            query_id=str(uuid.uuid4()),
            sql_query=None,
            explanation=f"Error generating query: {error_message}",
            confidence=0.0,
            clarification_needed=False,
            clarification_questions=[]
        )
