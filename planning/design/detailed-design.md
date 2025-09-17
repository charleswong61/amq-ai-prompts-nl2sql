# Natural Language to SparkSQL Interface - Detailed Design

## Overview

A 2-tiered web application that converts natural language questions about customer behavior and event trends into SparkSQL queries using AWS Bedrock Claude Sonnet-4, with user feedback collection for continuous improvement.

## Requirements Summary

- **Users**: Business analysts querying customer behavior and event trends
- **Architecture**: Web frontend + API backend
- **Technology**: Python FastAPI + AWS Bedrock Claude Sonnet-4
- **Workflow**: Question input → SQL generation → User validation → JSON logging
- **Learning**: Feedback loop for query improvement

## Architecture

### System Architecture Diagram

```
┌─────────────────┐    HTTP/JSON    ┌─────────────────┐
│   Web Frontend  │ ◄──────────────► │   API Backend   │
│   (HTML/JS)     │                 │   (FastAPI)     │
└─────────────────┘                 └─────────────────┘
                                            │
                                            ▼
                    ┌─────────────────────────────────────┐
                    │        Business Logic Layer        │
                    │  ┌─────────────┐ ┌─────────────────┐│
                    │  │Query Engine │ │Feedback Manager ││
                    │  └─────────────┘ └─────────────────┘│
                    └─────────────────────────────────────┘
                                            │
                    ┌───────────────────────┼───────────────────────┐
                    ▼                       ▼                       ▼
            ┌─────────────┐        ┌─────────────┐        ┌─────────────┐
            │AWS Bedrock  │        │Local JSON   │        │Prompt       │
            │Claude       │        │Storage      │        │Templates    │
            │Sonnet-4     │        │             │        │             │
            └─────────────┘        └─────────────┘        └─────────────┘
```

### Component Architecture

**Tier 1: Web Frontend**
- Single-page application with HTML/CSS/JavaScript
- Form for natural language input
- Display area for generated SQL
- Validation controls (Y/N buttons)
- Session management

**Tier 2: API Backend**
- FastAPI application with RESTful endpoints
- Business logic for query generation
- Feedback collection and analysis
- Error handling and logging

## Components and Interfaces

### 1. Web Frontend Components

#### Main Interface Component
```html
<div id="query-interface">
    <textarea id="question-input" placeholder="Ask a question about customer behavior..."></textarea>
    <button id="generate-btn">Generate SQL</button>
    
    <div id="sql-output">
        <textarea id="sql-display" readonly></textarea>
        <div id="validation-controls">
            <button id="correct-btn">✓ Correct (Y)</button>
            <button id="incorrect-btn">✗ Incorrect (N)</button>
        </div>
    </div>
    
    <div id="clarification-panel" style="display:none">
        <p id="clarification-text"></p>
        <input id="clarification-input" type="text">
        <button id="clarify-btn">Answer</button>
    </div>
</div>
```

#### JavaScript Interface
```javascript
class QueryInterface {
    async generateQuery(question) {
        const response = await fetch('/api/query', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({question: question})
        });
        return response.json();
    }
    
    async submitFeedback(queryId, validation) {
        const response = await fetch('/api/feedback', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({query_id: queryId, validation: validation})
        });
        return response.json();
    }
}
```

### 2. API Backend Components

#### FastAPI Application Structure
```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List

app = FastAPI(title="NL to SparkSQL API", version="1.0.0")

class QueryRequest(BaseModel):
    question: str
    session_id: Optional[str] = None

class QueryResponse(BaseModel):
    query_id: str
    sql_query: Optional[str]
    explanation: str
    confidence: float
    clarification_needed: bool
    clarification_questions: List[str] = []

class FeedbackRequest(BaseModel):
    query_id: str
    validation: str  # "Y" or "N"
    comments: Optional[str] = None
```

#### Core API Endpoints
```python
@app.post("/api/query", response_model=QueryResponse)
async def generate_query(request: QueryRequest):
    """Generate SparkSQL query from natural language question"""
    pass

@app.post("/api/feedback")
async def record_feedback(request: FeedbackRequest):
    """Record user validation feedback"""
    pass

@app.post("/api/clarify")
async def handle_clarification(request: ClarificationRequest):
    """Handle clarification responses"""
    pass

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
```

### 3. Business Logic Components

#### Query Engine
```python
class QueryEngine:
    def __init__(self, bedrock_client, prompt_manager):
        self.bedrock_client = bedrock_client
        self.prompt_manager = prompt_manager
        self.feedback_manager = FeedbackManager()
    
    async def generate_sql(self, question: str, session_context: dict = None) -> QueryResponse:
        """Generate SparkSQL query from natural language question"""
        # 1. Enhance prompt with feedback patterns
        enhanced_prompt = self.prompt_manager.build_prompt(question, session_context)
        
        # 2. Call Bedrock Claude Sonnet-4
        response = await self.bedrock_client.invoke_model(enhanced_prompt)
        
        # 3. Parse and validate response
        parsed_response = self.parse_bedrock_response(response)
        
        # 4. Generate query ID for feedback tracking
        query_id = str(uuid.uuid4())
        
        return QueryResponse(
            query_id=query_id,
            sql_query=parsed_response.get("sql_query"),
            explanation=parsed_response.get("explanation"),
            confidence=parsed_response.get("confidence", 0.0),
            clarification_needed=parsed_response.get("clarification_needed", False),
            clarification_questions=parsed_response.get("questions", [])
        )
```

