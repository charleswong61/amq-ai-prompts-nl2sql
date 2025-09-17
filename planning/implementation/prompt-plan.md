# Implementation Prompt Plan

## Checklist
- [ ] Prompt 1: Set up project structure and core data models
- [ ] Prompt 2: Implement AWS Bedrock client and basic query engine
- [ ] Prompt 3: Create prompt manager with CEA schema context
- [ ] Prompt 4: Build feedback manager with JSON storage
- [ ] Prompt 5: Implement FastAPI endpoints and request/response models
- [ ] Prompt 6: Create web frontend interface
- [ ] Prompt 7: Add error handling and clarification flow
- [ ] Prompt 8: Implement feedback loop and pattern analysis
- [ ] Prompt 9: Add comprehensive testing suite
- [ ] Prompt 10: Wire everything together and add configuration management

## Prompts

### Prompt 1: Set up project structure and core data models
Create the initial project structure following the architecture defined in the design document. Set up the directory structure, core data models using Pydantic, and basic configuration management.

1. Create directory structure: `src/`, `tests/`, `config/`, `feedback_data/`, `static/`, `templates/`
2. Set up `requirements.txt` with FastAPI, Pydantic, boto3, uvicorn, pytest
3. Create Pydantic models for QueryRequest, QueryResponse, FeedbackRequest, FeedbackEntry
4. Implement basic configuration management using environment variables
5. Create CEA database schema constants and data structures
6. Add basic logging configuration
7. Create simple smoke test to verify project setup

Focus on establishing clean data models and project structure. Don't implement business logic yet, just define the interfaces and basic setup.

### Prompt 2: Implement AWS Bedrock client and basic query engine
Create the AWS Bedrock integration and core query engine that can generate SQL from natural language questions.

1. Implement BedrockClient class with async methods for Claude Sonnet-4 integration
2. Create QueryEngine class with generate_sql method
3. Add basic prompt template for SQL generation with CEA schema context
4. Implement JSON response parsing from Bedrock
5. Add error handling for AWS API calls
6. Create unit tests for Bedrock client and query engine
7. Mock Bedrock responses for testing

Focus on core SQL generation functionality. Use simple prompts initially - the prompt manager will enhance them later. Ensure async/await patterns are properly implemented.

### Prompt 3: Create prompt manager with CEA schema context
Implement the prompt management system that builds enhanced prompts with schema context and few-shot examples.

1. Create PromptManager class with methods to build enhanced prompts
2. Add CEA database schema context formatting
3. Implement few-shot example management with 3-5 sample Q&A pairs for CEA data
4. Create methods to load and format schema information
5. Add prompt template building with question context
6. Implement basic example selection (simple approach for MVP)
7. Create unit tests for prompt building and formatting

Focus on creating effective prompts that include schema context and examples. The few-shot examples should cover common CEA database query patterns like customer counts, agent performance, and event analysis.

### Prompt 4: Build feedback manager with JSON storage
Create the feedback collection and storage system that records user validations and enables pattern analysis.

1. Implement FeedbackManager class with record_feedback method
2. Create JSON file storage with daily log files (feedback_YYYY-MM-DD.json)
3. Add methods to load and analyze successful query patterns
4. Implement basic pattern analysis (success rates, common keywords)
5. Create feedback data validation and error handling
6. Add methods to retrieve recent successful queries
7. Create unit tests for feedback recording and retrieval

Focus on reliable data persistence and basic analysis capabilities. Ensure thread-safe file operations and proper error handling for file I/O.

### Prompt 5: Implement FastAPI endpoints and request/response models
Create the REST API layer with all required endpoints for the web frontend.

1. Set up FastAPI application with proper configuration
2. Implement POST /api/query endpoint for SQL generation
3. Implement POST /api/feedback endpoint for validation recording
4. Add GET /api/health endpoint for health checks
5. Create proper error handling and HTTP status codes
6. Add request validation using Pydantic models
7. Implement CORS configuration for web frontend
8. Create integration tests for all API endpoints

Focus on clean API design with proper error handling. Ensure all endpoints return consistent JSON responses and handle edge cases gracefully.

