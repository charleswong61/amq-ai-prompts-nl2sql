"""Tests for configuration management."""

import os
import pytest
from src.config import Settings


class TestSettings:
    """Test Settings configuration."""
    
    def test_default_settings(self, monkeypatch):
        """Test default configuration values."""
        # Clear environment variables that might interfere
        monkeypatch.delenv("AWS_REGION", raising=False)
        monkeypatch.delenv("BEDROCK_MODEL_ID", raising=False)
        monkeypatch.delenv("LOG_LEVEL", raising=False)
        
        settings = Settings()
        assert settings.aws_region == "us-east-1"
        assert settings.bedrock_model_id == "anthropic.claude-3-sonnet-20240229-v1:0"
        assert settings.feedback_storage_path == "./feedback_data"
        assert settings.log_level == "INFO"
        assert settings.max_query_length == 1000
        assert settings.environment == "development"
        assert settings.debug is True
        assert settings.api_title == "Natural Language to SparkSQL API"
        assert settings.api_version == "1.0.0"
    
    def test_cors_origins_default(self, monkeypatch):
        """Test default CORS origins."""
        monkeypatch.delenv("CORS_ORIGINS", raising=False)
        settings = Settings()
        expected_origins = ["http://localhost:3000", "http://127.0.0.1:3000"]
        assert settings.cors_origins_list == expected_origins
    
    def test_environment_override(self, monkeypatch):
        """Test environment variable override."""
        monkeypatch.setenv("AWS_REGION", "eu-west-1")
        monkeypatch.setenv("LOG_LEVEL", "DEBUG")
        monkeypatch.setenv("MAX_QUERY_LENGTH", "2000")
        
        settings = Settings()
        assert settings.aws_region == "eu-west-1"
        assert settings.log_level == "DEBUG"
        assert settings.max_query_length == 2000
    
    def test_cors_origins_parsing(self, monkeypatch):
        """Test CORS origins parsing from environment."""
        monkeypatch.setenv("CORS_ORIGINS", "http://localhost:3000,http://example.com,https://app.example.com")
        
        settings = Settings()
        expected_origins = ["http://localhost:3000", "http://example.com", "https://app.example.com"]
        assert settings.cors_origins_list == expected_origins