#### Prompt Manager
```python
class PromptManager:
    def __init__(self):
        self.base_prompt = self.load_base_prompt()
        self.few_shot_examples = self.load_few_shot_examples()
        self.schema_context = self.load_schema_context()
    
    def build_prompt(self, question: str, context: dict = None) -> str:
        """Build enhanced prompt with context and examples"""
        prompt_parts = [
            self.base_prompt,
            self.schema_context,
            self.get_relevant_examples(question),
            f"Question: {question}"
        ]
        return "\n\n".join(prompt_parts)
    
    def get_relevant_examples(self, question: str) -> str:
        """Get relevant few-shot examples based on question similarity"""
        # Simple keyword matching for MVP, can be enhanced with embeddings
        relevant_examples = self.few_shot_examples[:3]  # Top 3 examples
        return self.format_examples(relevant_examples)
```

#### Feedback Manager
```python
class FeedbackManager:
    def __init__(self, storage_path: str = "./feedback_data"):
        self.storage_path = storage_path
        self.ensure_storage_directory()
    
    def record_feedback(self, feedback_data: dict):
        """Record user feedback to JSON file"""
        timestamp = datetime.utcnow()
        feedback_entry = {
            "timestamp": timestamp.isoformat(),
            **feedback_data
        }
        
        # Daily log files
        date_str = timestamp.strftime("%Y-%m-%d")
        filename = f"{self.storage_path}/feedback_{date_str}.json"
        
        with open(filename, "a") as f:
            f.write(json.dumps(feedback_entry) + "\n")
    
    def analyze_patterns(self, days_back: int = 7) -> dict:
        """Analyze successful query patterns"""
        successful_queries = self.load_successful_queries(days_back)
        return {
            "success_rate": self.calculate_success_rate(successful_queries),
            "common_patterns": self.extract_patterns(successful_queries),
            "top_examples": self.get_top_examples(successful_queries)
        }
```

## Data Models

### Database Schema Context
```python
CEA_SCHEMA = {
    "tables": {
        "cea_db.agent_dim": {
            "columns": {
                "agent_sk": "string",
                "uc_agent_id": "string", 
                "staffno": "string",  # Key identifier
                "uc_team_id": "string",
                "uc_team_name": "string",
                "uc_team_type": "string",
                "uc_site_id": "string",
                "uc_is_team_leader": "boolean",
                "uc_start_date": "date",
                "uc_site_name": "string",
                "uc_site_area": "string",
                "uc_site_type": "string",
                "uc_service_centre_name": "string",
                "source_of_change": "string",
                "from_date": "timestamp",
                "to_date": "timestamp",
                "is_current": "boolean",
                "created_ts": "timestamp",
                "created_by": "string",
                "updated_ts": "timestamp"
            },
            "primary_key": "agent_sk",
            "business_key": "staffno"
        },
        "cea_db.customer_dim": {
            "columns": {
                "customer_sk": "string",
                "nino": "string",  # Key identifier
                "nino_short": "string",
                "uc_active_contract_fk": "string",
                "uc_site_id": "string",
                "uc_site_name": "string",
                "source_of_change": "string",
                "from_date": "timestamp",
                "to_date": "timestamp",
                "is_current": "boolean",
                "created_ts": "timestamp",
                "created_by": "string",
                "updated_ts": "timestamp",
                "updated_by": "string"
            },
            "primary_key": "customer_sk",
            "business_key": "nino"
        },
        "cea_db.event_fact": {
            "columns": {
                "event_sk": "string",
                "source_event_id": "string",  # Key identifier
                "event_initiated_ts": "timestamp",
                "event_start_ts": "timestamp",
                "event_end_ts": "timestamp",
                "event_initiated_date_fk": "int",
                "event_initiated_time_fk": "string",
                "event_start_date_fk": "int",
                "event_start_time_fk": "string",
                "event_end_date_fk": "int",
                "event_end_time_fk": "string",
                "interaction_type_fk": "string",
                "completed_by_agent_fk": "string",
                "contract_fk": "string",
                "customer_fk": "string",
                "source_customer_id": "string",
                "event_type_fk": "string",
                "event_status_fk": "string",
                "created_ts": "timestamp",
                "created_by": "string"
            },
            "primary_key": "event_sk",
            "business_key": "source_event_id"
        }
    },
    "relationships": {
        "agent_event": "cea_db.agent_dim.agent_sk = cea_db.event_fact.completed_by_agent_fk",
        "customer_event": "cea_db.customer_dim.customer_sk = cea_db.event_fact.customer_fk"
    }
}
```

### Feedback Data Model
```python
class FeedbackEntry(BaseModel):
    query_id: str
    timestamp: datetime
    natural_language_input: str
    generated_sql: Optional[str]
    user_validation: str  # "Y" or "N"
    confidence_score: float
    clarification_questions: List[str] = []
    error_details: Optional[str] = None
    execution_time_ms: Optional[int] = None
    session_id: Optional[str] = None
    user_context: Optional[dict] = None
```

