"""Tests for feedback manager."""

import json
import pytest
import tempfile
import shutil
from datetime import datetime, timedelta
from pathlib import Path

from src.feedback_manager import FeedbackManager
from src.models import FeedbackEntry


class TestFeedbackManager:
    """Test FeedbackManager class."""
    
    @pytest.fixture
    def temp_storage(self):
        """Create temporary storage directory for testing."""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def feedback_manager(self, temp_storage):
        """Create FeedbackManager instance with temporary storage."""
        return FeedbackManager(storage_path=temp_storage)
    
    @pytest.fixture
    def sample_feedback_data(self):
        """Sample feedback data for testing."""
        return {
            "query_id": "test-query-123",
            "natural_language_input": "How many customers do we have?",
            "generated_sql": "SELECT COUNT(DISTINCT nino) FROM cea_db.customer_dim WHERE is_current = true",
            "user_validation": "Y",
            "confidence_score": 0.95,
            "clarification_questions": [],
            "execution_time_ms": 150,
            "session_id": "test-session"
        }
    
    def test_initialization(self, temp_storage):
        """Test feedback manager initialization."""
        manager = FeedbackManager(storage_path=temp_storage)
        assert manager.storage_path == Path(temp_storage)
        assert manager.storage_path.exists()
    
    def test_ensure_storage_directory(self, temp_storage):
        """Test storage directory creation."""
        # Remove directory
        shutil.rmtree(temp_storage)
        assert not Path(temp_storage).exists()
        
        # Initialize manager should recreate it
        manager = FeedbackManager(storage_path=temp_storage)
        assert Path(temp_storage).exists()
    
    def test_record_feedback(self, feedback_manager, sample_feedback_data):
        """Test recording feedback to file."""
        feedback_manager.record_feedback(sample_feedback_data)
        
        # Check file was created
        date_str = datetime.utcnow().strftime("%Y-%m-%d")
        filename = feedback_manager.storage_path / f"feedback_{date_str}.json"
        assert filename.exists()
        
        # Check content
        with open(filename, "r") as f:
            content = f.read().strip()
            assert content
            
            # Parse JSON
            feedback_entry = json.loads(content)
            assert feedback_entry["query_id"] == "test-query-123"
            assert feedback_entry["user_validation"] == "Y"
            assert feedback_entry["confidence_score"] == 0.95
    
    def test_record_multiple_feedback(self, feedback_manager, sample_feedback_data):
        """Test recording multiple feedback entries."""
        # Record first entry
        feedback_manager.record_feedback(sample_feedback_data)
        
        # Record second entry
        sample_feedback_data["query_id"] = "test-query-456"
        sample_feedback_data["user_validation"] = "N"
        feedback_manager.record_feedback(sample_feedback_data)
        
        # Check file contains both entries
        date_str = datetime.utcnow().strftime("%Y-%m-%d")
        filename = feedback_manager.storage_path / f"feedback_{date_str}.json"
        
        with open(filename, "r") as f:
            lines = f.readlines()
            assert len(lines) == 2
            
            # Check both entries
            entry1 = json.loads(lines[0])
            entry2 = json.loads(lines[1])
            assert entry1["query_id"] == "test-query-123"
            assert entry2["query_id"] == "test-query-456"
    
    def test_load_feedback_entries(self, feedback_manager, sample_feedback_data):
        """Test loading feedback entries."""
        # Record some feedback
        feedback_manager.record_feedback(sample_feedback_data)
        
        sample_feedback_data["query_id"] = "test-query-456"
        feedback_manager.record_feedback(sample_feedback_data)
        
        # Load entries
        entries = feedback_manager.load_feedback_entries(days_back=1)
        
        assert len(entries) == 2
        assert all(isinstance(entry, FeedbackEntry) for entry in entries)
        assert entries[0].query_id == "test-query-123"
        assert entries[1].query_id == "test-query-456"
    
    def test_load_feedback_entries_empty(self, feedback_manager):
        """Test loading feedback entries when no files exist."""
        entries = feedback_manager.load_feedback_entries(days_back=7)
        assert entries == []
    
    def test_get_successful_queries(self, feedback_manager):
        """Test filtering successful queries."""
        # Record successful query
        successful_data = {
            "query_id": "success-1",
            "natural_language_input": "Count customers",
            "generated_sql": "SELECT COUNT(*) FROM customers",
            "user_validation": "Y",
            "confidence_score": 0.9
        }
        feedback_manager.record_feedback(successful_data)
        
        # Record failed query
        failed_data = {
            "query_id": "failed-1",
            "natural_language_input": "Bad query",
            "generated_sql": "SELECT * FROM nowhere",
            "user_validation": "N",
            "confidence_score": 0.3
        }
        feedback_manager.record_feedback(failed_data)
        
        # Get successful queries
        successful = feedback_manager.get_successful_queries(days_back=1, min_confidence=0.7)
        
        assert len(successful) == 1
        assert successful[0].query_id == "success-1"
        assert successful[0].user_validation == "Y"
    
    def test_analyze_patterns_empty(self, feedback_manager):
        """Test pattern analysis with no data."""
        analysis = feedback_manager.analyze_patterns(days_back=7)
        
        assert analysis["total_queries"] == 0
        assert analysis["success_rate"] == 0.0
        assert analysis["average_confidence"] == 0.0
        assert analysis["common_patterns"] == []
        assert analysis["error_patterns"] == []
    
    def test_analyze_patterns_with_data(self, feedback_manager):
        """Test pattern analysis with sample data."""
        # Add successful query
        successful_data = {
            "query_id": "success-1",
            "natural_language_input": "Count customers",
            "generated_sql": "SELECT COUNT(*) FROM cea_db.customer_dim WHERE is_current = true",
            "user_validation": "Y",
            "confidence_score": 0.9
        }
        feedback_manager.record_feedback(successful_data)
        
        # Add failed query
        failed_data = {
            "query_id": "failed-1",
            "natural_language_input": "Bad query",
            "generated_sql": "SELECT * FROM nowhere",
            "user_validation": "N",
            "confidence_score": 0.3
        }
        feedback_manager.record_feedback(failed_data)
        
        # Analyze patterns
        analysis = feedback_manager.analyze_patterns(days_back=1)
        
        assert analysis["total_queries"] == 2
        assert analysis["successful_queries"] == 1
        assert analysis["failed_queries"] == 1
        assert analysis["success_rate"] == 0.5
        assert analysis["average_confidence"] == 0.6
        assert len(analysis["common_patterns"]) > 0
        assert len(analysis["error_patterns"]) > 0
    
    def test_extract_query_patterns(self, feedback_manager):
        """Test query pattern extraction."""
        # Create successful entries with different patterns
        count_entry = FeedbackEntry(
            query_id="count-1",
            timestamp=datetime.utcnow(),
            natural_language_input="Count customers",
            generated_sql="SELECT COUNT(*) FROM cea_db.customer_dim",
            user_validation="Y",
            confidence_score=0.9
        )
        
        join_entry = FeedbackEntry(
            query_id="join-1", 
            timestamp=datetime.utcnow(),
            natural_language_input="Customer events",
            generated_sql="SELECT c.nino FROM cea_db.customer_dim c JOIN cea_db.event_fact e ON c.customer_sk = e.customer_fk",
            user_validation="Y",
            confidence_score=0.8
        )
        
        patterns = feedback_manager._extract_query_patterns([count_entry, join_entry])
        
        assert len(patterns) >= 2
        pattern_types = [p["type"] for p in patterns]
        assert "count_queries" in pattern_types
        assert "join_queries" in pattern_types
    
    def test_get_top_successful_examples(self, feedback_manager):
        """Test getting top successful examples."""
        # Add successful queries with different confidence scores
        for i, confidence in enumerate([0.95, 0.85, 0.75], 1):
            data = {
                "query_id": f"query-{i}",
                "natural_language_input": f"Question {i}",
                "generated_sql": f"SELECT {i} FROM test",
                "user_validation": "Y",
                "confidence_score": confidence
            }
            feedback_manager.record_feedback(data)
        
        # Get top examples
        examples = feedback_manager.get_top_successful_examples(limit=2, days_back=1)
        
        assert len(examples) == 2
        # Should be sorted by confidence (highest first)
        assert "Question 1" in examples[0]["question"]  # 0.95 confidence
        assert "Question 2" in examples[1]["question"]  # 0.85 confidence
        
        # Check response format
        for example in examples:
            assert "question" in example
            assert "response" in example
            response_data = json.loads(example["response"])
            assert "sql_query" in response_data
            assert "confidence" in response_data
