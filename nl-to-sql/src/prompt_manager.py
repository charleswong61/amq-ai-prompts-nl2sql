"""Prompt management system for enhanced SQL generation."""

import logging
from typing import Dict, List, Optional, Any

from .schema import CEA_SCHEMA, COMMON_PATTERNS

logger = logging.getLogger(__name__)


class PromptManager:
    """Manages prompt templates and few-shot examples for SQL generation."""
    
    def __init__(self):
        """Initialize prompt manager with base templates and examples."""
        self.base_prompt = self._create_base_prompt()
        self.few_shot_examples = self._create_few_shot_examples()
        self.schema_context = self._format_schema_context()
    
    def _create_base_prompt(self) -> str:
        """Create the base system prompt."""
        return """You are an expert SparkSQL query generator for a CEA (Customer Event Analytics) database.

Your task:
1. Convert natural language questions to valid SparkSQL queries
2. Use only tables and columns from the provided schema
3. Return results in JSON format with query and explanation
4. Ask clarifying questions if the request is ambiguous

Output format:
{
  "sql_query": "SELECT ...",
  "explanation": "This query...",
  "confidence": 0.95,
  "clarification_needed": false,
  "clarification_questions": []
}

Important guidelines:
- Use business keys: nino for customers, staffno for agents, source_event_id for events
- Default to is_current = true for dimension tables unless historical data is requested
- Use proper JOIN syntax for relationships between tables
- Include appropriate WHERE clauses to filter data
- Return confidence score between 0.0 and 1.0
- If the question is ambiguous, set clarification_needed = true and provide specific questions"""
    
    def _format_schema_context(self) -> str:
        """Format the CEA schema for prompts."""
        context = "\nDatabase Schema:\n\n"
        
        for table_name, table_info in CEA_SCHEMA["tables"].items():
            context += f"Table: {table_name}\n"
            context += f"Description: {table_info['description']}\n"
            context += f"Primary Key: {table_info['primary_key']}\n"
            context += f"Business Key: {table_info['business_key']}\n"
            context += "Key Columns:\n"
            
            # Show only key columns to keep prompt concise
            key_columns = ['agent_sk', 'staffno', 'is_current', 'customer_sk', 'nino', 
                          'event_sk', 'source_event_id', 'completed_by_agent_fk', 'customer_fk']
            
            for col_name, col_info in table_info["columns"].items():
                if col_name in key_columns:
                    context += f"  - {col_name} ({col_info['type']}): {col_info.get('description', '')}\n"
            
            context += "\n"
        
        context += "Table Relationships:\n"
        for rel_name, rel_info in CEA_SCHEMA["relationships"].items():
            context += f"- {rel_name}: {rel_info['join']}\n"
        
        context += f"\nBusiness Key Mappings:\n"
        for entity, key in CEA_SCHEMA["business_keys"].items():
            context += f"- {entity}: {key}\n"
        
        return context
    
    def _create_few_shot_examples(self) -> List[Dict[str, str]]:
        """Create few-shot examples for common CEA queries."""
        return [
            {
                "question": "How many customers do we have?",
                "response": """{
  "sql_query": "SELECT COUNT(DISTINCT nino) FROM cea_db.customer_dim WHERE is_current = true",
  "explanation": "Counts unique customers using NINO identifier, filtering for current records only",
  "confidence": 0.98,
  "clarification_needed": false,
  "clarification_questions": []
}"""
            },
            {
                "question": "Show me agent performance by team",
                "response": """{
  "sql_query": "SELECT a.uc_team_name, a.staffno, COUNT(e.event_sk) as event_count FROM cea_db.agent_dim a JOIN cea_db.event_fact e ON a.agent_sk = e.completed_by_agent_fk WHERE a.is_current = true GROUP BY a.uc_team_name, a.staffno ORDER BY a.uc_team_name, event_count DESC",
  "explanation": "Shows event counts by agent grouped by team, using current agent records only",
  "confidence": 0.92,
  "clarification_needed": false,
  "clarification_questions": []
}"""
            },
            {
                "question": "What are the recent event trends?",
                "response": """{
  "sql_query": "SELECT DATE(event_initiated_ts) as event_date, COUNT(*) as event_count FROM cea_db.event_fact WHERE event_initiated_ts >= DATE_SUB(CURRENT_DATE(), 30) GROUP BY DATE(event_initiated_ts) ORDER BY event_date DESC",
  "explanation": "Shows daily event counts for the last 30 days, ordered by most recent first",
  "confidence": 0.90,
  "clarification_needed": false,
  "clarification_questions": []
}"""
            },
            {
                "question": "Find customers with events",
                "response": """{
  "sql_query": "SELECT DISTINCT c.nino, c.uc_site_name FROM cea_db.customer_dim c JOIN cea_db.event_fact e ON c.customer_sk = e.customer_fk WHERE c.is_current = true",
  "explanation": "Returns unique customers who have associated events, showing their NINO and site",
  "confidence": 0.88,
  "clarification_needed": false,
  "clarification_questions": []
}"""
            },
            {
                "question": "Show me team leaders",
                "response": """{
  "sql_query": "SELECT staffno, uc_team_name, uc_site_name FROM cea_db.agent_dim WHERE uc_is_team_leader = true AND is_current = true ORDER BY uc_team_name",
  "explanation": "Lists all current team leaders with their team and site information",
  "confidence": 0.95,
  "clarification_needed": false,
  "clarification_questions": []
}"""
            }
        ]
    
    def build_prompt(self, question: str, context: Optional[Dict] = None) -> str:
        """
        Build enhanced prompt with context and relevant examples.
        
        Args:
            question: Natural language question
            context: Optional context for personalization
            
        Returns:
            Complete prompt string
        """
        # Get relevant examples
        relevant_examples = self._get_relevant_examples(question)
        
        # Build complete prompt
        prompt_parts = [
            self.base_prompt,
            self.schema_context,
            self._format_examples(relevant_examples),
            f"\nQuestion: {question}\n\nGenerate the SparkSQL query:"
        ]
        
        return "\n".join(prompt_parts)
    
    def _get_relevant_examples(self, question: str, max_examples: int = 3) -> List[Dict[str, str]]:
        """
        Get relevant few-shot examples based on question similarity.
        
        Args:
            question: Natural language question
            max_examples: Maximum number of examples to return
            
        Returns:
            List of relevant examples
        """
        question_lower = question.lower()
        scored_examples = []
        
        # Simple keyword-based scoring for MVP
        for example in self.few_shot_examples:
            score = self._calculate_similarity_score(question_lower, example["question"].lower())
            scored_examples.append((score, example))
        
        # Sort by score and return top examples
        scored_examples.sort(key=lambda x: x[0], reverse=True)
        return [example for _, example in scored_examples[:max_examples]]
    
    def _calculate_similarity_score(self, question: str, example_question: str) -> float:
        """
        Calculate similarity score between questions using keyword matching.
        
        Args:
            question: User's question
            example_question: Example question
            
        Returns:
            Similarity score (0.0 to 1.0)
        """
        # Keywords that indicate query type
        keywords = {
            'count': ['count', 'how many', 'number of', 'total'],
            'performance': ['performance', 'agent', 'staff', 'team'],
            'trends': ['trends', 'recent', 'over time', 'daily', 'monthly'],
            'customers': ['customer', 'claimant', 'nino'],
            'events': ['event', 'activity', 'interaction'],
            'leaders': ['leader', 'manager', 'supervisor']
        }
        
        question_keywords = set()
        example_keywords = set()
        
        # Extract keywords from both questions
        for category, words in keywords.items():
            for word in words:
                if word in question:
                    question_keywords.add(category)
                if word in example_question:
                    example_keywords.add(category)
        
        # Calculate Jaccard similarity
        if not question_keywords and not example_keywords:
            return 0.0
        
        intersection = len(question_keywords.intersection(example_keywords))
        union = len(question_keywords.union(example_keywords))
        
        return intersection / union if union > 0 else 0.0
    
    def _format_examples(self, examples: List[Dict[str, str]]) -> str:
        """Format examples for inclusion in prompt."""
        if not examples:
            return ""
        
        formatted = "\nRelevant Examples:\n"
        for i, example in enumerate(examples, 1):
            formatted += f"\nExample {i}:\n"
            formatted += f"Question: {example['question']}\n"
            formatted += f"Response: {example['response']}\n"
        
        return formatted
    
    def add_successful_example(self, question: str, response: str):
        """
        Add a new successful example to the few-shot collection.
        
        Args:
            question: Natural language question
            response: Successful JSON response
        """
        new_example = {
            "question": question,
            "response": response
        }
        
        # Add to examples (could implement deduplication logic here)
        self.few_shot_examples.append(new_example)
        
        # Keep only the most recent N examples to prevent prompt bloat
        max_examples = 10
        if len(self.few_shot_examples) > max_examples:
            self.few_shot_examples = self.few_shot_examples[-max_examples:]
        
        logger.info(f"Added successful example: {question[:50]}...")
