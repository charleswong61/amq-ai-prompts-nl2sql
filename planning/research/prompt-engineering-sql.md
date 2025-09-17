# Prompt Engineering for SQL Generation Research

## Overview

Research on effective prompt engineering techniques for converting natural language questions into SparkSQL queries using AWS Bedrock Claude models.

## Key Findings from AWS Documentation

### Prompt Engineering Fundamentals

From AWS Bedrock documentation, effective prompt engineering involves:
- **Crafting optimal input prompts**: Selecting appropriate words, phrases, sentences, punctuation
- **Task-specific optimization**: Tailoring prompts for code generation tasks
- **Iterative refinement**: Testing and improving prompt effectiveness

### Relevant Prompt Engineering Techniques

**1. Few-Shot Prompting**
- Provide examples of natural language questions with corresponding SQL queries
- Include diverse query patterns (SELECT, JOIN, WHERE, GROUP BY, etc.)
- Use examples from the CEA database schema

**2. System Prompts**
- Define the role and context for the AI model
- Specify output format requirements (SparkSQL syntax)
- Include database schema information

**3. Structured Output**
- Request specific JSON format for responses
- Include confidence scores and explanations
- Enable error handling and validation

**4. Context Provision**
- Include complete database schema in prompts
- Provide table relationships and key constraints
- Add business context about data meaning

**5. Task-Specific Prompts**
- Focus on SparkSQL-specific syntax requirements
- Include common patterns for analytics queries
- Address CEA database domain knowledge

### AWS Native SQL Generation Services

**Amazon Q Generative SQL (Redshift)**
- Generates SQL queries from natural language
- Provides feedback mechanisms for query refinement
- Supports iterative query improvement

**SageMaker Unified Studio Generative SQL**
- Natural language to SQL conversion
- Data context understanding
- Query saving and result export

## Prompt Template Design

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

### Clarification Prompt Patterns

```
When ambiguous:
{
  "sql_query": null,
  "explanation": "I need clarification to generate an accurate query",
  "confidence": 0.0,
  "clarification_needed": true,
  "questions": [
    "Which time period are you interested in?",
    "Do you want current records only or historical data?",
    "Should results be grouped by any specific dimension?"
  ]
}
```

## Implementation Strategy

### Prompt Chaining Approach

1. **Initial Query Generation**: Use base prompt with schema context
2. **Validation Check**: Verify SQL syntax and schema compliance
3. **Clarification Loop**: Handle ambiguous queries with follow-up questions
4. **Refinement**: Use user feedback to improve subsequent queries

### Context Management

- **Schema Context**: Always include relevant table schemas
- **Business Context**: Add domain-specific knowledge about CEA data
- **Historical Context**: Use previous successful queries as examples
- **User Context**: Remember user preferences and common query patterns

### Error Handling Patterns

```
Error scenarios to handle:
1. Invalid table/column references
2. Syntax errors in generated SQL
3. Ambiguous natural language input
4. Complex queries requiring multiple steps
5. Performance considerations for large datasets
```

## Best Practices for CEA Database

### Domain-Specific Considerations

1. **Unique Identifiers**: Always use proper identifiers (nino, staffno, source_event_id)
2. **Current Records**: Default to `is_current = true` unless historical data requested
3. **Date Handling**: Use appropriate timestamp fields for time-based queries
4. **Join Patterns**: Understand relationships between dim and fact tables

### Performance Optimization

- Include LIMIT clauses for exploratory queries
- Use appropriate WHERE clauses to filter large datasets
- Consider partitioning strategies for time-based queries
- Optimize JOIN operations for better performance

## Feedback Loop Integration

### Learning from User Validation

1. **Positive Feedback**: Store successful query patterns
2. **Negative Feedback**: Analyze failed queries for improvement
3. **Pattern Recognition**: Identify common query types and optimize prompts
4. **Continuous Improvement**: Update few-shot examples based on real usage

## Next Research Areas

1. SparkSQL-specific syntax requirements and limitations
2. Performance optimization techniques for generated queries
3. Advanced prompt engineering techniques (chain-of-thought, tree-of-thought)
4. Integration patterns with feedback loop systems

## Sources

- [AWS Bedrock Prompt Engineering](https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-prompt-engineering.html)
- [Natural Language to Query DSL Pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/patterns/translate-natural-language-query-dsl-opensearch-elasticsearch.html)
- [Amazon Q Generative SQL](https://docs.aws.amazon.com/redshift/latest/mgmt/query-editor-v2-generative-ai.html)
- [SageMaker Generative SQL](https://docs.aws.amazon.com/sagemaker-unified-studio/latest/userguide/generative-sql.html)
