"""Configuration management for the application."""

import os
from typing import List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )
    
    # AWS Configuration
    aws_region: str = Field(default="us-east-1")
    bedrock_model_id: str = Field(default="anthropic.claude-3-sonnet-20240229-v1:0")
    
    # Application Configuration
    feedback_storage_path: str = Field(default="./feedback_data")
    log_level: str = Field(default="INFO")
    max_query_length: int = Field(default=1000)
    
    # Security Configuration
    session_secret_key: str = Field(default="dev-secret-key")
    cors_origins: str = Field(default="http://localhost:3000,http://127.0.0.1:3000")
    
    # Development Configuration
    environment: str = Field(default="development")
    debug: bool = Field(default=True)
    
    # API Configuration
    api_title: str = "Natural Language to SparkSQL API"
    api_version: str = "1.0.0"
    api_description: str = "Convert natural language questions to SparkSQL queries"
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins string into list."""
        return [origin.strip() for origin in self.cors_origins.split(',')]


# Global settings instance
settings = Settings()
