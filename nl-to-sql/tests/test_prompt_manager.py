"""Tests for prompt manager."""

import pytest
from src.prompt_manager import PromptManager


class TestPromptManager:
    """Test PromptManager class."""
    
    @pytest.fixture
    def prompt_manager(self):
        """Create PromptManager instance for testing."""
        return PromptManager()
    
    def test_initialization(self, prompt_manager):
        """Test prompt manager initialization."""
        assert prompt_manager.base_prompt is not None
        assert len(prompt_manager.few_shot_examples) > 0
        assert prompt_manager.schema_context is not None
    
    def test_base_prompt_content(self, prompt_manager):
        """Test base prompt contains required elements."""
        prompt = prompt_manager.base_prompt
        assert "SparkSQL query generator" in prompt
        assert "CEA" in prompt
        assert "JSON format" in prompt
        assert "confidence" in prompt
        assert "clarification_needed" in prompt
    
    def test_schema_context_formatting(self, prompt_manager):
        """Test schema context formatting."""
        context = prompt_manager.schema_context
        assert "Database Schema:" in context
        assert "cea_db.agent_dim" in context
        assert "cea_db.customer_dim" in context
        assert "cea_db.event_fact" in context
        assert "Table Relationships:" in context
        assert "Business Key Mappings:" in context
    
    def test_few_shot_examples_structure(self, prompt_manager):
        """Test few-shot examples have correct structure."""
        examples = prompt_manager.few_shot_examples
        assert len(examples) >= 3  # Should have at least 3 examples
        
        for example in examples:
            assert "question" in example
            assert "response" in example
            assert isinstance(example["question"], str)
            assert isinstance(example["response"], str)
            # Response should be valid JSON format
            assert "sql_query" in example["response"]
            assert "confidence" in example["response"]
    
    def test_build_prompt_basic(self, prompt_manager):
        """Test basic prompt building."""
        question = "How many customers do we have?"
        prompt = prompt_manager.build_prompt(question)
        
        assert prompt_manager.base_prompt in prompt
        assert prompt_manager.schema_context in prompt
        assert question in prompt
        assert "Relevant Examples:" in prompt
    
    def test_get_relevant_examples(self, prompt_manager):
        """Test relevant example selection."""
        # Test customer-related question
        customer_examples = prompt_manager._get_relevant_examples("How many customers?")
        assert len(customer_examples) <= 3
        assert len(customer_examples) > 0
        
        # Test agent-related question
        agent_examples = prompt_manager._get_relevant_examples("Show agent performance")
        assert len(agent_examples) <= 3
        assert len(agent_examples) > 0
    
    def test_similarity_scoring(self, prompt_manager):
        """Test similarity scoring between questions."""
        # Similar questions should have higher scores
        score1 = prompt_manager._calculate_similarity_score(
            "how many customers", "how many customers do we have"
        )
        score2 = prompt_manager._calculate_similarity_score(
            "how many customers", "show agent performance"
        )
        
        assert score1 > score2
        assert 0.0 <= score1 <= 1.0
        assert 0.0 <= score2 <= 1.0
    
    def test_similarity_scoring_keywords(self, prompt_manager):
        """Test keyword-based similarity scoring."""
        # Test count-related questions
        count_score = prompt_manager._calculate_similarity_score(
            "count customers", "how many customers"
        )
        assert count_score > 0.0
        
        # Test performance-related questions
        perf_score = prompt_manager._calculate_similarity_score(
            "agent performance", "team performance"
        )
        assert perf_score > 0.0
        
        # Test unrelated questions
        unrelated_score = prompt_manager._calculate_similarity_score(
            "count customers", "show trends"
        )
        assert unrelated_score >= 0.0
    
    def test_format_examples(self, prompt_manager):
        """Test example formatting."""
        examples = [
            {"question": "Test question", "response": "Test response"}
        ]
        formatted = prompt_manager._format_examples(examples)
        
        assert "Relevant Examples:" in formatted
        assert "Example 1:" in formatted
        assert "Test question" in formatted
        assert "Test response" in formatted
    
    def test_format_examples_empty(self, prompt_manager):
        """Test formatting empty examples list."""
        formatted = prompt_manager._format_examples([])
        assert formatted == ""
    
    def test_add_successful_example(self, prompt_manager):
        """Test adding successful examples."""
        initial_count = len(prompt_manager.few_shot_examples)
        
        prompt_manager.add_successful_example(
            "Test question",
            '{"sql_query": "SELECT 1", "confidence": 0.9}'
        )
        
        assert len(prompt_manager.few_shot_examples) == initial_count + 1
        
        # Check the added example
        last_example = prompt_manager.few_shot_examples[-1]
        assert last_example["question"] == "Test question"
        assert "SELECT 1" in last_example["response"]
    
    def test_example_limit(self, prompt_manager):
        """Test that examples are limited to prevent prompt bloat."""
        # Add many examples
        for i in range(15):
            prompt_manager.add_successful_example(
                f"Question {i}",
                f'{{"sql_query": "SELECT {i}", "confidence": 0.9}}'
            )
        
        # Should be limited to max_examples (10)
        assert len(prompt_manager.few_shot_examples) <= 10
