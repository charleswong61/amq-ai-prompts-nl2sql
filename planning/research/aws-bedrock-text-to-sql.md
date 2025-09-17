# AWS Bedrock Text-to-SQL Research

## Overview

AWS Bedrock provides built-in text-to-SQL transformation capabilities through its Agent Runtime API, which could be an alternative or complement to direct Claude model integration.

## Key Findings

### Built-in Text-to-SQL Transformation

AWS Bedrock offers native text-to-SQL transformation through:
- **TransformationConfiguration API**: Contains configurations for transforming natural language queries into SQL
- **TextToSqlConfiguration**: Specifies configurations for text-to-SQL transformation
- **Mode**: `TEXT_TO_SQL` transformation mode available

### Architecture Options

1. **Direct Claude Integration**: Use Claude Sonnet-4 directly with custom prompts
2. **Bedrock Agent Runtime**: Use built-in text-to-SQL transformation capabilities
3. **Hybrid Approach**: Combine both for enhanced accuracy

### TextToSqlConfiguration Requirements

- **Type**: Must be `KNOWLEDGE_BASE`
- **knowledgeBaseConfiguration**: Requires TextToSqlKnowledgeBaseConfiguration object
- This suggests the built-in feature requires setting up a knowledge base with schema information

## Implications for Our Project

### Advantages of Built-in Text-to-SQL
- Optimized for SQL generation tasks
- Potentially better accuracy for database queries
- Integrated error handling and validation

### Considerations
- Requires knowledge base setup with our CEA database schema
- May be more complex to implement than direct Claude integration
- Need to evaluate if it supports SparkSQL specifically or just standard SQL

## Recommendations

1. **Research Phase**: Investigate knowledge base setup requirements
2. **Prototype Both**: Test direct Claude integration vs. built-in text-to-SQL
3. **Performance Comparison**: Evaluate accuracy and response times
4. **Fallback Strategy**: Consider using built-in as primary with Claude as fallback

## Next Research Areas

- Knowledge base configuration for CEA schema
- SparkSQL compatibility with Bedrock text-to-SQL
- Performance benchmarks and cost comparison
- Integration patterns with Flask/FastAPI

## Sources

- [TransformationConfiguration API](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_agent-runtime_TransformationConfiguration.html)
- [TextToSqlConfiguration API](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_agent-runtime_TextToSqlConfiguration.html)
- [Anthropic Claude Models](https://docs.aws.amazon.com/bedrock/latest/userguide/model-parameters-claude.html)
