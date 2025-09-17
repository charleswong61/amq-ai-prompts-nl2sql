# Requirements Clarification

This document captures the questions and answers from the requirements clarification process.

## Question 1: Target Users and Use Cases

Who are the primary users of this natural language to SparkSQL interface, and what are the main types of questions they would typically ask about the data?

**Answer:** Business analysts asking about customer behaviour and event trends.

## Question 2: Technical Approach

How do you envision the natural language processing working? Should the system:
- Use a pre-trained language model (like GPT, Claude) via API calls
- Use a local/on-premise NLP model for data privacy
- Implement rule-based pattern matching for common query types
- Use a hybrid approach combining multiple methods

**Answer:** Use a pre-trained language model (like GPT, Claude) via API calls.

## Question 3: Web Interface Requirements

What should the web interface include? For example:
- Simple text input box with submit button
- Query history and saved queries
- Results display (table format, export options)
- Query validation and error handling
- User authentication and access control

**Answer:** Text input box to answer questions; text box for generated SQL; ask the users if the SQL is right; record the question, SQL, and user evaluation of the SQL in JSON file. Repeat until the user chooses to quit.

## Question 4: Data Storage and Feedback Loop

For the JSON file that records questions, SQL, and user evaluations:
- Should this be stored locally on the server or in a database?
- How should the user evaluation be captured (thumbs up/down, rating scale, text feedback)?
- Should this feedback data be used to improve future query generation?

**Answer:** Store the JSON in a local folder for now; the user evaluation should be Y or N (Y=correct, N=incorrect); Yes, the results should be used for improving future query generation.

## Question 5: Technology Stack

What web framework and programming language would you prefer for this application?
- Python with Flask/FastAPI
- Node.js with Express
- Python with Django
- Other preference

**Answer:** Python with Flask/FastAPI; make the application 2-tiered, i.e. a web front-end and an API layer providing the functionality to the web front-end and potential future clients like mobile apps and python notebooks.

## Question 6: API Configuration

For the language model API integration:
- Do you have a preference for which API service (OpenAI GPT, Anthropic Claude, etc.)?
- Should API keys be configured via environment variables or config files?
- Any specific requirements for prompt engineering or context management?

**Answer:** Bedrock Anthropic Claude Sonnet-4.

## Question 7: Error Handling and Edge Cases

How should the system handle scenarios where:
- The natural language question is ambiguous or unclear?
- The generated SQL query is syntactically invalid?
- The language model API is unavailable or returns an error?
- Users ask questions that can't be answered with the available schema?

**Answer:** Ask additional questions to users to clarify the question if the question is ambiguous; record any other errors in the json output.

## Question 8: Deployment and Environment

What are your preferences for:
- Local development setup (Docker, virtual environment, etc.)?
- Configuration management (environment variables, config files)?
- Any specific AWS region or Bedrock model configuration requirements?

**Answer:** Local development environment is VSCode.
