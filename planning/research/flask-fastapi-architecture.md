# Flask/FastAPI Architecture Research

## Overview

Research on 2-tiered web application architecture patterns using Flask/FastAPI for the natural language to SQL interface.

## Key Findings

### AWS Integration Patterns

From AWS documentation, several deployment and architecture patterns are available:

1. **AWS Elastic Beanstalk**: Simplified deployment for Flask applications
2. **API Gateway + Lambda**: Serverless architecture pattern
3. **Hexagonal Architecture**: Clean separation of concerns using AWS Lambda

### 2-Tiered Architecture Design

**Tier 1: Web Frontend**
- HTML/CSS/JavaScript interface
- Form handling for natural language input
- Display generated SQL queries
- User feedback collection (Y/N validation)

**Tier 2: API Layer**
- RESTful API endpoints
- Business logic separation
- External service integration (Bedrock)
- Data persistence (JSON files)
- Future extensibility for mobile/notebook clients

### Flask vs FastAPI Considerations

**Flask Advantages:**
- Mature ecosystem
- Extensive documentation
- Simple setup for basic applications
- Good AWS integration examples

**FastAPI Advantages:**
- Built-in API documentation (OpenAPI/Swagger)
- Type hints and validation
- Async support for better performance
- Modern Python features
- Better suited for API-first design

### Recommended Architecture Pattern

```
Frontend (HTML/JS) → API Layer (FastAPI) → Business Logic → External Services
                                    ↓
                              Data Persistence (JSON)
```

## Implementation Considerations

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

### Error Handling Strategy

1. **Input Validation**: Validate natural language input
2. **Service Errors**: Handle Bedrock API failures gracefully
3. **Clarification Flow**: API endpoints for ambiguous queries
4. **Logging**: Comprehensive error logging in JSON format

### Configuration Management

- Environment variables for AWS credentials
- Configuration files for application settings
- Separate development/production configurations

## Technology Stack Recommendation

**Primary Choice: FastAPI**
- Better suited for API-first 2-tiered architecture
- Built-in documentation and validation
- Async support for external API calls
- Type safety for better maintainability

**Supporting Technologies:**
- Pydantic for data validation
- Uvicorn as ASGI server
- Jinja2 for HTML templates (if needed)
- Boto3 for AWS Bedrock integration

## Next Research Areas

1. FastAPI project structure best practices
2. Async patterns for Bedrock API integration
3. JSON-based data persistence patterns
4. Frontend framework integration (React/Vue vs vanilla JS)

## Sources

- [AWS Elastic Beanstalk Flask Deployment](https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/create-deploy-python-flask.html)
- [AWS API Gateway Patterns](https://docs.aws.amazon.com/whitepapers/latest/serverless-multi-tier-architectures-api-gateway-lambda/sample-architecture-patterns.html)
- [Hexagonal Architecture with Python](https://docs.aws.amazon.com/prescriptive-guidance/latest/patterns/structure-a-python-project-in-hexagonal-architecture-using-aws-lambda.html)
