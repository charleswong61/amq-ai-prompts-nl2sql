# Natural Language to SparkSQL Interface - Research Summary

## Overview

Comprehensive research findings for building a web-based natural language to SparkSQL query interface using AWS Bedrock Claude Sonnet-4.

## 1. AWS Bedrock Text-to-SQL Capabilities

### Built-in Text-to-SQL Transformation

AWS Bedrock provides native text-to-SQL transformation through:
- **TransformationConfiguration API**: Contains configurations for transforming natural language queries into SQL
- **TextToSqlConfiguration**: Specifies configurations for text-to-SQL transformation
- **Mode**: `TEXT_TO_SQL` transformation mode available

### Architecture Options

1. **Direct Claude Integration**: Use Claude Sonnet-4 directly with custom prompts
2. **Bedrock Agent Runtime**: Use built-in text-to-SQL transformation capabilities
3. **Hybrid Approach**: Combine both for enhanced accuracy

### Recommendations

- **Research Phase**: Investigate knowledge base setup requirements for built-in text-to-SQL
- **Prototype Both**: Test direct Claude integration vs. built-in text-to-SQL
- **Performance Comparison**: Evaluate accuracy and response times
- **Fallback Strategy**: Consider using built-in as primary with Claude as fallback

## 2. Flask/FastAPI Architecture Patterns

### Technology Stack Recommendation

**Primary Choice: FastAPI**
- Better suited for API-first 2-tiered architecture
- Built-in documentation and validation (OpenAPI/Swagger)
- Async support for external API calls
- Type safety for better maintainability

### 2-Tiered Architecture Design

```
Frontend (HTML/JS) → API Layer (FastAPI) → Business Logic → External Services
                                    ↓
                              Data Persistence (JSON)
```

### API Endpoints Design

```
POST /api/query
- Input: natural language question
- Output: generated SQL + query ID

POST /api/feedback
- Input: query ID + validation (Y/N)
- Output: confirmation

GET /api/history
- Output: previous queries and feedback
```

### Supporting Technologies

- Pydantic for data validation
- Uvicorn as ASGI server
- Jinja2 for HTML templates (if needed)
- Boto3 for AWS Bedrock integration

## 3. Prompt Engineering for SQL Generation

### Key Techniques

1. **Few-Shot Prompting**: Provide examples of natural language questions with corresponding SQL queries
2. **System Prompts**: Define role and context for the AI model
3. **Structured Output**: Request specific JSON format for responses
4. **Context Provision**: Include complete database schema in prompts
5. **Task-Specific Prompts**: Focus on SparkSQL-specific syntax requirements

### Base System Prompt Structure

```
You are an expert SparkSQL query generator for a CEA (Customer Event Analytics) database.

Database Schema:
[Include complete schema here]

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
  "clarification_needed": false
}
```

### Few-Shot Examples for CEA Database

```
Example 1:
Human: "How many customers do we have?"
Assistant: {
  "sql_query": "SELECT COUNT(DISTINCT nino) FROM cea_db.customer_dim WHERE is_current = true",
  "explanation": "Counts unique customers using NINO identifier, filtering for current records only",
  "confidence": 0.98,
  "clarification_needed": false
}

Example 2:
Human: "Show me events by agent performance"
Assistant: {
  "sql_query": "SELECT a.staffno, a.uc_team_name, COUNT(e.event_sk) as event_count FROM cea_db.agent_dim a JOIN cea_db.event_fact e ON a.agent_sk = e.completed_by_agent_fk WHERE a.is_current = true GROUP BY a.staffno, a.uc_team_name ORDER BY event_count DESC",
  "explanation": "Joins agent and event tables to show event counts by agent, grouped by staff number and team",
  "confidence": 0.92,
  "clarification_needed": false
}
```

### Domain-Specific Considerations

1. **Unique Identifiers**: Always use proper identifiers (nino, staffno, source_event_id)
2. **Current Records**: Default to `is_current = true` unless historical data requested
3. **Date Handling**: Use appropriate timestamp fields for time-based queries
4. **Join Patterns**: Understand relationships between dim and fact tables

## 4. Feedback Loop Implementation

### Data Structure for Feedback

```json
{
  "query_id": "uuid-string",
  "timestamp": "2024-09-16T10:30:00Z",
  "natural_language_input": "How many customers do we have?",
  "generated_sql": "SELECT COUNT(*) FROM cea_db.customer_dim",
  "user_validation": "Y",
  "user_id": "analyst_001",
  "session_id": "session_uuid",
  "clarification_questions": [],
  "error_details": null,
  "execution_time_ms": 150,
  "confidence_score": 0.95
}
```

### Implementation Strategy

**Phase 1: Simple Feedback Collection**
- Record user validation (Y/N) for generated queries
- Store feedback data in JSON files with timestamps
- Track query patterns and success rates

**Phase 2: Pattern Analysis**
- Analyze successful query patterns from recent feedback
- Extract common keywords and SQL templates
- Calculate success rates by query type

**Phase 3: Dynamic Prompt Enhancement**
- Use successful examples to enhance few-shot prompts
- Find similar successful queries for reference
- Update prompt templates based on feedback patterns

### Metrics to Track

1. **Success Rate**: Percentage of queries validated as correct
2. **Query Complexity**: Average complexity of successful vs failed queries
3. **Common Failure Patterns**: Most frequent types of errors
4. **User Behavior**: Patterns in user validation behavior
5. **Improvement Over Time**: Success rate trends

## Key Recommendations

### Technical Architecture

1. **Use FastAPI** for the 2-tiered architecture with built-in API documentation
2. **Implement both** direct Claude integration and explore Bedrock's built-in text-to-SQL
3. **Start with few-shot prompting** using CEA database examples
4. **Use structured JSON output** for consistent response handling

### Development Approach

1. **MVP First**: Simple feedback collection with Y/N validation
2. **Iterative Enhancement**: Gradually improve prompts based on user feedback
3. **Pattern Recognition**: Build library of successful query patterns
4. **Performance Monitoring**: Track accuracy and response times

### Data Management

1. **JSON File Storage**: Start with local file storage for simplicity
2. **Structured Logging**: Comprehensive feedback data collection
3. **Daily Analysis**: Regular pattern analysis and prompt updates
4. **Future Migration**: Plan for database storage as system scales

## Sources

- [AWS Bedrock TransformationConfiguration API](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_agent-runtime_TransformationConfiguration.html)
- [AWS Bedrock Prompt Engineering](https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-prompt-engineering.html)
- [Natural Language to Query DSL Pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/patterns/translate-natural-language-query-dsl-opensearch-elasticsearch.html)
- [AWS Flask Deployment Patterns](https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/create-deploy-python-flask.html)
- [AWS API Gateway Architecture Patterns](https://docs.aws.amazon.com/whitepapers/latest/serverless-multi-tier-architectures-api-gateway-lambda/sample-architecture-patterns.html)
