"""Feedback collection and analysis system."""

import json
import os
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from pathlib import Path

from .models import FeedbackEntry
from .config import settings

logger = logging.getLogger(__name__)


class FeedbackManager:
    """Manages user feedback collection and pattern analysis."""
    
    def __init__(self, storage_path: Optional[str] = None):
        """
        Initialize feedback manager.
        
        Args:
            storage_path: Path to store feedback files (defaults to config setting)
        """
        self.storage_path = Path(storage_path or settings.feedback_storage_path)
        self.ensure_storage_directory()
    
    def ensure_storage_directory(self):
        """Ensure the storage directory exists."""
        try:
            self.storage_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"Feedback storage directory ready: {self.storage_path}")
        except Exception as e:
            logger.error(f"Failed to create storage directory: {str(e)}")
            raise
    
    def record_feedback(self, feedback_data: Dict[str, Any]):
        """
        Record user feedback to JSON file.
        
        Args:
            feedback_data: Dictionary containing feedback information
        """
        try:
            # Create feedback entry
            feedback_entry = FeedbackEntry(
                query_id=feedback_data.get("query_id"),
                timestamp=datetime.utcnow(),
                natural_language_input=feedback_data.get("natural_language_input", ""),
                generated_sql=feedback_data.get("generated_sql"),
                user_validation=feedback_data.get("user_validation", "N"),
                confidence_score=feedback_data.get("confidence_score", 0.0),
                clarification_questions=feedback_data.get("clarification_questions", []),
                error_details=feedback_data.get("error_details"),
                execution_time_ms=feedback_data.get("execution_time_ms"),
                session_id=feedback_data.get("session_id"),
                user_comments=feedback_data.get("user_comments")
            )
            
            # Get daily log file
            date_str = datetime.utcnow().strftime("%Y-%m-%d")
            filename = self.storage_path / f"feedback_{date_str}.json"
            
            # Append to file
            with open(filename, "a", encoding="utf-8") as f:
                f.write(feedback_entry.model_dump_json() + "\n")
            
            logger.info(f"Recorded feedback for query {feedback_entry.query_id}")
            
        except Exception as e:
            logger.error(f"Failed to record feedback: {str(e)}")
            raise
    
    def load_feedback_entries(self, days_back: int = 7) -> List[FeedbackEntry]:
        """
        Load feedback entries from recent days.
        
        Args:
            days_back: Number of days to look back
            
        Returns:
            List of feedback entries
        """
        entries = []
        end_date = datetime.utcnow().date()
        start_date = end_date - timedelta(days=days_back)
        
        try:
            current_date = start_date
            while current_date <= end_date:
                date_str = current_date.strftime("%Y-%m-%d")
                filename = self.storage_path / f"feedback_{date_str}.json"
                
                if filename.exists():
                    with open(filename, "r", encoding="utf-8") as f:
                        for line in f:
                            line = line.strip()
                            if line:
                                try:
                                    entry_data = json.loads(line)
                                    entry = FeedbackEntry(**entry_data)
                                    entries.append(entry)
                                except (json.JSONDecodeError, ValueError) as e:
                                    logger.warning(f"Skipping invalid feedback entry: {str(e)}")
                
                current_date += timedelta(days=1)
            
            logger.info(f"Loaded {len(entries)} feedback entries from last {days_back} days")
            return entries
            
        except Exception as e:
            logger.error(f"Failed to load feedback entries: {str(e)}")
            return []
    
    def get_successful_queries(self, days_back: int = 7, min_confidence: float = 0.7) -> List[FeedbackEntry]:
        """
        Get successful queries based on user validation and confidence.
        
        Args:
            days_back: Number of days to look back
            min_confidence: Minimum confidence score
            
        Returns:
            List of successful feedback entries
        """
        all_entries = self.load_feedback_entries(days_back)
        
        successful = [
            entry for entry in all_entries
            if entry.user_validation == "Y" 
            and entry.confidence_score >= min_confidence
            and entry.generated_sql is not None
        ]
        
        logger.info(f"Found {len(successful)} successful queries")
        return successful
    
    def analyze_patterns(self, days_back: int = 7) -> Dict[str, Any]:
        """
        Analyze feedback patterns and generate insights.
        
        Args:
            days_back: Number of days to analyze
            
        Returns:
            Dictionary containing analysis results
        """
        try:
            entries = self.load_feedback_entries(days_back)
            
            if not entries:
                return {
                    "total_queries": 0,
                    "success_rate": 0.0,
                    "average_confidence": 0.0,
                    "common_patterns": [],
                    "error_patterns": []
                }
            
            # Basic statistics
            total_queries = len(entries)
            successful_queries = [e for e in entries if e.user_validation == "Y"]
            failed_queries = [e for e in entries if e.user_validation == "N"]
            
            success_rate = len(successful_queries) / total_queries if total_queries > 0 else 0.0
            average_confidence = sum(e.confidence_score for e in entries) / total_queries
            
            # Analyze common patterns in successful queries
            common_patterns = self._extract_query_patterns(successful_queries)
            
            # Analyze error patterns
            error_patterns = self._extract_error_patterns(failed_queries)
            
            analysis = {
                "total_queries": total_queries,
                "successful_queries": len(successful_queries),
                "failed_queries": len(failed_queries),
                "success_rate": round(success_rate, 3),
                "average_confidence": round(average_confidence, 3),
                "common_patterns": common_patterns,
                "error_patterns": error_patterns,
                "analysis_period_days": days_back
            }
            
            logger.info(f"Analysis complete: {success_rate:.1%} success rate over {days_back} days")
            return analysis
            
        except Exception as e:
            logger.error(f"Failed to analyze patterns: {str(e)}")
            return {"error": str(e)}
    
    def _extract_query_patterns(self, successful_queries: List[FeedbackEntry]) -> List[Dict[str, Any]]:
        """Extract patterns from successful queries."""
        patterns = {}
        
        for entry in successful_queries:
            if not entry.generated_sql:
                continue
                
            sql_upper = entry.generated_sql.upper()
            
            # Categorize query types
            if "COUNT" in sql_upper:
                pattern_type = "count_queries"
            elif "JOIN" in sql_upper:
                pattern_type = "join_queries"
            elif "GROUP BY" in sql_upper:
                pattern_type = "aggregation_queries"
            elif "WHERE" in sql_upper and "is_current = true" in entry.generated_sql.lower():
                pattern_type = "current_data_queries"
            else:
                pattern_type = "other_queries"
            
            if pattern_type not in patterns:
                patterns[pattern_type] = {
                    "count": 0,
                    "avg_confidence": 0.0,
                    "examples": []
                }
            
            patterns[pattern_type]["count"] += 1
            patterns[pattern_type]["avg_confidence"] += entry.confidence_score
            
            # Keep a few examples
            if len(patterns[pattern_type]["examples"]) < 2:
                patterns[pattern_type]["examples"].append({
                    "question": entry.natural_language_input,
                    "sql": entry.generated_sql[:100] + "..." if len(entry.generated_sql) > 100 else entry.generated_sql
                })
        
        # Calculate averages
        for pattern_type, data in patterns.items():
            if data["count"] > 0:
                data["avg_confidence"] = round(data["avg_confidence"] / data["count"], 3)
        
        return [{"type": k, **v} for k, v in patterns.items()]
    
    def _extract_error_patterns(self, failed_queries: List[FeedbackEntry]) -> List[Dict[str, Any]]:
        """Extract patterns from failed queries."""
        error_patterns = {}
        
        for entry in failed_queries:
            # Categorize error types
            if entry.error_details:
                error_type = "api_errors"
            elif entry.confidence_score < 0.5:
                error_type = "low_confidence"
            elif entry.clarification_questions:
                error_type = "ambiguous_queries"
            else:
                error_type = "validation_failures"
            
            if error_type not in error_patterns:
                error_patterns[error_type] = {
                    "count": 0,
                    "examples": []
                }
            
            error_patterns[error_type]["count"] += 1
            
            # Keep a few examples
            if len(error_patterns[error_type]["examples"]) < 2:
                error_patterns[error_type]["examples"].append({
                    "question": entry.natural_language_input,
                    "error": entry.error_details or "User marked as incorrect"
                })
        
        return [{"type": k, **v} for k, v in error_patterns.items()]
    
    def get_top_successful_examples(self, limit: int = 5, days_back: int = 7) -> List[Dict[str, str]]:
        """
        Get top successful examples for prompt enhancement.
        
        Args:
            limit: Maximum number of examples to return
            days_back: Number of days to look back
            
        Returns:
            List of successful examples formatted for prompts
        """
        successful_queries = self.get_successful_queries(days_back, min_confidence=0.8)
        
        # Sort by confidence score
        successful_queries.sort(key=lambda x: x.confidence_score, reverse=True)
        
        examples = []
        for entry in successful_queries[:limit]:
            if entry.generated_sql:
                examples.append({
                    "question": entry.natural_language_input,
                    "response": json.dumps({
                        "sql_query": entry.generated_sql,
                        "explanation": f"Query validated by user with {entry.confidence_score:.2f} confidence",
                        "confidence": entry.confidence_score,
                        "clarification_needed": False,
                        "clarification_questions": []
                    })
                })
        
        logger.info(f"Retrieved {len(examples)} top successful examples")
        return examples