### Prompt 6: Create web frontend interface
Build the HTML/CSS/JavaScript frontend that provides the user interface for natural language input and SQL display.

1. Create HTML template with form for natural language input
2. Add textarea for displaying generated SQL queries
3. Implement Y/N validation buttons for user feedback
4. Create JavaScript class for API communication
5. Add basic CSS styling for clean, professional appearance
6. Implement session management for query tracking
7. Add loading states and user feedback messages
8. Create clarification panel for ambiguous queries (initially hidden)

Focus on clean, intuitive user interface. Keep styling simple but professional. Ensure proper error handling and user feedback for all interactions.

### Prompt 7: Add error handling and clarification flow
Implement comprehensive error handling and the clarification workflow for ambiguous queries.

1. Add error handling for all API failure scenarios
2. Implement clarification detection in query responses
3. Create clarification UI panel with input field and submit button
4. Add JavaScript handling for clarification workflow
5. Implement server-side clarification processing
6. Add proper error messages and user guidance
7. Create fallback handling for service unavailability
8. Add comprehensive error logging

Focus on graceful error handling and clear user communication. Ensure the clarification flow is intuitive and helps users get better results.

### Prompt 8: Implement feedback loop and pattern analysis
Create the learning system that uses user feedback to improve future query generation.

1. Implement pattern analysis methods in FeedbackManager
2. Add successful query pattern extraction and storage
3. Create methods to enhance prompts with successful examples
4. Implement basic similarity matching for relevant examples
5. Add scheduled analysis of feedback data
6. Create methods to update few-shot examples based on feedback
7. Add metrics tracking for success rates and improvements
8. Create tests for pattern analysis and learning functionality

Focus on simple but effective learning mechanisms. Start with keyword-based similarity and basic pattern recognition that can be enhanced later.

### Prompt 9: Add comprehensive testing suite
Create a complete testing suite covering unit tests, integration tests, and end-to-end scenarios.

1. Add comprehensive unit tests for all core classes
2. Create integration tests for API endpoints with mock data
3. Implement end-to-end tests for complete user workflows
4. Add performance tests for response time requirements
5. Create test fixtures and mock data for consistent testing
6. Add test coverage reporting and quality gates
7. Implement test data cleanup and isolation
8. Create testing documentation and guidelines

Focus on thorough test coverage with realistic test scenarios. Ensure tests are reliable, fast, and provide good feedback for development.

### Prompt 10: Wire everything together and add configuration management
Integrate all components, add production-ready configuration, and create deployment scripts.

1. Create main application entry point that wires all components together
2. Add comprehensive configuration management for different environments
3. Implement proper dependency injection and component initialization
4. Add production-ready logging and monitoring
5. Create startup and shutdown procedures
6. Add health checks and readiness probes
7. Create deployment scripts and documentation
8. Add environment-specific configuration files
9. Implement graceful error handling and recovery
10. Create user documentation and API documentation

Focus on production readiness and maintainability. Ensure all components work together seamlessly and the application can be easily deployed and monitored.

## Implementation Guidelines

### General Principles
- Follow test-driven development where appropriate
- Use async/await patterns for I/O operations
- Implement proper error handling at every level
- Keep components loosely coupled and easily testable
- Use type hints throughout for better maintainability

### Code Quality Standards
- Follow PEP 8 style guidelines
- Use meaningful variable and function names
- Add docstrings for all public methods
- Keep functions focused and single-purpose
- Implement proper logging at appropriate levels

### Testing Requirements
- Aim for >80% test coverage
- Test both happy path and error scenarios
- Use mocks for external dependencies
- Create realistic test data and scenarios
- Ensure tests are fast and reliable

### Performance Considerations
- Target <3 seconds for query generation
- Target <500ms for feedback recording
- Use connection pooling for external services
- Implement proper caching where beneficial
- Monitor and log performance metrics

### Security Requirements
- Validate all user inputs
- Use proper AWS IAM roles and permissions
- Implement rate limiting for API endpoints
- Sanitize data before storage
- Follow secure coding practices

Each prompt builds incrementally on the previous work, ensuring no orphaned code and early validation of core functionality. The implementation follows the detailed design document and incorporates all research findings for optimal performance and maintainability.
