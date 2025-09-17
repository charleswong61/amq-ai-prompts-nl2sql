# Natural Language to SparkSQL Interface

A web application that converts natural language questions about customer behavior and event trends into SparkSQL queries using AWS Bedrock Claude Sonnet-4.

## Setup

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your AWS credentials and configuration
```

4. Run development server:
```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

## Development

- Use VSCode with Python extension for best experience
- Run tests: `pytest tests/`
- Format code: `black src/ tests/`
- Lint code: `flake8 src/ tests/`

## Project Structure

```
src/           # Source code
tests/         # Test files
config/        # Configuration files
feedback_data/ # User feedback storage
static/        # Static web assets
templates/     # HTML templates
```

## Implementation Plan

Follow the prompts in `/planning/implementation/prompt-plan.md` for step-by-step development.
