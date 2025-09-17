"""AWS Bedrock client for Claude Sonnet-4 integration."""

import json
import logging
from typing import Dict, Any, Optional
import boto3
from botocore.exceptions import ClientError, BotoCoreError

from .config import settings

logger = logging.getLogger(__name__)


class BedrockClient:
    """AWS Bedrock client for Claude model integration."""
    
    def __init__(self):
        """Initialize Bedrock client."""
        self.client = boto3.client(
            'bedrock-runtime',
            region_name=settings.aws_region
        )
        self.model_id = settings.bedrock_model_id
    
    async def invoke_model(self, prompt: str) -> Dict[str, Any]:
        """
        Invoke Claude model with the given prompt.
        
        Args:
            prompt: The prompt to send to Claude
            
        Returns:
            Dict containing the model response
            
        Raises:
            Exception: If the API call fails
        """
        try:
            # Prepare request body for Claude
            request_body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 4000,
                "temperature": 0.1,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
            
            logger.info(f"Invoking Bedrock model: {self.model_id}")
            
            # Make the API call
            response = self.client.invoke_model(
                modelId=self.model_id,
                body=json.dumps(request_body),
                contentType='application/json',
                accept='application/json'
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            logger.info("Successfully received response from Bedrock")
            
            return response_body
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(f"Bedrock API error: {error_code} - {error_message}")
            raise Exception(f"Bedrock API error: {error_message}")
            
        except BotoCoreError as e:
            logger.error(f"Boto3 error: {str(e)}")
            raise Exception(f"AWS connection error: {str(e)}")
            
        except Exception as e:
            logger.error(f"Unexpected error invoking Bedrock: {str(e)}")
            raise Exception(f"Failed to invoke Bedrock model: {str(e)}")
    
    def parse_claude_response(self, response: Dict[str, Any]) -> str:
        """
        Parse Claude response to extract the content.
        
        Args:
            response: Raw response from Bedrock
            
        Returns:
            Extracted content string
        """
        try:
            if 'content' in response and len(response['content']) > 0:
                return response['content'][0]['text']
            else:
                logger.warning("No content found in Claude response")
                return ""
                
        except (KeyError, IndexError, TypeError) as e:
            logger.error(f"Error parsing Claude response: {str(e)}")
            return ""
