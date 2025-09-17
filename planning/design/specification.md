# Natural Language to SparkSQL Interface - Requirements Specification

## Overview

A web-based application that allows business analysts to ask natural language questions about customer behavior and event trends, converting these questions into SparkSQL queries using AWS Bedrock Claude Sonnet-4.

## Target Users

- **Primary Users**: Business analysts
- **Use Cases**: Querying customer behavior patterns and event trends

## System Architecture

**2-Tiered Architecture:**
- **Web Frontend**: User interface for question input and SQL display
- **API Layer**: Backend services for future extensibility (mobile apps, Python notebooks)

## Technology Stack

- **Backend**: Python with Flask/FastAPI
- **AI Service**: AWS Bedrock Anthropic Claude Sonnet-4
- **Development Environment**: VSCode
- **Data Storage**: Local JSON files

## Database Schema

The system works with the following CEA database schema:

### Tables
1. **cea_db.agent_dim** - Agent/staff dimension table
2. **cea_db.customer_dim** - Customer dimension table  
3. **cea_db.event_fact** - Event fact table

### Key Identifiers
- Customer/claimant: `nino`
- Staff/agent: `staffno`
- Event: `source_event_id`

## Functional Requirements

### Core Workflow
1. User enters natural language question in text input box
2. System generates SparkSQL query using Bedrock Claude Sonnet-4
3. Generated SQL is displayed in text box for user review
4. User validates SQL correctness (Y=correct, N=incorrect)
5. System records question, SQL, and evaluation in JSON file
6. Process repeats until user chooses to quit

### User Interface Components
- Text input box for natural language questions
- Text box displaying generated SQL queries
- Validation prompt (Y/N for SQL correctness)
- Option to quit the application

### Data Persistence
- **Storage Location**: Local folder
- **Format**: JSON files
- **Content**: Question, generated SQL, user evaluation, timestamp, errors
- **Purpose**: Improve future query generation through feedback loop

## Error Handling

### Ambiguous Questions
- Ask additional clarifying questions to users
- Guide users to provide more specific information

### Other Errors
- Record all errors in JSON output
- Handle API unavailability gracefully
- Manage syntactically invalid SQL queries
- Address questions outside schema scope

## API Integration

### AWS Bedrock Configuration
- **Service**: AWS Bedrock
- **Model**: Anthropic Claude Sonnet-4
- **Authentication**: AWS credentials/IAM roles
- **Configuration**: Environment variables

## Success Criteria

1. **Accuracy**: Generate syntactically correct SparkSQL queries
2. **Usability**: Intuitive interface for business analysts
3. **Learning**: Improve query generation through user feedback
4. **Extensibility**: API layer supports future client applications
5. **Reliability**: Graceful error handling and recovery

## Future Extensibility

The API layer design supports:
- Mobile applications
- Python notebook integrations
- Additional client applications
- Enhanced analytics and reporting tools

## Development Requirements

- **IDE**: VSCode development environment
- **Version Control**: Git repository structure
- **Documentation**: Code comments and API documentation
- **Testing**: Unit tests for core functionality