## Error Handling

### Error Categories and Responses

#### 1. Ambiguous Questions
```python
def handle_ambiguous_question(question: str) -> QueryResponse:
    return QueryResponse(
        query_id=str(uuid.uuid4()),
        sql_query=None,
        explanation="I need clarification to generate an accurate query",
        confidence=0.0,
        clarification_needed=True,
        clarification_questions=[
            "Which time period are you interested in?",
            "Do you want current records only or historical data?",
            "Should results be grouped by any specific dimension?"
        ]
    )
```

#### 2. Bedrock API Errors
```python
async def handle_bedrock_error(error: Exception) -> QueryResponse:
    logger.error(f"Bedrock API error: {error}")
    return QueryResponse(
        query_id=str(uuid.uuid4()),
        sql_query=None,
        explanation="Service temporarily unavailable. Please try again.",
        confidence=0.0,
        clarification_needed=False,
        clarification_questions=[]
    )
```

#### 3. Invalid SQL Generation
```python
def validate_generated_sql(sql: str) -> bool:
    """Basic SQL validation"""
    try:
        # Check for required keywords and structure
        sql_upper = sql.upper().strip()
        if not sql_upper.startswith('SELECT'):
            return False
        
        # Check for valid table references
        valid_tables = ['cea_db.agent_dim', 'cea_db.customer_dim', 'cea_db.event_fact']
        has_valid_table = any(table in sql for table in valid_tables)
        
        return has_valid_table
    except Exception:
        return False
```

## Testing Strategy

### Unit Tests
```python
# Test query generation
def test_query_generation():
    query_engine = QueryEngine(mock_bedrock_client, mock_prompt_manager)
    response = await query_engine.generate_sql("How many customers do we have?")
    assert response.sql_query is not None
    assert "customer_dim" in response.sql_query
    assert response.confidence > 0.5

# Test feedback recording
def test_feedback_recording():
    feedback_manager = FeedbackManager("./test_feedback")
    feedback_data = {
        "query_id": "test-123",
        "question": "test question",
        "sql": "SELECT * FROM test",
        "validation": "Y"
    }
    feedback_manager.record_feedback(feedback_data)
    # Verify file creation and content
```

### Integration Tests
```python
# Test full API workflow
def test_query_feedback_workflow():
    # 1. Generate query
    query_response = client.post("/api/query", json={"question": "How many customers?"})
    assert query_response.status_code == 200
    
    # 2. Submit feedback
    feedback_response = client.post("/api/feedback", json={
        "query_id": query_response.json()["query_id"],
        "validation": "Y"
    })
    assert feedback_response.status_code == 200
```

### End-to-End Tests
- Browser automation tests for complete user workflows
- Performance tests for response times
- Load tests for concurrent users

## Configuration Management

### Environment Variables
```python
# AWS Configuration
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "anthropic.claude-3-sonnet-20240229-v1:0")

# Application Configuration
FEEDBACK_STORAGE_PATH = os.getenv("FEEDBACK_STORAGE_PATH", "./feedback_data")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
MAX_QUERY_LENGTH = int(os.getenv("MAX_QUERY_LENGTH", "1000"))

# Security Configuration
SESSION_SECRET_KEY = os.getenv("SESSION_SECRET_KEY")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
```

### Configuration Files
```yaml
# config/development.yaml
database:
  schema_file: "config/cea_schema.json"
  
bedrock:
  model_id: "anthropic.claude-3-sonnet-20240229-v1:0"
  max_tokens: 4000
  temperature: 0.1
  
feedback:
  storage_path: "./feedback_data"
  analysis_schedule: "0 2 * * *"  # Daily at 2 AM
  
logging:
  level: "DEBUG"
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
```

## Deployment Considerations

### Local Development
```bash
# Setup virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt

# Run development server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production Deployment Options
1. **AWS Elastic Beanstalk**: Simple deployment with auto-scaling
2. **AWS ECS/Fargate**: Containerized deployment
3. **AWS Lambda + API Gateway**: Serverless architecture

### Security Considerations
- AWS IAM roles for Bedrock access
- Input validation and sanitization
- Rate limiting for API endpoints
- CORS configuration for web frontend
- Secure session management

## Performance Optimization

### Response Time Targets
- Query generation: < 3 seconds
- Feedback recording: < 500ms
- Clarification handling: < 2 seconds

### Optimization Strategies
- Async processing for Bedrock API calls
- Caching for frequently used prompts
- Connection pooling for external services
- Efficient JSON file handling for feedback storage

## Future Enhancements

### Phase 2 Features
- Query execution against actual SparkSQL cluster
- Advanced pattern recognition using embeddings
- User authentication and personalization
- Query history and favorites

### Phase 3 Features
- Mobile application support
- Python notebook integration
- Advanced analytics dashboard
- Multi-language support

This detailed design provides a comprehensive blueprint for implementing the natural language to SparkSQL interface with all specified requirements and research-based optimizations.
